"""Run and archive the STEP 1 calibration before any withdrawal data are loaded."""

import argparse
from dataclasses import asdict
import hashlib
from pathlib import Path

import matplotlib

from identification.config import (
    HILL_SPECS, M07, MAX_NFEV, PARTITIONS, PD0_SPECS, PD1_SPECS, REFERENCE, SEED, STARTS, TOL, Parameters,
)
from identification.fit import adequate_jacobian, diagnose_shape, fit_multistart, selection_checks
from identification.objective import ROOT, STEP_ONE, StepObjective, error_metrics, load_step_one, write_json

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def predictions(objective: StepObjective, parameters: Parameters) -> dict:
    """Record modeled and observed changes at every scored STEP 1 visit."""
    arm_predictions = {}
    for array, target in zip(objective.predict(parameters), objective.targets, strict=True):
        residuals = array - target.percent_from_baseline
        arm_predictions[target.arm] = {
            "baseline_kg": target.baseline_kg, "metrics": error_metrics(residuals),
            "visits": [
                {"week": week, "n": n, "observed_pct": float(obs), "predicted_pct": float(pred), "residual_pp": float(err)}
                for week, n, obs, pred, err in zip(target.weeks, target.counts, target.percent_from_baseline,
                                                  array, residuals, strict=True)
            ],
        }
    return {"arms": arm_predictions, "metrics": error_metrics(objective.residuals(parameters))}


def summarize_parameters(parameters: Parameters) -> dict:
    """Retain fitted coordinates and translate the gain reduction to reference exposure."""
    return {"coordinates": asdict(parameters), "gain_reduction_at_reference": parameters.gain_reduction_at_reference}


def calibrate() -> dict:
    """Fit model candidates using only the predefined STEP 1 series."""
    targets = load_step_one()
    payload = {
        "protocol": "docs/identification_protocol.md",
        "calibration_source": "data/processed/step_1.csv", "series": "observed_on_treatment",
        "calibration_csv_sha256_lf": hashlib.sha256(STEP_ONE.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
        "optimizer": {"method": "trf", "seed": SEED, "starts": STARTS, "max_nfev": MAX_NFEV, "tolerance": TOL},
        "reference_concentration_nmol_per_l": REFERENCE, "weights": 1,
        "candidates": {}, "selection_by_partition": {},
    }
    for partition in PARTITIONS:
        objective = StepObjective(targets, partition)
        candidates = {
            "M07": {**summarize_parameters(M07), **predictions(objective, M07)},
            "PD0_Emax": fit_multistart(objective.residuals, PD0_SPECS),
            "PD1_Emax": fit_multistart(objective.residuals, PD1_SPECS),
        }
        pd0, pd1 = candidates["PD0_Emax"], candidates["PD1_Emax"]
        pd1_gates = selection_checks(pd0, pd1, "gain_fraction")
        selected = None if pd0["best"] is None else "PD0_Emax"
        if all(pd1_gates.values()):
            selected = "PD1_Emax"
        shape = diagnose_shape(objective.residuals, pd1) if pd1["best"] is not None else None
        hill_eligible = bool(selected == "PD1_Emax" and shape and adequate_jacobian(shape["hill_only"]))
        hill_gates = None
        if hill_eligible:
            hill_fit = fit_multistart(objective.residuals, HILL_SPECS)
            candidates["PD1_Hill"] = hill_fit
            hill_gates = selection_checks(pd1, hill_fit, "hill")
            if all(hill_gates.values()):
                selected = "PD1_Hill"
        for candidate in candidates.values():
            if candidate.get("best") is not None:
                parameters = Parameters(**candidate["best"]["parameters"])
                candidate.update({**summarize_parameters(parameters), **predictions(objective, parameters)})
        payload["selection_by_partition"][partition] = {
            "choice": selected, "pd1_gates": pd1_gates, "shape_diagnostics": shape,
            "hill_eligible": hill_eligible, "hill_gates": hill_gates,
        }
        payload["candidates"][partition] = candidates
    choice = payload["selection_by_partition"]["original"]["choice"]
    payload["selected"] = {"partition": "original", "candidate": choice,
                           "parameters": payload["candidates"]["original"][choice]["coordinates"]} if choice else None
    return payload


COLORS = {"M07": "#777777", "PD0_Emax": "#00798c", "PD1_Emax": "#b94f2d", "PD1_Hill": "#694b9a"}
LABELS = {"M07": "M07", "PD0_Emax": "PD0/Emax", "PD1_Emax": "PD1/Emax", "PD1_Hill": "PD1/Hill"}


def plot_calibration(payload: dict, output: Path) -> None:
    """Plot the primary partition's arm trajectories and residuals on shared visit axes."""
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 6.7), layout="constrained", sharex="col")
    fig.suptitle("STEP 1 · calibrazione sulle visite osservate on-treatment")
    for j, (arm, title) in enumerate((("semaglutide", "Semaglutide"), ("placebo", "Placebo"))):
        upper, lower = axes[:, j]
        upper.set(title=title, ylabel="Δ peso da settimana 0 (%)")
        lower.set(xlabel="Settimana dalla randomizzazione", ylabel="Residuo (pp)")
        lower.axhline(0, color="#888888", linewidth=0.8)
        for name, candidate in payload["candidates"]["original"].items():
            if "arms" not in candidate:
                continue
            visits = candidate["arms"][arm]["visits"]
            x = [row["week"] for row in visits]
            upper.plot([0, *x], [0, *(row["predicted_pct"] for row in visits)],
                       color=COLORS[name], label=LABELS[name])
            lower.plot(x, [row["residual_pp"] for row in visits], color=COLORS[name], marker=".", linewidth=1.2)
        upper.scatter([0, *x], [0, *(row["observed_pct"] for row in visits)],
                      facecolor="white", edgecolor="#222222", label="Visite osservate", zorder=4)
        upper.legend(fontsize=8)
        for ax in (upper, lower):
            ax.grid(alpha=0.2)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def plot_parameters(payload: dict, output: Path) -> None:
    """Compare M07 and fitted estimates in physical units across partitions."""
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 6.8), layout="constrained")
    fig.suptitle("STEP 1 · parametri fissati e stime per partizione energetica")
    for ax, (name, caption) in zip(axes.flat, (
        ("deficit", "Deficit efficace (kcal/giorno)"),
        ("suppression", "Soppressione al riferimento (kcal/giorno)"),
        ("gain_reduction_at_reference", "Riduzione del guadagno al riferimento (kcal/kg/giorno)"),
        ("hill", "Coefficiente di Hill (adimensionale)"),
    ), strict=True):
        x = 0
        ticks, labels = [], []
        for partition in PARTITIONS:
            for model, result in payload["candidates"][partition].items():
                if "coordinates" not in result:
                    continue
                value = result.get(name, result["coordinates"].get(name))
                ax.scatter(x, value, color=COLORS[model], marker="o" if partition == "original" else "s", s=44)
                ticks.append(x)
                labels.append(f"{LABELS[model]}\n{'orig.' if partition == 'original' else 'mod.'}")
                x += 1
            x += 0.35
        ax.set(title=caption, xticks=ticks, xticklabels=labels, ylim=(0, None))
        ax.grid(axis="y", alpha=0.22)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def main() -> None:
    """Run M09 calibration and save its configuration, diagnostics and figures."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    metrics, figures = args.output_dir / "metrics", args.output_dir / "figures"
    metrics.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    payload = calibrate()
    write_json(metrics / "calibration.json", payload)
    plot_calibration(payload, figures / "calibration.png")
    plot_parameters(payload, figures / "parameter_comparison.png")
    if payload["selected"] is None:
        raise SystemExit("No primary model could be selected. See the saved calibration diagnostics.")


if __name__ == "__main__":
    main()
