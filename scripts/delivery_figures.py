"""Render projection-sized excerpts of archived observations and predictions."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt

STYLE = {
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.alpha": 0.27,
    "pdf.fonttype": 42,
}
TEAL = "#11756e"
CLAY = "#9a4834"
INK = "#19334a"


def make_figures(metrics: Path, output: Path) -> None:
    """Plot archived values in their original units without resimulation."""
    with (metrics / "clinical_validation_residuals.csv").open(encoding="utf-8", newline="") as handle:
        clinical = list(csv.DictReader(handle))
    fits = json.loads((metrics / "calibration.json").read_text(encoding="utf-8"))["candidates"]["original"]
    system = json.loads((metrics / "system_analysis.json").read_text(encoding="utf-8"))
    with plt.rc_context(STYLE):
        fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.1), sharey=True, layout="constrained")
        for ax, (code, label) in zip(axes, (("S07-B", "STEP 4"), ("S07-C", "STEP 1 Extension")), strict=True):
            for model, color, display in (("M07", CLAY, "M07"), ("original/PD0_Emax", TEAL, "M09")):
                rows = [row for row in clinical if row["scenario"] == code and row["setting"] == model]
                weeks = [int(row["weeks_since_anchor"]) for row in rows]
                predictions = [float(row["predicted_change_since_anchor_pp_of_baseline"]) for row in rows]
                ax.plot(weeks, predictions, color=color, linewidth=2, label=display)
            observed = [float(row["observed_change_since_anchor_pp_of_baseline"]) for row in rows]
            ax.plot(weeks, observed, "o:", color=INK, linewidth=1.7, markersize=4, label="Visite osservate")
            ax.set(title=label, xlabel="Settimane dalla sospensione", xlim=(-1, 53))
        axes[0].set_ylabel("Variazione dal cambio (pp di $W_0$)")
        axes[1].legend(loc="lower right", frameon=False, fontsize=10)
        save(fig, output / "slide_clinical.pdf")

        fig, ax = plt.subplots(figsize=(5.2, 3.0), layout="constrained")
        for arm, color, display in (("semaglutide", TEAL, "Semaglutide"), ("placebo", CLAY, "Placebo")):
            visits = fits["PD0_Emax"]["arms"][arm]["visits"]
            weeks = [visit["week"] for visit in visits]
            ax.plot([0, *weeks], [0, *(visit["predicted_pct"] for visit in visits)],
                    color=color, linewidth=2, label=display)
            ax.plot(weeks, [visit["observed_pct"] for visit in visits], "o", color=color, markersize=4,
                    markerfacecolor="white", markeredgewidth=1.2)
        ax.set(xlabel="Settimana STEP 1", ylabel="Variazione dal basale (%)")
        ax.legend(frameon=False)
        save(fig, output / "slide_calibration.pdf")

        fig, ax = plt.subplots(figsize=(5.2, 3.0), layout="constrained")
        lifestyle = system["lifestyle_and_bmi"]
        weeks = [day / 7 for day in lifestyle["days"]]
        for key, color, label in (
            ("interruption", CLAY, "Interrotto"), ("half", INK, "Metà"), ("maintain", TEAL, "Mantenuto")
        ):
            weight = lifestyle["profiles"][key]["weight_kg"]
            ax.plot(weeks, [value - weight[0] for value in weight], color=color, linewidth=2, label=label)
        ax.set(xlabel="Settimane dalla sospensione", ylabel="Recupero simulato (kg)")
        ax.legend(title="Deficit efficace", frameon=False)
        save(fig, output / "slide_lifestyle.pdf")

        fig, ax = plt.subplots(figsize=(5.2, 3.0), layout="constrained")
        pk = system["dynamics"]["M09"]["withdrawal"]["STEP4"]["weekly"]
        ax.semilogy([day / 7 for day in pk["days"]], pk["concentration_nmol_per_l"],
                    color=TEAL, linewidth=1.9, marker="o", markersize=3)
        ax.set(xlim=(-0.2, 11.2), ylim=(0.015, 100),
               xlabel="Settimane dalla prima dose omessa", ylabel="Concentrazione (nmol/L)")
        save(fig, output / "slide_pk.pdf")


def save(figure: plt.Figure, path: Path) -> None:
    """Save a vector PDF with stable metadata and close the figure."""
    figure.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    plt.close(figure)
