"""Score frozen group trajectories against observed STEP visits without fitting."""

import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import matplotlib
import numpy as np
from numpy.typing import NDArray

from cibernetica.scenarios import DAYS_PER_WEEK

matplotlib.use("Agg")
from matplotlib import pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
CSV_NAME = "weight_regain_frozen.csv"
JSON_NAME = "weight_regain_frozen.json"
FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class Comparison:
    """Identify the cohort, phase boundary and final scheduled visit."""

    file: str
    arm: str
    anchor: int
    end: int
    caption: str
    color: str


COMPARISONS = {
    "S07-A": Comparison("step_4", "continued_semaglutide", 20, 68, "STEP 4 · prosecuzione", "#226680"),
    "S07-B": Comparison("step_4", "switched_to_placebo", 20, 68, "STEP 4 · sospensione", "#a74323"),
    "S07-C": Comparison("step_1_extension", "semaglutide", 68, 120, "Extension · sospensione", "#5d4893"),
}


def load_rows(path: Path) -> list[dict[str, str]]:
    """Read a UTF-8 CSV table with named columns."""
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def curve_for(rows: list[dict[str, str]], arm: str) -> list[dict[str, str]]:
    """Select means from the observed in-trial figure with week-zero reference."""
    return sorted(
        (row for row in rows if row["series"] == "observed_in_trial" and row["arm"] == arm
         and row["unit"] == "percent" and row["reference_week"] == "0"),
        key=lambda row: int(row["week"]),
    )


def compare_phase(
    comparison: Comparison, observations: list[dict[str, str]], days: FloatArray, weights: FloatArray,
) -> tuple[dict, list[dict]]:
    """Score at scheduled visits on the native axis and relative to each phase-start mean."""
    phase = [row for row in observations if comparison.anchor <= int(row["week"]) <= comparison.end]
    weeks = np.array([int(row["week"]) for row in phase])
    if (weeks.size < 2 or weeks[0] != comparison.anchor or weeks[-1] != comparison.end
            or np.any(np.diff(weeks) <= 0)):
        raise ValueError("The clinical phase needs distinct visits including both phase endpoints.")
    if (days[0] != 0 or np.any(np.diff(days) <= 0) or days[-1] < weeks[-1] * DAYS_PER_WEEK):
        raise ValueError("The forecast must span the clinical phase and start at week zero.")

    observed = np.array([float(row["value"]) for row in phase])
    predicted = 100 * (np.interp(weeks * DAYS_PER_WEEK, days, weights) / weights[0] - 1)
    native = predicted - observed
    anchored = native - native[0]
    elapsed = weeks - weeks[0]
    residual_rows = [
        {"week": int(weeks[i]), "weeks_since_anchor": int(elapsed[i]), "n": int(row["n"]),
         "observed_change_from_week_zero_pct": float(observed[i]),
         "predicted_change_from_week_zero_pct": float(predicted[i]), "native_residual_pp": float(native[i]),
         "observed_change_since_anchor_pp_of_baseline": float(observed[i] - observed[0]),
         "predicted_change_since_anchor_pp_of_baseline": float(predicted[i] - predicted[0]),
         "anchored_residual_pp": float(anchored[i]), "reading_uncertainty_pp": float(row["reading_uncertainty_pp"]),
         "source": row["source"], "doi": row["doi"]}
        for i, row in enumerate(phase)
    ]

    # Interpolate the group trajectory between visits, only where the half-loss threshold is crossed.
    target = observed[0] / 2
    crossing = np.flatnonzero(observed >= target)
    half_days = None
    if observed[0] < 0 and crossing.size:
        j = int(crossing[0])
        half_days = float(DAYS_PER_WEEK * np.interp(
            target, observed[j - 1:j + 1], elapsed[j - 1:j + 1],
        ))

    phase_metrics = {
        "anchor_week": comparison.anchor, "end_week": comparison.end, "n_scored_visits": int(weeks.size - 1),
        "anchor_residual_pp": float(native[0]),
        "observed_anchor_pct_of_baseline": float(observed[0]),
        "observed_end_pct_of_baseline": float(observed[-1]),
        "observed_group_loss_recovered_pct": float(100 * (observed[-1] - observed[0]) / -observed[0])
        if observed[0] < 0 else None,
        "observed_group_days_to_half_regain_interpolated": half_days,
        "interval_rates_pp_of_baseline_per_week": [
            {"start_week": int(weeks[i - 1]), "end_week": int(weeks[i]),
             "observed": float((observed[i] - observed[i - 1]) / (weeks[i] - weeks[i - 1])),
             "predicted": float((predicted[i] - predicted[i - 1]) / (weeks[i] - weeks[i - 1]))}
            for i in range(1, weeks.size)
        ],
    }
    for name, residual, clinical, simulation in (
        ("from_week_zero", native, observed, predicted),
        ("change_since_anchor_in_pp_of_baseline", anchored, observed - observed[0], predicted - predicted[0]),
    ):
        scored = residual[1:]
        phase_metrics[name] = {
            "rmse_pp": float(np.sqrt(np.mean(scored**2))), "mae_pp": float(np.mean(np.abs(scored))),
            "end_residual_pp": float(scored[-1]),
            "observed_end_value": float(clinical[-1]), "predicted_end_value": float(simulation[-1]),
        }
    return phase_metrics, residual_rows


def compare_published_endpoints(comparison: Comparison, rows: list[dict[str, str]], model: dict) -> list[dict]:
    """Compare exact reported outcomes outside the observed longitudinal score."""
    endpoints = []
    for row in rows:
        if row["arm"] != comparison.arm:
            continue
        week, series, unit = int(row["week"]), row["series"], row["unit"]
        ref = int(row["reference_week"]) if row["reference_week"] else None
        if series == "observed_weight" and week in (comparison.anchor, comparison.end):
            predicted = model["phase_start_weight_kg" if week == comparison.anchor else "end_weight_kg"]
        elif series == "observed_change" and week in (comparison.anchor, comparison.end):
            weight = model["phase_start_weight_kg" if week == comparison.anchor else "end_weight_kg"]
            delta = weight - model["baseline_weight_kg"]
            predicted = delta if unit == "kg" else 100 * delta / model["baseline_weight_kg"]
        elif series in ("treatment_policy", "trial_product") and week == comparison.end:
            if unit == "kg":
                predicted = model["signed_weight_change_kg"]
            elif ref == comparison.anchor:
                predicted = model["change_pct_of_phase_start"]
            else:
                predicted = 100 * (model["end_weight_kg"] / model["baseline_weight_kg"] - 1)
        elif series == "observed_phase_change" and week == comparison.end:
            predicted = model[{
                "kg": "signed_weight_change_kg", "percent": "change_pct_of_phase_start",
                "percentage_points": "change_pct_of_baseline",
            }[unit]]
        else:
            continue
        endpoints.append({
            "series": series, "week": week, "reference_week": ref, "unit": unit,
            "observed": float(row["value"]), "predicted": predicted,
            "residual": predicted - float(row["value"]),
            "n": int(row["n"]) if row["n"] else None,
            "sd": float(row["sd"]) if row["sd"] else None,
            "ci95": [float(row["ci95_low"]), float(row["ci95_high"])] if row["ci95_low"] else None,
            "source": row["source"], "doi": row["doi"],
        })
    return endpoints


def plot_results(
    output: Path, curves: dict[str, dict[str, FloatArray]], datasets: dict[str, list[dict[str, str]]],
) -> None:
    """Draw clinical weight overlays and the simulated post-boundary mechanisms."""
    fig, axes = plt.subplots(3, 2, figsize=(13.5, 11.5), layout="constrained")
    fig.suptitle("Semaglutide · prosecuzione e recupero ponderale | M07", fontsize=17)
    weight_4, weight_extension, pk, gain, energy, composition = axes.flat
    weight_4.set(title="A   STEP 4 · peso", xlabel="Settimana dall’inizio del run-in", ylabel="Δ peso da settimana 0 (%)")
    weight_extension.set(title="B   STEP 1 Extension · peso", xlabel="Settimana dalla randomizzazione",
                         ylabel="Δ peso da settimana 0 (%)")
    pk.set(title="C   Esposizione al farmaco", ylabel="Concentrazione (nmol/L)", xlim=(0, 12))
    gain.set(title="D   Retroazione dell’appetito", ylabel="Guadagno (kcal/kg/giorno)", xlim=(0, 12))
    energy.set(title="E   Apporto e dispendio energetico", ylabel="Δ dalla fine della fase iniziale (kcal/giorno)")
    composition.set(title="F   Composizione corporea", ylabel="Δ dalla fine della fase iniziale (kg)")
    for ax in (pk, gain, energy, composition):
        ax.set_xlabel("Settimane dal cambio di fase")
    for ax in axes.flat:
        ax.grid(alpha=0.22)
        ax.spines[["top", "right"]].set_visible(False)

    run_in = curve_for(datasets["step_4"], "pooled_run_in")
    weight_4.scatter([int(row["week"]) for row in run_in], [float(row["value"]) for row in run_in],
                     color="#4d5355", marker="x", label="Run-in osservato")
    for ax, anchor in ((weight_4, 20), (weight_extension, 68)):
        ax.axvline(anchor, color="#666666", linestyle=":", linewidth=1)
    for label, comparison in COMPARISONS.items():
        trace = curves[label]
        week = trace["day"] / DAYS_PER_WEEK
        weight = trace["weight_kg"]
        phase = week >= comparison.anchor
        elapsed = week[phase] - comparison.anchor
        color = comparison.color
        ax = weight_extension if label == "S07-C" else weight_4
        shown = phase if label == "S07-B" else np.ones(week.size, dtype=bool)
        ax.plot(week[shown], 100 * (weight[shown] / weight[0] - 1), color=color, label=comparison.caption)
        points = curve_for(datasets[comparison.file], comparison.arm)
        ax.scatter([int(row["week"]) for row in points], [float(row["value"]) for row in points],
                   facecolors="white", edgecolors=color, s=25, zorder=4)
        pk.plot(elapsed, trace["concentration_nmol_per_l"][phase], color=color)
        gain.plot(elapsed, trace["gain_kcal_per_kg_day"][phase], color=color)
        # Reference the day-zero value on the pre-switch side, including the Extension lifestyle step.
        for target, columns in (
            (energy, ("intake_kcal_per_day", "expenditure_kcal_per_day")),
            (composition, ("fat_kg", "fat_free_kg")),
        ):
            for column, line in zip(columns, ("-", "--"), strict=True):
                initial = trace[column][phase][0]
                if column == "intake_kcal_per_day":
                    lifestyle = trace["lifestyle_deficit_kcal_per_day"]
                    boundary = int(np.flatnonzero(phase)[0])
                    initial -= lifestyle[boundary - 1] - lifestyle[boundary]
                target.plot(elapsed, trace[column][phase] - initial, color=color, linestyle=line)
    placebo = curve_for(datasets["step_1_extension"], "placebo")
    weight_extension.scatter([int(row["week"]) for row in placebo], [float(row["value"]) for row in placebo],
                             color="#666666", marker="x", s=19, label="Placebo osservato")
    for ax in (weight_4, weight_extension):
        ax.scatter([], [], facecolors="white", edgecolors="#444444", s=25, label="Visite osservate")
        ax.legend(fontsize=9)
    for ax, labels in ((energy, ("Apporto", "Dispendio")), (composition, ("Massa grassa", "Massa priva di grasso"))):
        for caption, line in zip(labels, ("-", "--"), strict=True):
            ax.plot([], [], color="#444444", linestyle=line, label=caption)
        ax.legend(fontsize=9)
    fig.savefig(output, dpi=200)
    plt.close(fig)


def content_sha256(path: Path) -> str:
    """Hash the tracked content regardless of platform-specific end-of-line conversion."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def run_benchmark(prediction_dir: Path, output_dir: Path) -> None:
    """Generate metrics, per-visit residuals and plots from the archived prediction."""
    files = [prediction_dir / CSV_NAME, prediction_dir / JSON_NAME]
    frozen = json.loads(files[1].read_text(encoding="utf-8"))
    records = load_rows(files[0])
    datasets = {file: load_rows(PROCESSED / f"{file}.csv") for file in ("step_4", "step_1_extension")}
    curves, comparisons = {}, {}
    residuals = []
    for label, comparison in COMPARISONS.items():
        matching = [record for record in records if record["scenario"] == label]
        trace = {column: np.array([float(row[column]) for row in matching])
                 for column in matching[0] if column != "scenario"}
        curves[label] = trace
        data = datasets[comparison.file]
        comparison_metrics, rows = compare_phase(comparison, curve_for(data, comparison.arm),
                                                 trace["day"], trace["weight_kg"])
        comparison_metrics["published_endpoints"] = compare_published_endpoints(
            comparison, data, frozen["primary"][label],
        )
        comparisons[label] = comparison_metrics
        residuals.extend({"scenario": label, **row} for row in rows)

    metrics = output_dir / "metrics"
    figures = output_dir / "figures"
    metrics.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    with (metrics / "weight_regain.json").open("w", encoding="utf-8", newline="\n") as handle:
        json.dump({"frozen_sha256_lf": {path.name: content_sha256(path) for path in files},
                   **frozen, "clinical_benchmark": comparisons}, handle, indent=2, allow_nan=False)
        handle.write("\n")
    with (metrics / "weight_regain_residuals.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(residuals[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(residuals)
    plot_results(figures / "weight_regain.png", curves, datasets)
