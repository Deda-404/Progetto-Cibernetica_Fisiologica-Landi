"""Verify the archived M09 configuration on STEP 4 and STEP 1 Extension."""

import argparse
import csv
from dataclasses import replace
import json
from pathlib import Path

import matplotlib
import numpy as np

from cibernetica.model import IntegratedModel
from cibernetica.scenarios import DAYS_PER_WEEK, STEP_4_RUN_IN_WEEKS, STEP_TREATMENT_WEEKS
from identification.config import Parameters, Partition
from identification.objective import ROOT, FloatArray, error_metrics, write_json
from simulations.calibration import COLORS, LABELS
from simulations.weight_regain import (
    EXTENSION_BASELINE_KG, EXTENSION_FOLLOW_UP_WEEKS, FROZEN, STEP_4_BASELINE_KG, follow_up,
    phase_summary, run_in, treatment_model,
)
from validation.withdrawal_benchmark import (
    COMPARISONS, CSV_NAME, JSON_NAME, PROCESSED, Comparison, compare_phase, compare_published_endpoints,
    content_sha256, curve_for, load_rows,
)

matplotlib.use("Agg")
from matplotlib import pyplot as plt


M07_HASHES = {
    CSV_NAME: "1704f7064195e3f26d6fdd3b0a33e00693f4cd38dc8f23f7ff2eb1198cde5d46",
    JSON_NAME: "d49de9f674269f24d4426c7f1a6ac006c5e71a934ca571f5ee303462fb80114d",
}
NATIVE = "from_week_zero"
ANCHORED = "change_since_anchor_in_pp_of_baseline"
METRIC_KEYS = ("rmse_pp", "mae_pp", "bias_pp", "max_abs_error_pp", "end_residual_pp")
VISITS = {
    "S07-A": (20, 24, 28, 36, 44, 52, 60, 68),
    "S07-B": (20, 24, 28, 36, 44, 52, 60, 68),
    "S07-C": (68, 75, 80, 104, 120),
}
CALIBRATION = ROOT / "results" / "metrics" / "calibration.json"
Trace = tuple[FloatArray, FloatArray]


def remove_pd_immediately(model: IntegratedModel) -> IntegratedModel:
    """Disable pharmacological intake and gain effects while preserving PK and metabolism."""
    return replace(model, pd=replace(model.pd, suppression_at_reference_kcal_per_day=0,
                                     gain_reduction_at_reference_kcal_per_kg_day=0))


def forecast_protocols(
    parameters: Parameters, partition: Partition, *, counterfactual: bool = False,
) -> tuple[dict[str, Trace], dict[str, dict], dict[str, dict]]:
    """Run each protocol with fixed PD and transfer every state at the phase boundary."""
    traces, summaries, hypothetical = {}, {}, {}
    for baseline, anchor, follow_weeks, labels in (
        (STEP_4_BASELINE_KG, STEP_4_RUN_IN_WEEKS, STEP_TREATMENT_WEEKS - STEP_4_RUN_IN_WEEKS, ("S07-A", "S07-B")),
        (EXTENSION_BASELINE_KG, STEP_TREATMENT_WEEKS, EXTENSION_FOLLOW_UP_WEEKS, ("S07-C",)),
    ):
        model = parameters.apply(treatment_model(baseline, partition=partition))
        before = run_in(model, anchor)
        for label in labels:
            after_model = replace(model, lifestyle_deficit_kcal_per_day=0) if label == "S07-C" else model
            after = follow_up(after_model, before, follow_weeks, continue_drug=label == "S07-A")
            summaries[label] = phase_summary(after, after_model)
            traces[label] = (
                np.concatenate((before.days[:-1], before.days[-1] + after.days)),
                np.concatenate((before.weight_kg[:-1], after.weight_kg)),
            )
            if counterfactual and label != "S07-A":
                hold_gain = replace(
                    after_model.pd, baseline_gain_kcal_per_kg_day=float(before.gain_kcal_per_kg_day[-1]),
                    gain_reduction_at_reference_kcal_per_kg_day=0,
                )
                hypothetical[label] = {}
                for name, modified in (("hold_gain_at_withdrawal", replace(after_model, pd=hold_gain)),
                                       ("remove_pd_immediately", remove_pd_immediately(after_model))):
                    hypothetical[label][name] = phase_summary(follow_up(modified, before, follow_weeks), modified)
                if label == "S07-C":
                    hypothetical[label]["maintain_lifestyle"] = phase_summary(
                        follow_up(model, before, follow_weeks), model,
                    )
    return traces, summaries, hypothetical


def score(
    label: str, comparison: Comparison, observations: list[dict[str, str]], trace: Trace, summary: dict,
) -> tuple[dict, list[dict]]:
    """Extend the unchanged M07 metric definition with bias and maximum error."""
    curve = curve_for(observations, comparison.arm)
    scored = [row for row in curve if comparison.anchor <= int(row["week"]) <= comparison.end]
    source, doi = ("Fig. 1A p. 1557", "10.1111/dom.14725") if label == "S07-C" else (
        "Fig. 2C p. 1421", "10.1001/jama.2021.3224")
    if (tuple(int(row["week"]) for row in scored) != VISITS[label]
            or any(row["source"] != source or row["doi"] != doi or int(row["n"]) <= 0 for row in scored)):
        raise ValueError(f"Unexpected observations for {label}.")
    metrics, residuals = compare_phase(comparison, curve, *trace)
    for axis, column in ((NATIVE, "native_residual_pp"), (ANCHORED, "anchored_residual_pp")):
        metrics[axis].update(error_metrics(np.array([row[column] for row in residuals[1:]])))
    metrics["published_endpoints"] = compare_published_endpoints(comparison, observations, summary)
    return metrics, residuals


def plot_validation(output: Path, results: dict, traces: dict[str, dict[str, Trace]], rows: list[dict]) -> None:
    """Overlay the original-partition comparators and show anchored residuals by visit."""
    fig, axes = plt.subplots(2, 3, figsize=(14.3, 6.9), layout="constrained", sharex="col")
    fig.suptitle("STEP 4 e STEP 1 Extension · verifica delle previsioni congelate")
    selected = results["selected_key"]
    for j, (label, comparison) in enumerate(COMPARISONS.items()):
        ax, residual_ax = axes[:, j]
        ax.set(title=comparison.caption, ylabel="Δ peso da settimana 0 (%)" if j == 0 else "")
        residual_ax.set(xlabel="Settimana del trial", ylabel="Residuo dal cambio di fase (pp)" if j == 0 else "")
        ax.axvline(comparison.anchor, color="#888888", ls=":", linewidth=0.8)
        residual_ax.axhline(0, color="#888888", linewidth=0.8)
        for key, scenario_traces in traces.items():
            if key != "M07" and not key.startswith("original/"):
                continue
            name = key.split("/")[-1]
            days, weights = scenario_traces[label]
            ax.plot(days / DAYS_PER_WEEK, 100 * (weights / weights[0] - 1), color=COLORS[name],
                    label=LABELS[name] + (" · scelto" if key == selected else ""))
            visits = [row for row in rows if row["setting"] == key and row["scenario"] == label]
            residual_ax.plot([row["week"] for row in visits], [row["anchored_residual_pp"] for row in visits],
                             color=COLORS[name], marker=".", lw=1.3)
        observations = [row for row in rows if row["setting"] == "M07" and row["scenario"] == label]
        ax.scatter([row["week"] for row in observations],
                   [row["observed_change_from_week_zero_pct"] for row in observations],
                   facecolor="white", edgecolor="#222222", zorder=4, label="Visite osservate")
        ax.legend(fontsize=8, loc="best")
        for panel in (ax, residual_ax):
            panel.grid(alpha=0.2)
    fig.savefig(output, dpi=170)
    plt.close(fig)


def run_validation(calibration_path: Path, output_dir: Path, *, processed: Path = PROCESSED, frozen: Path = FROZEN) -> None:
    """Apply the saved STEP 1 fit, benchmark against M07 and write only M09 artifacts."""
    calibration = json.loads(calibration_path.read_text(encoding="utf-8"))
    selected = calibration["selected"]
    if selected is None or calibration["series"] != "observed_on_treatment":
        raise ValueError("A selected STEP 1 on-treatment calibration is required.")
    selected_key = f"{selected['partition']}/{selected['candidate']}"
    if selected["parameters"] != calibration["candidates"][selected["partition"]][selected["candidate"]]["coordinates"]:
        raise ValueError("The frozen selection does not match its calibrated parameters.")
    hashes = {name: content_sha256(frozen / name) for name in M07_HASHES}
    if hashes != M07_HASHES:
        raise ValueError("The M07 prediction files do not match the frozen hashes.")
    records = load_rows(frozen / CSV_NAME)
    archived = json.loads((frozen / JSON_NAME).read_text(encoding="utf-8"))
    m07_traces = {}
    for label in COMPARISONS:
        rows = [row for row in records if row["scenario"] == label]
        m07_traces[label] = tuple(np.array([float(row[column]) for row in rows])
                                  for column in ("day", "weight_kg"))
    traces = {"M07": m07_traces}
    summaries = {"M07": archived["primary"]}
    datasets = {name: load_rows(processed / f"{name}.csv") for name in ("step_4", "step_1_extension")}
    results = {
        "calibration_sha256_lf": content_sha256(calibration_path), "m07_frozen_sha256_lf": hashes,
        "observation_sha256_lf": {name: content_sha256(processed / f"{name}.csv") for name in datasets},
        "selected_key": selected_key, "selected_configuration": selected, "benchmark": {},
        "counterfactuals": {"M07": archived["counterfactuals"]},
    }
    for partition, candidates in calibration["candidates"].items():
        for name, candidate in candidates.items():
            if name == "M07" or candidate["best"] is None:
                continue
            key = f"{partition}/{name}"
            traces[key], summaries[key], counter = forecast_protocols(
                Parameters(**candidate["coordinates"]), partition,
                counterfactual=key in (selected_key, "original/PD1_Emax"),
            )
            if counter:
                results["counterfactuals"][key] = counter

    residuals = []
    for key, setting in traces.items():
        results["benchmark"][key] = {}
        for label, comparison in COMPARISONS.items():
            summary = summaries[key][label]
            metrics, scored = score(label, comparison, datasets[comparison.file], setting[label], summary)
            results["benchmark"][key][label] = {"model_recovery": summary, "comparison": metrics}
            residuals.extend({"setting": key, "scenario": label, **row} for row in scored)
    for key, setting in results["benchmark"].items():
        if key == "M07":
            continue
        for label, scenario in setting.items():
            previous = results["benchmark"]["M07"][label]["comparison"]
            scenario["delta_vs_m07"] = {
                axis: {metric: scenario["comparison"][axis][metric] - previous[axis][metric] for metric in METRIC_KEYS}
                for axis in (NATIVE, ANCHORED)
            }

    metrics, figures = output_dir / "metrics", output_dir / "figures"
    metrics.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    write_json(metrics / "clinical_validation.json", results)
    with (metrics / "clinical_validation_residuals.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(residuals[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(residuals)
    plot_validation(figures / "clinical_validation.png", results, traces, residuals)


def main() -> None:
    """Verify a saved calibration without rerunning or selecting the fit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calibration", type=Path, default=CALIBRATION)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    run_validation(args.calibration, args.output_dir)


if __name__ == "__main__":
    main()
