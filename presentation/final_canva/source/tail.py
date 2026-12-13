"""Plot the paired nominal weight gaps from the frozen weekly traces."""
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def build() -> None:
    """Save vector and high-resolution raster views without running the model."""
    root = Path(__file__).resolve().parents[3]
    with (root / "results/m16/traces.csv").open(encoding="utf-8") as file:
        data = {(r["protocol"], r["policy"], int(r["week"])): float(r["weight_kg"])
                for r in csv.DictReader(file) if r["case"] == "nominal"}
    plt.rcParams.update({"font.size": 17, "svg.fonttype": "none", "svg.hashsalt": "m16"})
    fig, ax = plt.subplots(figsize=(10, 6), layout="constrained")
    ax.axvspan(0, 12, color="#e2effd")
    ax.axvline(12, ls=":", color="#536273")
    ax.text(30, 7.4, "Ingresso nullo per tutti", ha="center", color="#536273")
    for group, color, style in [("Extension", "#123B70", "-"), ("STEP4", "#2674C7", "--")]:
        gap = [data[group, "Stop", j] - data[group, "NMPC-0.5", j] for j in range(49)]
        ax.plot(range(49), gap, style, lw=3, color=color, label=group.replace("STEP4", "STEP 4"))
        ax.plot([12, 48], [gap[12], gap[48]], "o", ms=9, color=color)
    ax.set(xlim=(0, 49), ylim=(-0.25, 8.5), xticks=range(0, 49, 6),
           xlabel="Settimane dal cambio", ylabel="Peso Stop − peso NMPC (kg)")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.81), frameon=False)
    for ext in ("svg", "png"):
        fig.savefig(root / f"presentation/final_canva/assets/tail.{ext}", dpi=384, metadata={"Date": None})
    svg = root / "presentation/final_canva/assets/tail.svg"
    lines = svg.read_text(encoding="utf-8").splitlines()
    svg.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8")
    plt.close(fig)


if __name__ == "__main__":
    build()
