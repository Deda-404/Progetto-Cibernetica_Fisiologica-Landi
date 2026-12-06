"""Render the ten M13 figures from frozen observations and exported model outputs."""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from validation.withdrawal_benchmark import PROCESSED, load_rows

A, B, CONTROL, INK = "#00766d", "#b65124", "#38548a", "#283237"
FDA = "FDA, NDA 215256, Clinical Review, fig. 40, p. 135 · STEP 4, dati osservati in-trial"
STEP = "Rubino et al., JAMA 2021, fig. 2C · DOI 10.1001/jama.2021.3224"
EXT = "Wilding et al., 2022, fig. 1A e tab. S1 · DOI 10.1111/dom.14725"
MODEL = "Simulazione M09 congelata · protocollo nominale STEP 4"


def panel(title: str, ylabel: str, xlabel: str = "Settimana del trial") -> tuple[Figure, Axes]:
    """Start a single labeled panel with space for its source note."""
    fig, ax = plt.subplots(figsize=(8, 4.7))
    ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
    ax.grid(axis="y", alpha=.22)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def save(fig: Figure, directory: Path, name: str, source: str) -> None:
    """Place provenance on the graphic and export deterministic PNG bytes."""
    fig.tight_layout(rect=(0, .055, 1, 1))
    fig.text(.035, .022, source, fontsize=8, color="#47565b")
    fig.savefig(directory / (name + ".png"), dpi=220)
    vector = directory / (name + ".svg")
    with matplotlib.rc_context({"svg.hashsalt": "m13", "svg.fonttype": "none"}):
        fig.savefig(vector, metadata={"Date": None})
    lines = vector.read_text(encoding="utf-8").splitlines()
    vector.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf-8", newline="\n")
    plt.close(fig)


def render(directory: Path) -> None:
    """Regenerate complete trajectories, mechanism, uncertainty and architecture."""
    metrics = json.loads((directory / "metrics.json").read_text(encoding="utf-8"))
    traces = np.genfromtxt(directory / "trajectories.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
    visits = np.genfromtxt(directory / "visits.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
    out = directory / "figures"
    out.mkdir(exist_ok=True)
    styles = [("A", A, "-", "A · washout"), ("B", B, "--", "B · azzeramento PD")]

    def trace(scenario: str, model: str, phase: str = "follow_up") -> np.ndarray:
        return traces[(traces["scenario"] == scenario) & (traces["model"] == model) & (traces["phase"] == phase)]

    def points(scenario: str, model: str = "A") -> np.ndarray:
        return visits[(visits["scenario"] == scenario) & (visits["model"] == model)]

    def pct(series: np.ndarray, baseline: float) -> np.ndarray:
        return 100 * (series["weight_kg"] / baseline - 1)

    pre = trace("withdrawal", "A", "run_in")
    fig, ax = panel("STEP 4 · dal run-in alla fine della fase randomizzata", "Variazione dal peso a settimana 0 (%)")
    w0 = pre["weight_kg"][0]
    ax.plot(pre["week"], pct(pre, w0), color=INK, label="Run-in comune")
    for model, color, ls, label in styles:
        t = trace("withdrawal", model)
        ax.plot(t["week"], pct(t, w0), color=color, ls=ls, label=label + " · sospensione")
    t = trace("continued", "A")
    ax.plot(t["week"], pct(t, w0), color=CONTROL, label="Prosecuzione · A e B")
    obs = load_rows(PROCESSED / "step_4.csv")
    for arm, marker in (("pooled_run_in", "o"), ("switched_to_placebo", "v"), ("continued_semaglutide", "s")):
        rows = [r for r in obs if r["series"] == "observed_in_trial" and r["arm"] == arm]
        ax.scatter([int(r["week"]) for r in rows], [float(r["value"]) for r in rows], s=20,
                   marker=marker, color=INK, label="Visite osservate" if arm == "pooled_run_in" else None)
    ax.axvline(20, color=INK, lw=.8, ls=":")
    ax.legend(fontsize=8, ncol=2)
    save(fig, out, "01_step4", STEP)

    for zoom, name in ((True, "02_finestra"), (False, "03_confronto")):
        fig, ax = panel("STEP 4 · " + ("prime otto settimane dopo la sospensione" if zoom else "passaggio a placebo"),
                        "Variazione dal peso a settimana 20 (%)")
        for model, color, ls, label in styles:
            t = trace("withdrawal", model)
            ax.plot(t["week"], pct(t, t["weight_kg"][0]), color=color, ls=ls, lw=2, label=label)
        p = points("withdrawal")
        ax.errorbar(p["week"][1:], p["observed"][1:], yerr=.25, fmt="o", color=INK, ms=4,
                    capsize=3, label="Osservato · lettura ±0,25 pp")
        ax.scatter([20], [0], color=INK, s=18)
        if zoom:
            ax.set(xlim=(19.7, 28.5), ylim=(-.35, 4.5), xticks=[20, 22, 24, 26, 28])
        ax.legend(fontsize=9)
        save(fig, out, name, FDA)

    for key, name, title, ylabel in (
        ("concentration_nmol_l", "04_pk", "Concentrazione plasmatica dopo l’ultima dose", "Concentrazione (nmol/L)"),
        ("suppression_kcal_day", "05_pd", "Soppressione farmacologica dell’apporto", "Soppressione (kcal/giorno)")):
        fig, ax = panel(title, ylabel, "Settimane dalla prima dose omessa")
        for model, color, ls, label in styles:
            t = trace("withdrawal", model)
            early = (t["week"] <= 30)
            ax.plot(np.r_[pre["week"][-8:] - 20, t["week"][early] - 20],
                    np.r_[pre[key][-8:], t[key][early]], color=color, ls=ls, label=label)
        ax.axvline(0, color=INK, ls=":", lw=1)
        ax.legend()
        save(fig, out, name, MODEL + " · ultima dose nominale a −1 settimana")

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4), sharey=True)
    for ax, scenario, title in zip(axes, ("withdrawal", "continued"), ("Sospensione", "Prosecuzione"), strict=True):
        for model, color, ls, label in styles:
            p = points(scenario, model)[1:]
            ax.plot(p["week"], p["residual_pp"], marker=".", color=color, ls=ls, label=label)
        ax.set(title=title, xlabel="Settimana del trial")
        ax.axhline(0, color=INK, lw=.8)
        ax.grid(alpha=.2)
    axes[0].set_ylabel("Simulato − osservato (pp)")
    axes[0].legend(fontsize=8)
    fig.suptitle("STEP 4 · residui alle sette visite randomizzate")
    save(fig, out, "06_residui", FDA)

    fig, axes = plt.subplots(1, 2, figsize=(9, 4.3), sharey=True)
    for ax, window, title in zip(axes, ("early", "all"), ("Settimane 24 e 28", "Tutte le sette visite"), strict=True):
        for i, (model, color, _, label) in enumerate(styles):
            m = metrics["metrics"]["withdrawal"][model][window]
            ax.bar(np.arange(3) + (i - .5) * .34, [m[k] for k in ("rmse_pp", "mae_pp", "bias_pp")],
                   width=.34, color=color, label=label)
        ax.set(xticks=range(3), xticklabels=["RMSE", "MAE", "Bias"], title=title)
        ax.grid(axis="y", alpha=.2)
    axes[0].set_ylabel("Punti percentuali")
    axes[0].legend(fontsize=8)
    fig.suptitle("STEP 4 · errori dopo il passaggio a placebo")
    save(fig, out, "07_metriche", FDA)

    fig, ax = plt.subplots(figsize=(8.5, 5))
    labels = {"absorption_per_day":"Assorbimento", "apparent_clearance_l_per_day":"Clearance",
              "apparent_volume_l":"Volume", "ec50":"EC50", "suppression":"Soppressione",
              "baseline_weight":"Peso basale", "solver":"Tolleranze"}
    for i, (key, label) in enumerate(labels.items()):
        selected = [s for s in metrics["sensitivity"] if s["coordinate"] == key]
        for j, row in enumerate(selected):
            ax.scatter(row["gain_pp"], i, color=(A, B)[j], marker=("o", "D")[j], zorder=3,
                       label=("Parametro ridotto / solver meno stretto", "Parametro aumentato / solver più stretto")[j]
                       if i == 0 else None)
    lower = metrics["primary"]["uncertainty"]["reading_plus_2se"]
    ax.axvspan(lower["lower_pp"], lower["upper_pp"], alpha=.10, color=CONTROL, label="Lettura e 2 SE · inviluppo")
    ax.axvline(.5, color=INK, ls=":", label="Soglia prespecificata")
    ax.axvline(metrics["primary"]["gain_pp"], color=A, lw=1, ls="--", label="Nominale")
    ax.set(yticks=range(len(labels)), yticklabels=list(labels.values()), xlabel="RMSE(B) − RMSE(A) (pp)",
           title="Sensibilità del confronto alle settimane 24 e 28", xlim=(.35, 1.65))
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.14), ncol=2, fontsize=8)
    ax.grid(axis="x", alpha=.2)
    save(fig, out, "08_sensibilita", FDA + " · scenari a un fattore per volta")

    fig, ax = panel("STEP 1 Extension · recupero dopo lo stop a farmaco e counseling",
                    "Recupero (pp del peso a settimana 0)")
    for model, color, ls, label in styles:
        t = trace("extension", model)
        initial = trace("extension", model, "run_in")["weight_kg"][0]
        ax.plot(t["week"], 100 * (t["weight_kg"] - t["weight_kg"][0]) / initial, color=color, ls=ls, label=label)
    p = points("extension")
    ax.scatter(p["week"], p["observed"], s=25, color=INK, label="Media osservata, ancorata a 68")
    ax.legend(fontsize=9)
    save(fig, out, "09_extension", EXT)

    fig, ax = plt.subplots(figsize=(10.5, 4.3))
    ax.set(xlim=(0, 10.5), ylim=(0, 4), title="Architettura del modello a stati di M09 e confronto M13")
    ax.axis("off")

    def box(x: float, y: float, label: str) -> None:
        """Draw one dynamical subsystem in data coordinates."""
        ax.text(x, y, label, ha="center", va="center", fontsize=9, color=INK, bbox=dict(
            boxstyle="round,pad=.55", fc="#edf4f2", ec=A, lw=1.2))

    def arrow(x0: float, y0: float, x1: float, y1: float) -> None:
        """Connect adjacent subsystems along the signal direction."""
        ax.annotate("", (x1,y1), (x0,y0), arrowprops=dict(arrowstyle="->", color=INK))

    box(.85,2.1,"Dose SC\nimpulsi (mg)")
    box(3.0,2.1,"PK · deposito e centrale\nC (nmol/L)")
    box(5.3,2.1,"PD · soppressione\nA: P(C)   B: 0 allo stop")
    box(7.6,2.1,"Apporto energetico\n(kcal/giorno)")
    box(9.7,2.1,"Metabolismo Hall\npeso W (kg)")
    ax.text(9.5, 3.5, "F, ΔL, G (kg)\nΔECF (L), AT (kcal/giorno)",
            ha="center", va="center", fontsize=8)
    ax.text(3, 1.52, "Quantità apparenti (mg)", ha="center", fontsize=8)
    for lo, hi in ((1.45,1.96),(4.03,4.23),(6.37,6.70),(8.44,8.85)):
        arrow(lo,2.1,hi,2.1)
    box(7.6,3.35,"Deficit da stile di vita")
    arrow(7.6,3.00,7.6,2.49)
    ax.plot([9.7,9.7,7.6],[1.76,.70,.70], color=INK, lw=1)
    arrow(7.6,.70,7.6,1.73)
    ax.text(8.65,.43,"Feedback dell’appetito  −k₀ (W − W₀)", ha="center", fontsize=9)
    save(fig, out, "10_architettura", "Hall 2011 · DOI 10.1016/S0140-6736(11)60812-X   |   Hall 2024 · DOI 10.1002/oby.24027   |   Accoppiamento PK/PD del progetto")
