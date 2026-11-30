"""Prepare presentation figures from the versioned model and its archived evidence."""

from __future__ import annotations

import csv
import json
import re
import subprocess
from collections.abc import Iterable
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from PIL import Image, ImageChops

from analysis.references import load_references
from delivery.simulator import preset, simulate

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / "presentation/final_canva/assets"
WORK = ROOT / "build/final-canva"
PROCESSED = ROOT / "data/processed"
RESULTS = ROOT / "results"
BLUE = "#2674C7"
NAVY = "#123B70"
GRAY = "#536273"
PALE = "#69A9E8"
RUST = "#964C2D"
INK = "#151A21"


def rows(path: Path) -> list[dict[str, str]]:
    """Read a versioned CSV without filling missing fields."""
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def trim(image: Image.Image, padding: int = 8) -> Image.Image:
    """Trim exterior whitespace while retaining a small margin."""
    rgb = image.convert("RGB")
    mask = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white")).convert("L")
    box = mask.point(lambda level: 255 if level > 12 else 0).getbbox()
    if box is None:
        raise ValueError("Empty graphic")
    x0, y0, x1, y1 = box
    return rgb.crop((max(0, x0-padding), max(0, y0-padding), min(rgb.width, x1+padding), min(rgb.height, y1+padding)))


def archive_png(name: str, source: str, crop: tuple[float, float, float, float] | None = None) -> None:
    """Reuse a chart or a complete identified panel from the archived PNG."""
    with Image.open(RESULTS / "figures" / f"{source}.png") as image:
        if crop:
            x0, y0, x1, y1 = crop
            image = image.crop((int(x0*image.width), int(y0*image.height), int(x1*image.width), int(y1*image.height)))
        trim(image).save(DEST / f"{name}.png", optimize=True)


def archive_pdf(name: str) -> None:
    """Render an archived vector PDF at projection-ready resolution."""
    base = WORK / f"pdf-{name}"
    subprocess.run(["pdftoppm", "-r", "270", "-png", "-singlefile",
                    str(RESULTS / f"m12/figures/{name}.pdf"), str(base)], check=True)
    with Image.open(base.with_suffix(".png")) as image:
        trim(image).save(DEST / f"{name}.png", optimize=True)


def save(figure: Figure, stem: str, *, transparent: bool = False) -> None:
    """Export the slide image and vector source at fixed settings."""
    figure.savefig(DEST / f"{stem}.png", dpi=260, transparent=transparent, bbox_inches="tight", pad_inches=0.09)
    vector = DEST / f"{stem}.svg"
    figure.savefig(vector, transparent=transparent, bbox_inches="tight", pad_inches=0.09, metadata={"Date": None})
    vector.write_bytes(re.sub(rb"[ \t]+(?=\r?$)", b"", vector.read_bytes(), flags=re.MULTILINE))
    plt.close(figure)


def plot_weight(stem: str, cases: Iterable[tuple[str, str, str]]) -> None:
    """Plot archived M09 scenarios and only the available clinical visits."""
    fig, ax = plt.subplots(figsize=(8.0, 4.45), layout="constrained")
    clinical_seen: set[tuple[int, float]] = set()
    for code, label, color in cases:
        result = simulate(preset("M09", code))
        ax.plot(result.series["week"], result.series["weight_change_pct"], color=color, label=label)
        clinical = [(int(row["week"]), float(row["value"])) for row in result.clinical]
        unique = [mark for mark in clinical if mark not in clinical_seen]
        clinical_seen.update(unique)
        ax.scatter(*zip(*unique), facecolors="white", edgecolors=color, s=34, zorder=4)
    first_omission = 20 if stem == "step4_weight" else 68
    ax.axvline(first_omission-1, color=GRAY, linestyle=":", linewidth=1.5)
    ax.axvline(first_omission, color=NAVY, linestyle="--", linewidth=1.3)
    ax.plot([], [], color=INK, marker="o", markerfacecolor="white", linestyle="none", label="Visite osservate digitalizzate")
    ax.set(xlabel="Settimane dall’inizio del protocollo", ylabel="Variazione di peso dal basale (%)")
    ax.legend(frameon=False, loc="best", fontsize=10)
    save(fig, stem)


def plot_residuals() -> None:
    """Plot only archived residuals, preserving phase anchor and sign."""
    points = rows(RESULTS / "metrics/clinical_validation_residuals.csv")
    key = json.loads((RESULTS/"metrics/clinical_validation.json").read_text(encoding="utf-8"))["selected_key"]
    fig, ax = plt.subplots(figsize=(7.4, 4.2), layout="constrained")
    cases = [("S07-A", "STEP 4 · prosecuzione", GRAY), ("S07-B", "STEP 4 · sospensione", BLUE), ("S07-C", "Extension", RUST)]
    for scenario, label, color in cases:
        data = [p for p in points if p["setting"] == key and p["scenario"] == scenario]
        if not data:
            raise ValueError(f"No residuals for {key} / {scenario}")
        ax.plot([int(p["weeks_since_anchor"]) for p in data],
                [float(p["anchored_residual_pp"]) for p in data], "o-", color=color, label=label)
    ax.axhline(0, color=INK, linewidth=0.9)
    ax.set(xlabel="Settimane dal cambio di fase", ylabel="Residuo M09 ancorato (pp)")
    ax.legend(frameon=False, loc="best")
    save(fig, "withdrawal_residuals")


def plot_events(study: str, stem: str) -> None:
    """Show the percentage of participants with an event in each arm."""
    data = {r["event"]: r for r in rows(PROCESSED/"m12_adverse_events.csv") if r["study"] == study}
    categories = {"all_gi":"Qualsiasi GI", "nausea":"Nausea", "diarrhea":"Diarrea",
                  "vomiting":"Vomito", "constipation":"Stipsi", "serious_ae":"Eventi seri"}
    y = np.arange(len(categories))
    fig, ax = plt.subplots(figsize=(7.5, 4.1), layout="constrained")
    labels = ("Semaglutide", "Placebo") if study == "STEP 1" else ("Prosecuzione", "Passaggio a placebo")
    for arm, offset, color, label in zip(("active", "control"), (-0.17, 0.17), (BLUE, GRAY), labels, strict=True):
        vals = [100 * int(data[category][f"{arm}_n"]) / int(data[category][f"{arm}_total"]) for category in categories]
        ax.barh(y + offset, vals, height=0.30, color=color, label=label)
    ax.set(yticks=y, yticklabels=list(categories.values()), xlabel="Persone con almeno un evento (%)",
           xlim=(0, 82 if study == "STEP 1" else 54))
    ax.grid(axis="y", visible=False)
    ax.invert_yaxis()
    ax.legend(frameon=False, loc="lower right")
    save(fig, stem)


def plot_pd() -> None:
    """Render the implemented law at the archived M09 parameters, without refitting."""
    base = preset("M09", "S07-A")
    result = simulate(base)
    pd = load_references()["M09"].pd
    c_ref = pd.reference_concentration_nmol_per_l
    c = np.linspace(0, float(np.max(result.series["concentration_nmol_per_l"])), 201)
    fig, ax = plt.subplots(figsize=(6.8, 4.05), layout="constrained")
    ax.plot(c, pd.response(c)[1], color=BLUE, linewidth=2.6,
            label="PD0/Emax · M09")
    ax.scatter([c_ref], [pd.suppression_at_reference_kcal_per_day], color=NAVY, s=42, zorder=4,
               label="Riferimento derivato dalla PK")
    ax.set(xlabel="Concentrazione C (nmol/L)", ylabel="Soppressione P(C) (kcal/giorno)", xlim=(0, None), ylim=(0, None))
    ax.legend(frameon=False, loc="lower right")
    save(fig, "pd_effect")


def plot_candidates() -> None:
    """Compare archived figure-of-merit values for both Forbes partitions."""
    fit = json.loads((RESULTS/"metrics/calibration.json").read_text(encoding="utf-8"))
    names = [("original", "PD0_Emax", "PD0/Emax · orig."), ("original", "PD1_Emax", "PD1/Emax · orig."),
             ("modified", "PD0_Emax", "PD0/Emax · mod."), ("modified", "PD1_Emax", "PD1/Emax · mod."),
             ("modified", "PD1_Hill", "PD1/Hill · mod.")]
    vals = [fit["candidates"][partition][candidate]["metrics"]["rmse_pp"] for partition,candidate,_ in names]
    fig, ax = plt.subplots(figsize=(7.1,4.1),layout="constrained")
    bars = ax.barh([label for _,_,label in names],vals,color=[BLUE,GRAY,GRAY,GRAY,GRAY],height=0.57)
    ax.bar_label(bars, labels=[f"{value:.3f}".replace(".",",") for value in vals], padding=6)
    ax.set(xlabel="RMSE congiunto STEP 1 (pp)", xlim=(0,0.69))
    ax.grid(axis="y",visible=False)
    ax.invert_yaxis()
    save(fig,"model_candidates")


def plot_system_diagnostics() -> None:
    """Display readable panels using the archived M10 diagnostics without recomputation."""
    system = json.loads((RESULTS/"metrics/system_analysis.json").read_text(encoding="utf-8"))
    palette = (BLUE, RUST, GRAY)
    local = system["local"]["M09"]["Extension"]
    fig, ax = plt.subplots(figsize=(5.15,3.5),layout="constrained")
    for (coordinate, label), color in zip(
        (("suppression","Soppressione"), ("deficit","Deficit efficace"), ("baseline_gain","Guadagno basale")),
        palette, strict=True,
    ):
        ax.plot(np.asarray(local["days"])/7,local["coordinates"][coordinate]["fine_weekly"]["regain_kg"],
                label=label,color=color)
    ax.axhline(0,color=GRAY,linewidth=0.75)
    ax.set(xlabel="Settimane dalla sospensione",ylabel="Derivata del recupero\n(kg per unità di scala)")
    ax.set_ylim(top=19)
    ax.legend(frameon=False,fontsize=9,loc="upper left")
    save(fig,"sensitivity_detail")

    extended = system["identifiability"]["extended_directions"]
    fig, ax = plt.subplots(figsize=(5.15,3.5),layout="constrained")
    for partition, label, color in (("original","Originale",BLUE),("modified","Modificata",RUST)):
        values = extended[partition]["singular_values"]
        ax.semilogy(range(1,len(values)+1),values,"o-",label=label,color=color)
    ax.set(xlabel="Indice del valore singolare",ylabel="Sensibilità scalata (pp)",xticks=range(1,6))
    ax.legend(frameon=False,fontsize=9)
    save(fig,"identifiability_detail")

    fig, ax = plt.subplots(figsize=(5.15,3.5),layout="constrained")
    extension = system["uncertainty"]["M09"]["protocols"]["Extension"]
    weeks = np.asarray(extension["days"])/7
    envelope = extension["envelopes"]["regain_kg"]
    ax.fill_between(weeks,envelope["q05"],envelope["q95"],color=PALE,alpha=.30,label="Quantili 5–95")
    ax.plot(weeks,envelope["median"],color=BLUE,label="Mediana M09")
    clinical = json.loads((RESULTS/"metrics/clinical_validation.json").read_text(encoding="utf-8"))
    comparison = clinical["benchmark"][clinical["selected_key"]]["S07-C"]["comparison"]
    endpoint = next(row for row in comparison["published_endpoints"] if row["series"]=="observed_phase_change" and row["unit"]=="kg")
    ax.scatter([endpoint["week"]-endpoint["reference_week"]],[endpoint["observed"]],
               marker="D",color=RUST,zorder=4,label="Osservato appaiato")
    ax.set(xlabel="Settimane dalla sospensione",ylabel="Recupero di peso (kg)")
    ax.legend(frameon=False,fontsize=9,loc="lower right")
    save(fig,"uncertainty_detail")


def plot_equations() -> None:
    """Typeset the vetted equations as vector and transparent raster resources."""
    equations = json.loads((WORK/"equations.json").read_text(encoding="utf-8"))
    for name, formula in equations.items():
        figure = plt.figure(figsize=(1, 0.8))
        figure.text(0, 0.24, f"${formula}$", fontsize=32, color=NAVY)
        save(figure, name, transparent=True)


def main() -> None:
    """Produce every final image and the derived marker table."""
    WORK.mkdir(exist_ok=True, parents=True)
    DEST.mkdir(exist_ok=True, parents=True)
    plt.rcParams.update({"font.size": 12, "figure.facecolor": "white", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.grid": True, "axes.axisbelow": True,
                         "grid.color": "#D9E1EA", "axes.labelcolor": INK, "text.color": INK,
                         "svg.hashsalt": "cibernetica-final"})
    for name in ("hall_lancet", "hall_figure_1gh", "hall_linear", "semaglutide_pk"):
        archive_png(name, name)
    panels = {
        "integrated_detail": ("integrated_pkpd", (0, 0.497, 1, 1)),
        "periodic_stability": ("periodic_stability", (0, 0, 1, 0.51)),
    }
    for target, (source, crop) in panels.items():
        archive_png(target, source, crop)
    for name in ("step1_weight", "gi_duration", "withdrawal_timeline"):
        archive_pdf(name)
    plot_weight("step4_weight", [("S07-A", "Prosecuzione simulata", GRAY), ("S07-B", "Sospensione simulata", BLUE)])
    plot_weight("extension_weight", [("S07-C", "Ex semaglutide · M09", BLUE)])
    plot_residuals()
    plot_events("STEP 1", "step1_events")
    plot_events("STEP 4", "step4_events")
    plot_pd()
    plot_candidates()
    plot_system_diagnostics()
    plot_equations()
    markers = rows(PROCESSED/"m12_extension_markers.csv")
    names = {"systolic_bp":"Sistolica [mmHg]", "hba1c":"HbA1c [%]", "triglycerides":"Trigliceridi [mg/dL]"}
    values = [[label, *(r["mean"].replace(".", ",") for r in markers
                if r["marker"] == marker and r["arm"] == "former_semaglutide")] for marker, label in names.items()]
    (WORK/"markers.json").write_text(json.dumps(values, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
