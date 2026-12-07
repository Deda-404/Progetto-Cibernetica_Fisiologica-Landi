"""Frozen post-withdrawal diagnostics. No optimization or model selection."""

import argparse
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from analysis.linearization import check_hall_trajectory, jacobian, METABOLIC_SCALES, PK_SCALES, REDUCED, lift
from analysis.references import Reference, load_references
from analysis.sensitivity import PROTOCOLS, with_parameters
from analysis.uncertainty import map_scenario, SEED
from identification.objective import FloatArray, ROOT, StepObjective, load_step_one, write_json
from simulations.weight_regain import run_in, follow_up
from cibernetica.model import IntegratedModel
from validation.m13 import (INPUTS, PROCESSED, content_sha256, early_predictions,
                            gain, load_rows, paired_follow_up, uncertainty_box, write_csv)

OUT = ROOT / "results" / "m14"
M10 = ROOT / "results" / "metrics" / "system_analysis.json"
DRIVERS = ("deficit", "suppression", "weight", "ka", "cl_v", "gain", "forbes", "activity", "ec50")
WEEKS = {"STEP4": [4, 8, 16, 24, 32, 40, 48], "Extension": [7, 12, 36, 52]}


def settings(ref: Reference, protocol: str, unit: FloatArray) -> tuple[float, dict]:
    """Reuse M10 ranges with a bounded suppression and a reconstructed Hall baseline."""
    if unit.shape != (9,) or not np.all((0 <= unit) & (unit <= 1)):
        raise ValueError("Expected nine coordinates in the unit cube.")
    weight = PROTOCOLS[protocol][0] * (0.95 + 0.1 * unit[2])
    base = ref.model(weight)
    values = map_scenario(base, unit[:8], modulate=False)
    values.update(suppression=ref.parameters.suppression * (0.9 + 0.1 * unit[1]),
                  ec50=ref.parameters.ec50_nmol_per_l * (0.9 + 0.2 * unit[8]))
    return weight, values


def evaluate(ref: Reference, unit: FloatArray, observed: FloatArray) -> dict:
    """Integrate both run-ins and retain the paired early contrast and late absolute changes."""
    row = dict(zip(DRIVERS, unit.tolist(), strict=True))
    for key, (_, weeks, length) in PROTOCOLS.items():
        weight, values = settings(ref, key, unit)
        model = with_parameters(ref.model(weight), values)
        before = run_in(model, weeks)
        check_hall_trajectory(model, before.states)
        if key == "STEP4":
            pair = paired_follow_up(model, before, length)
            check_hall_trajectory(model, pair["B"].states)
            a, b = early_predictions(pair)
            row.update(gain_pp=float(gain(a, b, observed)), a24=a[0], a28=a[1], b24=b[0], b28=b[1])
            trace = pair["A"]
        else:
            trace = follow_up(replace(model, lifestyle_deficit_kcal_per_day=0), before, length)
        check_hall_trajectory(model, trace.states)
        row[key + "_kg"] = float(trace.weight_kg[-1] - trace.weight_kg[0])
    return row


def observed_early() -> FloatArray:
    """Use the same two observed means as M13 after checking all frozen inputs."""
    if any(content_sha256(PROCESSED / name) != digest for name, digest in INPUTS.items()):
        raise ValueError("M13 inputs changed.")
    return np.array([float(r["observed_pct"]) for r in load_rows(PROCESSED / "m13_step4_fda40.csv")
                     if r["arm"] == "switched_to_placebo" and int(r["week"]) in (24, 28)])


def ensemble(out: Path) -> None:
    """Use a fixed nested design and two factorial contrasts, never rank models by fit."""
    ref = load_references()["M09"]
    obs = observed_early()
    draws = qmc.Sobol(d=9, scramble=True, seed=SEED).random_base2(6)
    rows = []
    for i, unit in enumerate(draws):
        rows.append({"design": "sobol", **evaluate(ref, unit, obs)})
        if (i + 1) % 8 == 0:
            print(i + 1, flush=True)
    for x, y in ((0, 5), (1, 8)):
        for u, v in product((0., 1.), repeat=2):
            unit = np.full(9, .5)
            unit[[x, y]] = [u, v]
            rows.append({"design": DRIVERS[x] + "_" + DRIVERS[y], **evaluate(ref, unit, obs)})
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "scenarios.csv", rows)


def spectrum(matrix: FloatArray) -> dict:
    """Return the observed spectrum, including the nullity omitted by thin SVD."""
    _, s, vt = np.linalg.svd(matrix, full_matrices=True)
    rank = int(np.linalg.matrix_rank(matrix))
    columns = matrix.shape[1]
    normalized = matrix / np.linalg.norm(matrix, axis=0)
    return {"singular": s.tolist(), "nullity": columns - rank,
            "condition": float(s[0] / s[-1]) if rank == columns else None,
            "cosine": (normalized.T @ normalized).tolist(), "weak": vt[-1].tolist(),
            "relative_ranks": [int(sum(s > s[0] * t)) for t in (1e-2, 1e-3, 1e-4)]}


def equivalent_scale(model: IntegratedModel, factor: float) -> IntegratedModel:
    """Exhibit the exact weight-only PD0 symmetry on the feasible side of the bound."""
    if not 0 < factor <= 1 or model.pd.gain_reduction_at_reference_kcal_per_kg_day:
        raise ValueError("Requires PD0 and a scale in (0, 1].")
    pd = model.pd
    ec = pd.effect.ec50_nmol_per_l / factor
    effect = replace(pd.effect, ec50_nmol_per_l=ec)
    suppression = pd.suppression_asymptote_kcal_per_day * effect.evaluate(pd.reference_concentration_nmol_per_l)
    return with_parameters(model, {"ec50": ec, "suppression": float(suppression),
                                   "apparent_volume_l": factor * model.pk.apparent_volume_l,
                                   "apparent_clearance_l_per_day": factor * model.pk.apparent_clearance_l_per_day})


def local(ref: Reference) -> dict:
    """Transform the archived M10 derivatives to M13 visit percentages by the quotient rule."""
    if content_sha256(M10) != "54a155fbf4b0fc5761238c2aed3d3aa4d6b8c3f62e097ce5aec78451abc3091b":
        raise ValueError("Unexpected M10 archive.")
    archive = json.loads(M10.read_text(encoding="utf-8"))
    blocks, dynamics = [], {}
    names = [n for n in archive["local"]["M09"]["STEP4"]["coordinates"] if n not in ("eta", "hill")]
    for key, (weight, duration, length) in PROTOCOLS.items():
        model = ref.model(weight)
        before = run_in(model, duration)
        if key == "Extension":
            model = replace(model, lifestyle_deficit_kcal_per_day=0)
        after = follow_up(model, before, length)
        alternative = equivalent_scale(model, .95)
        other = follow_up(alternative, run_in(equivalent_scale(ref.model(weight), .95), duration), length)
        np.testing.assert_allclose(other.weight_kg, after.weight_kg, atol=1e-7, rtol=0)
        samples = np.array(WEEKS[key])
        anchor = after.weight_kg[0] if key == "STEP4" else weight
        change = after.weight_kg[7 * samples] - after.weight_kg[0]
        coords = archive["local"]["M09"][key]["coordinates"]
        columns = []
        for name in names:
            c = coords[name]
            delta = np.array(c["fine_weekly"]["regain_kg"])[samples]
            denom = c["fine_weekly"]["weight_kg"][0] if key == "STEP4" else 0.
            columns.append(100 * (delta - change * denom / anchor) / anchor * c["nominal"] / c["scale"])
        blocks.append(np.column_stack(columns))
        keep = np.r_[0, 1, REDUCED + 2]

        def rates(q: FloatArray) -> FloatArray:
            """Restrict the vector field to the baseline Forbes leaf."""
            return model.rates(np.r_[q[:2], lift(model.metabolism, q[2:])])[keep]

        dynamics[key] = {"symmetry_max_kg": float(abs(other.weight_kg - after.weight_kg).max())}
        for day in (0, 56, 7 * length):
            q = after.states[keep, day]
            scales = np.r_[PK_SCALES, METABOLIC_SCALES[REDUCED]]
            lower = np.array([0., 0., 0., 0., -np.inf, -np.inf])
            coarse, fine = [jacobian(rates, q, scales, step=h, lower=lower) for h in (1e-4, 5e-5)]
            dynamics[key][day] = {"J": fine.tolist(), "max_change": float(abs(coarse - fine).max()),
                                  "poles": [[v.real, v.imag] for v in np.linalg.eigvals(fine)]}
    matrix = np.vstack(blocks)
    return {"names": names, "matrix_pp": matrix.tolist(), "dynamics": dynamics,
            "fixed_pk": spectrum(np.delete(matrix, [4, 5, 6], axis=1)),
            "fixed_volume": spectrum(np.delete(matrix, 6, axis=1)),
            "estimated_only": spectrum(matrix[:, :2]),
            "svd": {k: spectrum(m) for k, m in zip(("early", "STEP4", "Extension", "joint"),
                    (blocks[0][:2], *blocks, matrix), strict=True)},
            "lifestyle_kg": {k: v["metrics"]["signed_weight_change_kg"]
                             for k, v in archive["lifestyle_and_bmi"]["profiles"].items()}}


def diagnostics(out: Path) -> None:
    """Replay M09, trace fixed-coordinate cost sections and summarize the finite design."""
    from scipy.stats import spearmanr
    from validation.clinical_validation import CALIBRATION

    obs = observed_early()
    ref = load_references()["M09"]
    obj = StepObjective(load_step_one(), ref.partition)
    nominal = obj.residuals(ref.parameters)
    frozen = json.loads(CALIBRATION.read_text(encoding="utf-8"))["candidates"]["original"]["PD0_Emax"]
    expected = [v["residual_pp"] for arm in ("semaglutide", "placebo") for v in frozen["arms"][arm]["visits"]]
    np.testing.assert_allclose(nominal, expected, rtol=0, atol=1e-7)
    costs = {}
    for name, offsets in (("deficit", [-60, -30, 0, 30, 60]), ("suppression", [-160, -80, 0])):
        costs[name] = []
        for shift in offsets:
            value = getattr(ref.parameters, name) + shift
            residual = obj.residuals(replace(ref.parameters, **{name: value}))
            costs[name].append([value, float(residual @ residual)])
    rows = load_rows(out / "scenarios.csv")
    if [r["design"] for r in rows] != ["sobol"] * 64 + ["deficit_gain"] * 4 + ["suppression_ec50"] * 4:
        raise ValueError("Incomplete or reordered design.")
    boxes = []
    for row in rows:
        a, b = np.array([float(row[k]) for k in ("a24", "a28", "b24", "b28")]).reshape(2, 2)
        np.testing.assert_allclose(gain(a, b, obs), float(row["gain_pp"]), atol=1e-10, rtol=0)
        boxes.append(uncertainty_box(a, b, obs, np.array([.75, .95])))
    design = np.array([[float(r[k]) for k in DRIVERS] for r in rows[:64]])
    np.testing.assert_array_equal(design, qmc.Sobol(d=9, scramble=True, seed=SEED).random_base2(6))
    stats = {}
    for name in ("gain_pp", "STEP4_kg", "Extension_kg"):
        values = np.array([float(r[name]) for r in rows])
        stats[name] = {
            "prefixes": {n: np.quantile(values[:n], [0, .05, .5, .95, 1]).tolist() for n in (16, 32, 64)},
            "ranks": {k: float(spearmanr(design[:, i], values[:64]).statistic) for i, k in enumerate(DRIVERS)},
            "interaction": {rows[i]["design"]: float(values[i:i+4] @ [1, -1, -1, 1]) for i in (64, 68)}}
    result = {"m09_rmse_pp": float(np.sqrt(np.mean(nominal**2))), "sections_pp2": costs,
              "sobol_plus_reading_2se_lower_pp": min(b["lower_pp"] for b in boxes[:64]),
              "sobol_plus_reading_2se_upper_pp": max(b["upper_pp"] for b in boxes[:64]),
              "sobol_plus_reading_2se_min_sse_delta": min(b["min_sse_b_minus_a"] for b in boxes[:64]),
              "seed": SEED, "ensemble": stats, **local(ref)}
    write_json(out / "diagnostics.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--reuse-design", action="store_true")
    args = parser.parse_args()
    if not args.reuse_design:
        ensemble(args.output)
    diagnostics(args.output)
