"""Reconstruct the Human Weight Simulator example in Hall et al. (2011), Fig. 3."""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
from scipy.integrate import solve_ivp

from cibernetica.hall_nonlinear import Diet, HallMetabolism
from cibernetica.metabolism import KJ_PER_KCAL

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def run(output_dir: Path) -> dict[str, float]:
    """Compare the reconstructed case with the published goal and final outputs."""
    baseline_energy = 12651 / KJ_PER_KCAL
    pal = 1.5
    weight = 100.0
    carb_fraction = 0.50
    activity = (0.9 * pal - 1) * (baseline_energy / pal) / weight
    model = HallMetabolism(
        weight, 27.2, Diet(baseline_energy, carb_fraction * baseline_energy), activity,
    )

    daily_states = []
    expenditure_days = []
    energy_expenditure = []
    state = model.initial_state()
    for start, end, delta_kj in [(0, 180, -5014), (180, 365, -1784)]:
        energy = baseline_energy + delta_kj / KJ_PER_KCAL
        diet = Diet(energy, carb_fraction * energy)

        def derivative(_time: float, values: np.ndarray) -> np.ndarray:
            return model.rates(values, diet)[0]

        days = np.arange(start, end + 1)
        solution = solve_ivp(
            derivative, (start, end), state, t_eval=days, rtol=1e-9, atol=1e-10,
        )
        if not solution.success:
            raise RuntimeError(solution.message)
        state = solution.y[:, -1]
        samples = solution.y[:, :-1] if end == 180 else solution.y
        daily_states.append(samples)
        expenditure_days.extend(days)
        energy_expenditure.extend(model.rates(sample, diet)[1] for sample in solution.y.T)

    day = np.arange(366)
    states = np.column_stack(daily_states)
    weights = model.weight_kg(states)
    fat_kg = states[0]
    lean_kg = weights - fat_kg
    final_fat_percent = 100 * fat_kg[-1] / weights[-1]
    metrics = {
        "weight_day_180_kg": float(weights[180]),
        "goal_day_180_kg": 80.0,
        "weight_day_365_kg": float(weights[-1]),
        "published_weight_day_365_kg": 80.5,
        "difference_day_365_kg": float(weights[-1] - 80.5),
        "fat_day_365_pct": float(final_fat_percent),
        "published_fat_day_365_pct": 18.1,
        "difference_fat_day_365_percentage_points": float(final_fat_percent - 18.1),
        "minimum_glycogen_kg": float(np.min(states[2])),
    }

    fig, axes = plt.subplots(2, 1, figsize=(8.6, 6.4), sharex=True, layout="constrained")
    axes[0].plot(day, weights, label="Peso", color="#006273")
    axes[0].plot(day, fat_kg, label="Massa grassa", color="#a45216")
    axes[0].plot(day, lean_kg, label="Massa priva di grasso", color="#485171")
    axes[0].scatter(
        [365], [80.5], marker="o", facecolors="white", edgecolors="#006273",
        label="Peso finale pubblicato", zorder=4,
    )
    axes[0].set_ylabel("Massa (kg)")
    intake = baseline_energy + np.where(day < 180, -5014, -1784) / KJ_PER_KCAL
    axes[1].step(day, intake, where="post", label="Apporto", color="#006273")
    axes[1].plot(expenditure_days, energy_expenditure, label="Dispendio", color="#a45216")
    axes[1].set_ylabel("Energia (kcal/giorno)")
    axes[1].set_xlabel("Tempo (giorni)")
    for axis in axes:
        axis.axvline(180, color="#adb5bd", linestyle=":", linewidth=1)
        axis.grid(axis="y", alpha=0.22)
    axes[0].legend(loc="center right", bbox_to_anchor=(0.99, 0.4), frameon=False)
    axes[1].legend(loc="upper right", frameon=False)
    fig.suptitle("Bilancio energetico non lineare · esempio di Hall et al. (2011)")

    figures = output_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "hall_lancet.png", dpi=170)
    plt.close(fig)
    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "hall_lancet.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    return metrics


def main() -> None:
    """Run the published model benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
