"""Render M12 figures from archived fits, nominal schedules and published counts."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
import numpy as np

from cibernetica.scenarios import DAYS_PER_WEEK, STEP_4_RUN_IN_WEEKS, STEP_TREATMENT_WEEKS, nominal_step_doses
from delivery.simulator import Simulation, preset, simulate
from scripts.m12_analysis import COMMON, EVENT_LABELS, ROOT

INK = "#263b50"
TEAL = "#11756e"
CLAY = "#a34f37"
MUTED = "#526575"
STYLE = {
    "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.alpha": 0.25, "pdf.fonttype": 42,
}


def save(fig: Figure, destination: Path) -> None:
    """Export a vector figure with no timestamp metadata."""
    fig.savefig(destination, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def calibration_plot(destination: Path) -> None:
    """Display the on-treatment STEP 1 visits and the actual objective residuals."""
    data = json.loads((ROOT / "results/metrics/calibration.json").read_text(encoding="utf-8"))
    selected = data["selected"]
    arms = data["candidates"][selected["partition"]][selected["candidate"]]["arms"]
    fig, (weight, error) = plt.subplots(2, 1, figsize=(8.7, 5), sharex=True, layout="constrained",
                                        gridspec_kw={"height_ratios": (2, 1)})
    for arm, label, color in (("semaglutide", "Semaglutide", TEAL), ("placebo", "Placebo", CLAY)):
        visits = arms[arm]["visits"]
        weeks = [row["week"] for row in visits]
        weight.plot([0, *weeks], [0, *(row["predicted_pct"] for row in visits)], color=color, label=label)
        weight.scatter(weeks, [row["observed_pct"] for row in visits], color=color, facecolors="white", zorder=3)
        error.plot(weeks, [row["residual_pp"] for row in visits], "o-", color=color, markersize=4)
    weight.set(ylabel="Variazione dal basale (%)")
    weight.legend(loc="lower left", frameon=False)
    error.axhline(0, color=MUTED, linewidth=0.9)
    error.set(xlabel="Settimane dalla randomizzazione STEP 1", ylabel="Residuo (pp)")
    save(fig, destination)


def recovery_plot(cases: dict[str, Simulation], destination: Path) -> None:
    """Compare archived model protocols with matching observed weight visits."""
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.8), sharey=True, layout="constrained")
    panels = (
        ("STEP 4", ("S07-B", "S07-A"), STEP_4_RUN_IN_WEEKS),
        ("STEP 1 Extension", ("S07-C",), STEP_TREATMENT_WEEKS),
    )
    for axis, (title, codes, phase_week) in zip(axes, panels, strict=True):
        for code in codes:
            result = cases[code]
            color = TEAL if code != "S07-A" else CLAY
            label = "Prosecuzione" if code == "S07-A" else "Sospensione"
            axis.plot(result.series["week"], result.series["weight_change_pct"], color=color, label=label)
            axis.scatter([int(row["week"]) for row in result.clinical],
                         [float(row["value"]) for row in result.clinical],
                         color=color, facecolors="white", s=18, zorder=3)
        last_dose_week = nominal_step_doses(phase_week)[-1].day / DAYS_PER_WEEK
        axis.axvline(last_dose_week, color=MUTED, linestyle=":", linewidth=1.25)
        axis.axvline(phase_week, color=INK, linestyle="--", linewidth=1.1)
        axis.set(title=title, xlabel="Settimane dall’inizio del protocollo",
                 xlim=(0, cases[codes[0]].series["week"][-1] + 1))
        axis.legend(loc="lower left", fontsize=9, frameon=False)
    axes[0].set_ylabel("Variazione dal basale (%)")
    fig.legend(handles=[
        Line2D([], [], color=MUTED, linestyle=":", label="Ultima dose nominale nel ramo di sospensione"),
        Line2D([], [], color=INK, linestyle="--", label="Cambio di fase"),
        Line2D([], [], color=INK, marker="o", markerfacecolor="white", linestyle="none", label="Visite osservate"),
    ], loc="outside lower center", ncol=3, fontsize=9, frameon=False)
    save(fig, destination)


def event_plot(events: dict, destination: Path) -> None:
    """Plot the raw risk differences and their within-study score intervals."""
    selected = (*COMMON, "abdominal_pain", "all_gi", "serious_ae", "discontinuation_any")
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.7), sharex=True, sharey=True, layout="constrained")
    for axis, study in zip(axes, ("STEP 1", "STEP 4"), strict=True):
        rows = [events[study][item] for item in selected]
        positions = np.arange(len(rows))
        estimates = np.array([row["difference_pp"] for row in rows])
        lower, upper = np.array([row["ci95_pp"] for row in rows]).T
        axis.errorbar(estimates, positions, xerr=[estimates - lower, upper - estimates], fmt="o",
                      color=TEAL if study == "STEP 1" else CLAY, capsize=3)
        axis.axvline(0, color=MUTED, linewidth=1)
        axis.set(title=study, yticks=positions, yticklabels=[EVENT_LABELS[item] for item in selected],
                 xlabel="Differenza assoluta (pp)")
        axis.grid(axis="y", visible=False)
    axes[0].invert_yaxis()
    save(fig, destination)


def resolution_plot(events: dict, destination: Path) -> None:
    """Display published per-episode durations for the four STEP 1 symptoms."""
    fig, axis = plt.subplots(figsize=(7.9, 3.25), layout="constrained")
    y = np.arange(len(COMMON))
    for col, offset, color, label in (("active", -0.15, TEAL, "Semaglutide"), ("control", 0.15, CLAY, "Placebo")):
        values = [float(events["STEP 1"][event][f"{col}_median_days"]) for event in COMMON]
        axis.barh(y + offset, values, height=0.26, color=color, label=label)
    axis.set(yticks=y, yticklabels=[EVENT_LABELS[event] for event in COMMON], xlabel="Durata mediana per episodio (giorni)")
    axis.grid(axis="y", visible=False)
    axis.invert_yaxis()
    axis.legend(frameon=False, loc="upper right")
    save(fig, destination)


def timeline_plot(extension: Simulation, destination: Path) -> None:
    """Relate nominal PK and weight to the extension's documented data collection."""
    fig, (pk, weight) = plt.subplots(2, 1, figsize=(9.0, 4.6), sharex=True, layout="constrained")
    week = extension.series["week"]
    last_dose = nominal_step_doses(STEP_TREATMENT_WEEKS)[-1].day / DAYS_PER_WEEK
    for axis in (pk, weight):
        axis.axvspan(62, last_dose, color=TEAL, alpha=0.08)
        axis.axvspan(last_dose, last_dose + 7, color=CLAY, alpha=0.11)
        axis.axvline(last_dose, color=CLAY, linestyle=":", linewidth=1.25)
        axis.axvline(STEP_TREATMENT_WEEKS, color=INK, linestyle="--", linewidth=1.05)
    pk.plot(week, extension.series["concentration_nmol_per_l"], color=TEAL, linewidth=1.8)
    pk.set(ylabel="C simulata (nmol/L)", xlim=(62, 121))
    pk.text(0.01, 1.055, f"Ultima dose nominale: sett. {last_dose:g}", transform=pk.transAxes, color=CLAY)
    pk.text(0.99, 1.055, "Circa 5–7 settimane di esposizione residua", transform=pk.transAxes, ha="right")
    weight.plot(week, extension.series["weight_change_pct"], color=TEAL, linewidth=1.8)
    rows = [row for row in extension.clinical if int(row["week"]) >= STEP_TREATMENT_WEEKS]
    weight.scatter([int(row["week"]) for row in rows], [float(row["value"]) for row in rows],
                   facecolors="white", edgecolors=TEAL, zorder=3)
    weight.set(xlabel="Settimane dalla randomizzazione STEP 1", ylabel="Peso dal basale (%)")
    weight.text(0.99, 0.06, "Extension: peso e biomarcatori, raccolta EA non sistematica",
                transform=weight.transAxes, ha="right", color=INK, fontsize=10)
    save(fig, destination)


def make_figures(events: dict, destination: Path) -> None:
    """Build all five vector research figures without refitting any parameters."""
    destination.mkdir(parents=True, exist_ok=True)
    cases = {code: simulate(preset("M09", code)) for code in ("S07-A", "S07-B", "S07-C")}
    with plt.rc_context(STYLE):
        calibration_plot(destination / "step1_weight.pdf")
        recovery_plot(cases, destination / "withdrawal_weight.pdf")
        event_plot(events, destination / "adverse_events.pdf")
        resolution_plot(events, destination / "gi_duration.pdf")
        timeline_plot(cases["S07-C"], destination / "withdrawal_timeline.pdf")
