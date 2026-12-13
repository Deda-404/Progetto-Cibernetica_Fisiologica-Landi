"""Render the M14 checkpoint using archived observations and computed diagnostics."""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from analysis.m14 import OUT, ROOT, load_rows

NAVY, TEAL, RUST = "#163351", "#007971", "#ae431f"
LABELS = ["D", "P", "EC50", "Forbes", "ka", "CL", "V", "k", "attività"]


def page(title: str, note: str) -> tuple[Figure, np.ndarray]:
    """Create three panels with a common source note."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6))
    fig.subplots_adjust(left=.06, right=.98, top=.79, bottom=.22, wspace=.38)
    fig.text(.035, .91, title, fontsize=18, weight="bold", color=NAVY)
    fig.text(.035, .045, note, fontsize=9, color=NAVY)
    return fig, axes


def save(fig: Figure, path: Path) -> None:
    """Write a high-resolution raster."""
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def render(out: Path) -> None:
    """Draw residuals, local diagnostics, structural hypotheses and data roles."""
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "axes.titlecolor": NAVY, "axes.titlepad": 12})
    d = json.loads((out / "diagnostics.json").read_text(encoding="utf-8"))
    visits = load_rows(ROOT / "results/m13/visits.csv")
    scenarios = load_rows(out / "scenarios.csv")[:64]
    fig, axes = page("01    Recupero dopo la sospensione   /   Scarti e robustezza",
                     "M13 • FDA fig. 40 e Wilding fig. 1A. Extension in pp del peso iniziale, con sottrazione a 68. Fascia chiara fino alla seconda visita.   |   M14 • 64 scenari Sobol.")
    for ax, key, title in zip(axes[:2], ["withdrawal", "extension"], ["STEP 4", "STEP 1 Extension"]):
        for model, color in [("B", RUST), ("A", TEAL)]:
            rows = [r for r in visits if r["scenario"] == key and r["model"] == model]
            x = [int(r["week"]) - int(r["anchor_week"]) for r in rows]
            ax.plot(x, [float(r["residual_pp"]) for r in rows], "o-", color=color, label=model)
        ax.axvspan(0, x[2], color=NAVY, alpha=.06)
        ax.set(title=title, xlabel="Settimane dalla prima omissione", ylabel="Simulato − osservato (pp)", ylim=(-.2, 5.6))
        ax.legend(frameon=False, ncol=2, loc="upper left")
    ax = axes[2]
    ax.scatter([float(r["gain_pp"]) for r in scenarios], [float(r["Extension_kg"]) for r in scenarios],
               color=TEAL, alpha=.76, s=23)
    ax.axhline(12, color=RUST, linestyle="--", label="Media appaiata, Tab. S1")
    ax.set(title="Perturbazioni simultanee", xlabel="RMSE(B) − RMSE(A) precoce (pp)",
           ylabel="Recupero A, Extension (kg)", ylim=(11.5, 19))
    ax.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, .08))
    save(fig, out / "01_residuals.png")

    fig, axes = page("02    Quali parametri distingue il peso?",
                     "M10–M14 • Derivate rispetto a variazioni relative, a peso iniziale fissato. SVD congiunta. Il valore singolare minimo riflette anche l’errore di differenziazione.")
    for ax, mat, labels, title, limit in [
        (axes[0], np.array(d["matrix_pp"]), ["S4 · " + str(i) for i in (24,28,36,44,52,60,68)] +
         ["Ext · " + str(i) for i in (75,80,104,120)], "Sensibilità (pp)", None),
        (axes[2], np.array(d["svd"]["joint"]["cosine"]), LABELS, "Coseno tra colonne", 1)]:
        vmax = limit or abs(mat).max()
        im = ax.imshow(mat, aspect="auto", cmap="RdBu_r", vmin=-vmax, vmax=vmax)
        ax.set_xticks(range(9), LABELS, rotation=52, ha="right")
        ax.set_yticks(range(len(labels)), labels)
        ax.set_title(title)
        fig.colorbar(im, ax=ax, fraction=.05, pad=.04)
    ax = axes[1]
    ax.semilogy(range(1, 10), d["svd"]["joint"]["singular"], "o-", color=TEAL)
    ax.set(title="SVD  ·  κ numerico ≈ %.2e" % d["svd"]["joint"]["condition"],
           xlabel="Indice del valore singolare", ylabel="Valore singolare (pp)")
    ax.grid(axis="y", alpha=.25)
    save(fig, out / "02_identifiability.png")

    fig, axes = page("03    Ipotesi, impiego dei dati e confronto proposto",
                     "Schema concettuale M14 • H0 resta il riferimento. L’ingresso alternativo è una proposta. Nessuna nuova calibrazione o selezione sull’Extension.")
    for ax, title, lines in zip(axes, ["Ipotesi e decisioni", "Ruolo dei dati", "H1  ·  ingresso alternativo"], [
        ["H0   M09 congelato  ·  riferimento", "H1   Supporto residuo  ·  ingresso",
         "H2   Fame ritardata  ·  rinvio", "H3   Termogenesi  ·  già presente",
         "H4   Selezione  ·  verifica coorti", "H5   PD ritardata  ·  rinvio"],
        ["STEP 1   →   stima M09", "STEP 4   →   confronto M13",
         "Extension   →   origine delle ipotesi", "STEP 5   →   in trattamento",
         "STEP 10   →   trasporto esplorativo", "Nuova coorte   →   verifica futura"],
        ["Dosi   →   PK   →   P(C)", "D(t) esterno + P(C) + k ΔW", "Apporto EI₀ − D(t) − P(C) − k ΔW",
         "Bilancio di Hall con AT", "Peso W(t)   →   feedback k ΔW"]]):
        ax.axis("off")
        ax.set_title(title)
        for i, y in enumerate(np.linspace(.93, .07, len(lines))):
            ax.add_patch(plt.Rectangle((.01, y-.061), .98, .122, color="#e4f4ef" if i == 1 else "#edf2f7"))
            ax.text(.5, y, lines[i], ha="center", va="center", fontsize=10, color=NAVY)
            if ax is axes[2] and i:
                ax.annotate("", (.5, y+.062), (.5, y+.152), arrowprops={"arrowstyle": "->", "color": TEAL})
    save(fig, out / "03_hypotheses.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUT)
    render(parser.parse_args().output)
