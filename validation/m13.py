"""Evaluate the frozen, paired M13 withdrawal comparison on aggregate trial visits."""

import argparse
import csv
from dataclasses import asdict, replace
from itertools import product
from pathlib import Path
import platform

import matplotlib
import numpy as np
import scipy

from analysis.references import Reference, load_references, verify_archives
from analysis.sensitivity import with_parameters
from cibernetica.model import IntegratedModel, IntegratedTrajectory
from identification.objective import FloatArray, ROOT, error_metrics, write_json
from simulations.weight_regain import (
    EXTENSION_BASELINE_KG, STEP_4_BASELINE_KG, follow_up, phase_summary, run_in,
)
from validation.clinical_validation import remove_pd_immediately
from validation.withdrawal_benchmark import (
    COMPARISONS, PROCESSED, compare_published_endpoints, content_sha256, curve_for, load_rows,
)

FREEZE = "cddf986036ce81d80b8d6787934718a4340854a8"
INPUTS = {
    "step_1.csv": "6d85279975c7eed053282806e39c7300541927f4ad8eb60318608abe7d6955b4",
    "step_4.csv": "c175110f0fbfcbfb880a828d742aa050b5a601f8d8cfe4cf21a59094691931b7",
    "step_1_extension.csv": "0264bf2a04e3085898d77e74914cbe5ab19687ca5572d7dd1b3ccd74765abe2c",
    "m13_step4_fda40.csv": "f6122b82c1add6411f5d7e52db106ce5337b4e4c8cc1b3ef183a90a760e33cc7",
}
DEFAULT_OUTPUT = ROOT / "results" / "m13"
SCENARIOS = {"withdrawal": "S07-B", "continued": "S07-A", "extension": "S07-C"}
MIN_GAIN = 0.50
READING = 0.25
Pair = dict[str, IntegratedTrajectory]


def change_pct(weights: FloatArray, reference_kg: float) -> FloatArray:
    """Calculate percentage change using the trajectory's own reference weight."""
    if reference_kg <= 0 or not np.isfinite(reference_kg):
        raise ValueError("Reference weight must be finite and positive.")
    return 100 * (weights - reference_kg) / reference_kg


def paired_follow_up(model: IntegratedModel, before: IntegratedTrajectory, weeks: int,
                     *, rtol: float = 1e-9, atol: float = 1e-11) -> Pair:
    """Apply both post-withdrawal hypotheses to exactly the same pre-dose state."""
    return {name: follow_up(setting, before, weeks, rtol=rtol, atol=atol)
            for name, setting in (("A", model), ("B", remove_pd_immediately(model)))}


def early_predictions(pair: Pair) -> tuple[FloatArray, FloatArray]:
    """Sample the two prespecified visits exactly 28 and 56 days after dose omission."""
    def sample(trace: IntegratedTrajectory) -> FloatArray:
        return change_pct(trace.weight_kg[[28, 56]], trace.weight_kg[0])
    return sample(pair["A"]), sample(pair["B"])


def gain(a: FloatArray, b: FloatArray, obs: FloatArray) -> FloatArray:
    """Signed reduction of RMSE with washout, vectorized over shared observations."""
    return np.sqrt(np.mean((b - obs)**2, axis=-1)) - np.sqrt(np.mean((a - obs)**2, axis=-1))


def uncertainty_box(a: FloatArray, b: FloatArray, obs: FloatArray, widths: FloatArray) -> dict:
    """Enclose the RMSE contrast over the full box and verify SSE signs at vertices."""
    if any(v.shape != (2,) for v in (a, b, obs, widths)) or np.any(widths < 0):
        raise ValueError("The prespecified box requires two visits and nonnegative half-widths.")
    axes = [np.linspace(y - w, y + w, 201) for y, w in zip(obs, widths, strict=True)]
    grid = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1)
    contrasts = gain(a, b, grid)
    # Each point lies within half a mesh step of a node. Each RMSE is 1-Lipschitz in RMS norm.
    margin = 2 * np.sqrt(np.mean((widths / 200)**2))
    vertices = np.array(list(product(*[(axis[0], axis[-1]) for axis in axes])))
    diff = np.sum((b - a) * (b + a - 2 * vertices), axis=1)
    return {"half_widths_pp": widths.tolist(), "lower_pp": float(contrasts.min() - margin),
            "upper_pp": float(contrasts.max() + margin), "mesh_margin_pp": float(margin),
            "min_sse_b_minus_a": float(diff.min()), "max_sse_b_minus_a": float(diff.max())}


def sensitivity(reference: Reference, observed: FloatArray) -> list[dict]:
    """Repeat the eight-week experiment using only the locked one-at-a-time scenarios."""
    base = reference.model(STEP_4_BASELINE_KG)
    values = {"absorption_per_day": base.pk.absorption_per_day,
              "apparent_clearance_l_per_day": base.pk.apparent_clearance_l_per_day,
              "apparent_volume_l": base.pk.apparent_volume_l,
              "ec50": base.pd.effect.ec50_nmol_per_l,
              "suppression": base.pd.suppression_at_reference_kcal_per_day}
    cases = []
    for key, value in values.items():
        factors = (0.9,) if key == "suppression" else (0.9, 1.1)
        for factor in factors:
            cases.append((key, factor, with_parameters(base, {key: value * factor}), 1e-9, 1e-11))
    for factor in (0.95, 1.05):
        cases.append(("baseline_weight", factor, reference.model(STEP_4_BASELINE_KG * factor), 1e-9, 1e-11))
    for rtol, atol in ((1e-7, 1e-9), (1e-11, 1e-13)):
        cases.append(("solver", 1.0, base, rtol, atol))
    rows = []
    for key, factor, model, rtol, atol in cases:
        before = run_in(model, 20, rtol=rtol, atol=atol)
        a, b = early_predictions(paired_follow_up(model, before, 8, rtol=rtol, atol=atol))
        rows.append({"coordinate": key, "factor": factor, "rtol": rtol, "atol": atol,
                     "rmse_a_pp": error_metrics(a-observed)["rmse_pp"],
                     "rmse_b_pp": error_metrics(b-observed)["rmse_pp"],
                     "gain_pp": float(gain(a, b, observed))})
    return rows


def score_visits(scenario: str, pair: Pair, points: list[dict], baseline_kg: float) -> tuple[list, dict]:
    """Score only post-anchor visits with the denominator specified by the source."""
    comparison = COMPARISONS[SCENARIOS[scenario]]
    weeks = np.array([int(p["week"]) for p in points])
    days = (weeks - comparison.anchor) * 7
    extension = scenario == "extension"
    observed = np.array([float(p["value"] if extension else p["observed_pct"]) for p in points])
    if extension:
        observed -= observed[0]
    elapsed = weeks - comparison.anchor
    windows = ({"all": (0, 52), "early": (0, 12), "middle": (12, 36), "late": (36, 52)}
               if extension else {"all": (0, 48), "early": (0, 8), "middle": (8, 24), "late": (24, 48)})
    rows, metrics = [], {}
    for model, trace in pair.items():
        denominator = baseline_kg if extension else trace.weight_kg[0]
        predicted = 100 * (trace.weight_kg[days] - trace.weight_kg[0]) / denominator
        residual = predicted - observed
        for i, week in enumerate(weeks):
            rows.append({"scenario": scenario, "model": model, "week": int(week), "n": int(points[i]["n"]),
                         "reference_week": 0 if extension else 20, "anchor_week": comparison.anchor,
                         "observed": float(observed[i]), "predicted": float(predicted[i]),
                         "residual_pp": float(residual[i])})
        metrics[model] = {}
        for window, (lo, hi) in windows.items():
            selected = (lo < elapsed) & (elapsed <= hi)
            weight_change = trace.weight_kg[hi * 7] - trace.weight_kg[lo * 7]
            obs_change = observed[elapsed == hi].item() - observed[elapsed == lo].item()
            metrics[model][window] = {
                "n_visits": int(selected.sum()), **error_metrics(residual[selected]),
                "predicted_kg_per_week": float(weight_change / (hi - lo)),
                "observed_pp_per_week": float(obs_change / (hi - lo)),
            }
    return rows, metrics


def write_csv(path: Path, rows: list[dict]) -> None:
    """Serialize rows in stable order with portable line endings."""
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(output: Path) -> dict:
    """Verify inputs, generate paired trajectories and apply the locked decision rule."""
    frozen = verify_archives()
    if any(content_sha256(PROCESSED / name) != checksum for name, checksum in INPUTS.items()):
        raise ValueError("M13 data differ from the pre-simulation freeze.")
    reference = load_references()["M09"]
    step = reference.model(STEP_4_BASELINE_KG)
    extension = reference.model(EXTENSION_BASELINE_KG)
    run4 = run_in(step, 20)
    run1 = run_in(extension, 68)
    off = replace(extension, lifestyle_deficit_kcal_per_day=0)
    continued = follow_up(step, run4, 48, continue_drug=True)
    protocols = {"withdrawal": (run4, step, paired_follow_up(step, run4, 48)),
                 "continued": (run4, step, {"A": continued, "B": continued}),
                 "extension": (run1, off, paired_follow_up(off, run1, 52))}
    fda = load_rows(PROCESSED / "m13_step4_fda40.csv")
    residuals, metrics, endpoints, daily, summaries = [], {}, {}, [], {}
    for scenario, (before, setting, pair) in protocols.items():
        comparison = COMPARISONS[SCENARIOS[scenario]]
        source = load_rows(PROCESSED / (comparison.file + ".csv"))
        if scenario == "extension":
            points = [p for p in curve_for(source, comparison.arm) if int(p["week"]) >= comparison.anchor]
        else:
            points = [p for p in fda if p["arm"] == comparison.arm]
        rows, metrics[scenario] = score_visits(scenario, pair, points, setting.baseline_weight_kg)
        residuals.extend(rows)
        endpoints[scenario], summaries[scenario] = {}, {}
        for model, trace in pair.items():
            summary = phase_summary(trace, setting)
            summaries[scenario][model] = summary
            endpoints[scenario][model] = [row for row in compare_published_endpoints(comparison, source, summary)
                if row["week"] == comparison.end and row["series"] in
                ("treatment_policy", "trial_product", "observed_phase_change")]
            for phase, trajectory, offset in (("run_in", before, 0), ("follow_up", trace, comparison.anchor)):
                for i, day in enumerate(trajectory.days):
                    daily.append({"scenario": scenario, "model": model, "phase": phase,
                                  "week": offset + day / 7, "weight_kg": trajectory.weight_kg[i],
                                  "concentration_nmol_l": trajectory.concentration_nmol_per_l[i],
                                  "suppression_kcal_day": trajectory.suppression_kcal_per_day[i]})
    a, b = early_predictions(protocols["withdrawal"][2])
    observed = np.array([r["observed"] for r in residuals if r["scenario"] == "withdrawal"
                         and r["model"] == "A" and r["week"] in (24, 28)])
    nominal = float(gain(a, b, observed))
    boxes = {"reading": uncertainty_box(a, b, observed, np.full(2, READING)),
             "reading_plus_2se": uncertainty_box(a, b, observed, READING + 2 * np.array([0.25, 0.35]))}
    scenarios = sensitivity(reference, observed)
    solver_gap = max(abs(row["gain_pp"] - nominal) for row in scenarios if row["coordinate"] == "solver")
    positive = all(v["min_sse_b_minus_a"] > 0 for v in boxes.values())
    negative = all(v["max_sse_b_minus_a"] < 0 for v in boxes.values())
    decision = "inconclusive"
    if solver_gap <= 0.001:
        if nominal > MIN_GAIN and positive and all(r["gain_pp"] > 0 for r in scenarios):
            decision = "A"
        elif nominal < -MIN_GAIN and negative and all(r["gain_pp"] < 0 for r in scenarios):
            decision = "B"
    payload = {"protocol_commit": FREEZE, "input_sha256_lf": {**frozen, **INPUTS},
               "initial_model_configuration": {"step4": asdict(step), "extension": asdict(extension)},
               "runtime": {"python": platform.python_version(), "numpy": np.__version__,
                           "scipy": scipy.__version__, "matplotlib": matplotlib.__version__},
               "metrics": metrics, "endpoints": endpoints, "model_summaries": summaries,
               "primary": {"gain_pp": nominal, "threshold_pp": MIN_GAIN, "decision": decision,
                           "uncertainty": boxes, "max_solver_delta_pp": solver_gap},
               "sensitivity": scenarios}
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / "visits.csv", residuals)
    write_csv(output / "trajectories.csv", daily)
    write_json(output / "metrics.json", payload)
    return payload


def main() -> None:
    """Run the deterministic validation and render its ten scientific panels."""
    from scripts.m13_figures import render

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    run(args.output)
    render(args.output)


if __name__ == "__main__":
    main()
