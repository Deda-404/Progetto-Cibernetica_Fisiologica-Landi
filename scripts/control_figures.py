"""Rebuild M15 and M16 scientific plates from archived tables."""

import argparse
import json
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

GROUPS = ("STEP4", "Extension")
MAIN = ("Stop", "R12", "P", "OL-0.5", "NMPC-0.5")
COLORS = ("#253757", "#ba5609", "#088371", "#8056ad", "#c52856")
INK = COLORS[0]


def save(fig: plt.Figure, out: Path, name: str, caption: str) -> None:
    """Keep vector and raster exports on the same layout."""
    fig.text(.05, .025, caption, color=INK, fontsize=9)
    for ext in ("svg", "png"):
        path = out / f"{name}.{ext}"
        fig.savefig(path, dpi=240, bbox_inches="tight", metadata={"Date": None} if ext == "svg" else {})
        if ext == "svg":
            normalize_svg(path)
    plt.close(fig)


def normalize_svg(path: Path) -> None:
    """Keep vector paths portable and free from end-of-line whitespace."""
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf-8", newline="\n")


def architecture(out: Path) -> None:
    """Show external sampling and internal physiology on distinct paths."""
    fig, ax = plt.subplots(figsize=(12, 4.7))
    ax.set(xlim=(0, 12), ylim=(0, 5))
    ax.axis("off")

    def box(x: float, y: float, content: str, shade: str = "#e7f2ef") -> None:
        ax.text(x, y, content, ha="center", va="center", color=INK, fontsize=11,
                bbox=dict(boxstyle="round,pad=.55", fc=shade, ec="none"))

    def arrow(points: list, color: str = INK) -> None:
        p = np.array(points)
        ax.plot(*p[:-1].T, color=color, lw=1.5)
        ax.annotate("", points[-1], points[-2], arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))

    box(1.35, 3.95, "Aperto\nStop · rampe · OL", "#fcecd9")
    box(1.35, 1.65, "Chiuso · riferimento Wₛ\nP (W) o NMPC (x)", "#e9e9fa")
    box(4.35, 2.8, "Salto al deposito\nPK → C (nmol/L)")
    box(7.25, 2.8, "PD e appetito\nEI (kcal/giorno)")
    box(10.4, 2.8, "Hall\nW (kg)")
    for y in (3.95, 1.65):
        arrow([(2.56, y), (2.92, y), (2.92, 2.8), (3.27, 2.8)])
    ax.text(3.1, 3.5, "u [0, 1]", fontsize=10)
    arrow([(5.48, 2.8), (6.2, 2.8)])
    arrow([(8.3, 2.8), (9.74, 2.8)])
    arrow([(10.4, 3.25), (10.4, 4.1), (7.25, 4.1), (7.25, 3.29)], COLORS[2])
    ax.text(8.82, 4.33, "Feedback interno  −k(W − W₀)", ha="center", color=COLORS[2])
    arrow([(7.25, 1.65), (7.25, 2.32)])
    ax.text(7.25, 1.39, "Deficit (kcal/giorno)", ha="center")
    arrow([(10.4, 2.35), (10.4, .45), (1.35, .45), (1.35, 1.16)], COLORS[3])
    ax.text(5.85, .62, "Misura pre-evento W o stato ideale x del sistema completo", ha="center", color=COLORS[3])
    save(fig, out, "architecture", "M15 · Schema funzionale M09. Una sola politica attiva. Eventi ogni 7 giorni, aggiornamento NMPC ogni 4 eventi.")


def stability(out: Path) -> None:
    """Compare frozen spectra and finite observation singular values."""
    results = json.loads((out / "local.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    for group, style in zip(GROUPS, ("-", "--"), strict=True):
        data = results[group + "_P"]
        for key, name, color in zip(("radius", "radius_P"), ("saturato", "lineare"), COLORS[:2], strict=True):
            axes[0].plot([h[key] for h in data["history"]], style, color=color, label=f"{group} · {name}")
        for key, name, color in zip(("weight", "both"), ("W", "W e C"), COLORS[2:4], strict=True):
            axes[1].semilogy(range(1, 7), data[key]["singular"], style, marker="o",
                             color=color, label=f"{group} · {name}")
    axes[0].set(xlabel="Settimana dal cambio", ylabel="Raggio spettrale locale")
    axes[1].set(xlabel="Indice singolare", ylabel="Valore singolare scalato")
    axes[0].legend(fontsize=8, loc="upper center", bbox_to_anchor=(.5, .90), ncol=2)
    axes[1].legend(fontsize=8, loc="lower left")
    fig.subplots_adjust(bottom=.22, wspace=.28)
    save(fig, out, "local", "M15 · local.json · Traiettoria P nominale, 12 campioni. Rami della linearizzazione congelata e osservazione lungo il moto.")


def profiles(data: pd.DataFrame, out: Path) -> None:
    """Show weight, input, concentration and deviation on common weekly axes."""
    for group in GROUPS:
        fig, grid = plt.subplots(2, 2, figsize=(11, 7), sharex=True)
        for ax, field, title in zip(grid.flat, ("weight_kg", "u", "c_nmol_l", "error_kg"),
                                    ("Peso (kg)", "Ingresso normalizzato", "C pre-evento (nmol/L)", "W − Wₛ (kg)"),
                                    strict=True):
            ax.axvspan(12, 48, color="#f0f3f6")
            for i, policy in enumerate(MAIN):
                curve = data[(data.protocol == group) & (data.policy == policy)]
                ax.plot(curve.week, curve[field], label=policy, color=COLORS[i], lw=2,
                        ls=("-", "-", "--", "-.", ":")[i], drawstyle="steps-post" if field == "u" else "default")
            ax.set(ylabel=title, xlim=(0, 48), xticks=np.arange(0, 49, 6))
        for ax in grid[1]:
            ax.set_xlabel("Settimane dal cambio")
        fig.legend(*grid[0, 0].get_legend_handles_labels(), loc="upper center", ncol=5, frameon=False)
        fig.subplots_adjust(bottom=.15, wspace=.24, hspace=.16)
        save(fig, out, group, f"M16 · {group} nominale · Simulazioni da traces.csv. Area grigia con ingresso nullo comune. Possibili curve coincidenti.")


def comparisons(data: pd.DataFrame, out: Path) -> None:
    """Display discrete dominance, exposure tradeoff and paired perturbations."""
    fig, grid = plt.subplots(2, 2, figsize=(12, 8))
    for j, group in enumerate(GROUPS):
        frame = data[data.protocol == group]
        nominal = frame[frame.case == "nominal"].set_index("policy")
        ax = grid[0, j]
        front = nominal[nominal.pareto2 == 1].sort_values("auc")
        ax.plot(front.auc, front.final_kg, ":", color=INK, lw=1)
        for flag, name, marker, color in [(0, "Dominata", "x", COLORS[4]), (1, "Frontiera", "o", COLORS[2])]:
            sub = nominal[nominal.pareto2 == flag]
            ax.scatter(sub.auc, sub.final_kg, color=color, marker=marker, label=name, s=48)
        ax.set(title=group, xlabel="AUC 0–48 (nmol·giorno/L)", ylabel="Recupero finale (kg)")
        ax.legend(fontsize=8)
        ax = grid[1, j]
        stress = frame[frame.case.str.startswith("S")].pivot(index="case", columns="policy", values="final_kg")
        for i, policy in enumerate(MAIN):
            values = stress[policy] - stress.Stop
            ax.plot([values.min(), values.max()], [i, i], lw=2, color=COLORS[i])
            ax.scatter(values.median(), i, color=COLORS[i], s=40)
            ax.scatter(nominal.loc[policy, "final_kg"]-nominal.loc["Stop", "final_kg"], i,
                       marker="|", color=INK, s=180)
        ax.set(yticks=range(5), yticklabels=MAIN, xlabel="Recupero finale meno Stop (kg)", ylim=(4.5, -.5))
    fig.subplots_adjust(bottom=.14, wspace=.27, hspace=.36)
    save(fig, out, "tradeoff", "M16 · metrics.csv · Sopra, simulazioni nominali a 48 settimane (coincidenze possibili). Sotto, 8 Sobol appaiati, min–mediana–max e tacca nominale.")


def counterexamples(data: pd.DataFrame, out: Path) -> None:
    """Relate a pre-existing output offset to null actions, without fitting a trend."""
    from analysis.references import load_references
    from analysis.sensitivity import PROTOCOLS
    from identification.objective import ROOT

    frame = data[(data.protocol == "STEP4") & data.case.str.startswith("S")]
    stop = frame[frame.policy == "Stop"].set_index("case")
    pred = frame[frame.policy == "NMPC-0.5"].set_index("case").sort_index()
    unit = pd.read_csv(ROOT / "results/m14/scenarios.csv").weight.iloc[:8].to_numpy()
    baseline = PROTOCOLS["STEP4"][0]
    ref = load_references()["M09"]
    mass = baseline * (.95 + .1*unit)
    offsets = baseline - mass + np.array([ref.model(w).metabolism.baseline_fat_kg for w in mass])
    offsets -= ref.model(baseline).metabolism.baseline_fat_kg
    fig, grid = plt.subplots(2, 1, figsize=(10, 5.7), sharex=True)
    grid[0].bar(pred.index, offsets, color=INK)
    grid[0].set_ylabel("W predetto − W plant (kg)")
    grid[0].axhline(0, color=INK, lw=.8)
    grid[1].bar(pred.index, stop.final_kg - pred.final_kg, color=COLORS[2])
    grid[1].set(ylabel="Stop − NMPC (kg)", xlabel="Scenario M14  ·  somma dei comandi NMPC sopra ogni barra", ylim=(0, .9))
    for j, (case, row) in enumerate(pred.iterrows()):
        grid[1].text(j, stop.loc[case, "final_kg"]-row.final_kg+.03, f"Σu={row.sum_u:g}", ha="center")
    fig.subplots_adjust(bottom=.18, hspace=.1)
    save(fig, out, "counterexamples", "M16 · STEP4 · NMPC-0.5. Scarto di lettura al cambio e differenza a settimana 48. Simulazioni M14/M16, otto perturbazioni congiunte.")


def summary(data: pd.DataFrame, out: Path) -> None:
    """Give the numerical values even for overlapping projections."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fields = ["week12_kg", "final_kg", "sum_u", "auc", "roughness", "pareto4"]
    for ax, group in zip(axes, GROUPS, strict=True):
        ax.axis("off")
        rows = data[(data.protocol == group) & (data.case == "nominal")].set_index("policy")
        cells = [[name, *[f"{row[f]:.2f}" if f not in ("auc", "pareto4") else f"{row[f]:.0f}" for f in fields]]
                 for name, row in rows.iterrows()]
        table = ax.table(cellText=cells, colLabels=["Strategia", "Δ12", "Δ48", "Σu", "AUC", "ΣΔu²", "F4"],
                         cellLoc="center", colWidths=[.24,.12,.12,.12,.14,.13,.09], loc="center")
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 1.55)
        for (i, k), cell in table.get_celld().items():
            cell.set_edgecolor("white")
            cell.set_facecolor(INK if not i else ("#e6f4f0" if cells[i-1][-1] == "1" else "#eff1f5"))
            cell.get_text().set_color("white" if not i else INK)
        ax.set_title(group, color=INK)
    fig.subplots_adjust(bottom=.13, wspace=.04)
    save(fig, out, "summary", "M16 · metrics.csv · Nominali. Δ in kg a 12 e 48 settimane. AUC in nmol·giorno/L. F4 = 1 se non dominata su Δ48, Σu, AUC e Σ(Δu)².")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--m15", type=Path, required=True)
    parser.add_argument("--m16", type=Path, required=True)
    args = parser.parse_args()
    mpl.use("Agg")
    mpl.rcParams.update({"svg.hashsalt": "m1516", "axes.spines.top": False, "axes.spines.right": False,
                         "axes.labelcolor": INK, "axes.grid": True, "grid.alpha": .18})
    architecture(args.m15)
    stability(args.m15)
    profiles(pd.read_csv(args.m16 / "traces.csv"), args.m16)
    table_data = pd.read_csv(args.m16 / "metrics.csv")
    comparisons(table_data, args.m16)
    counterexamples(table_data, args.m16)
    summary(table_data, args.m16)
