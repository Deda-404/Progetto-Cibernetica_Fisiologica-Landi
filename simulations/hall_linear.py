"""Generate the first open-loop experiment, its plot and numerical diagnostics."""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np

from cibernetica.metabolism import IntakePhase, LinearParameters, simulate_linear

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def run(output_dir: Path) -> dict[str, float]:
    """Compare the numerical response with the exact piecewise solution."""
    model = LinearParameters.from_ajcn()
    duration_days = 900
    release_day = 180
    restriction = -300.0
    initial_weight = 105.0
    height = 1.72
    time = np.arange(duration_days + 1, dtype=float)
    baseline = simulate_linear(model, time, [IntakePhase(duration_days, 0)])
    sustained = simulate_linear(model, time, [IntakePhase(duration_days, restriction)])
    released = simulate_linear(
        model, time, [IntakePhase(release_day, restriction), IntakePhase(duration_days, 0)]
    )

    exact_sustained = model.constant_intake_solution(time, 0, restriction)
    after_release = time >= release_day
    exact_released = exact_sustained.copy()
    exact_released[after_release] = model.constant_intake_solution(
        time[after_release] - release_day, exact_sustained[release_day], 0,
    )
    metrics = {
        "rho_kcal_per_kg": model.rho_kcal_per_kg,
        "epsilon_kcal_per_kg_day": model.epsilon_kcal_per_kg_day,
        "time_constant_days": model.time_constant_days,
        "half_time_days": model.time_constant_days * np.log(2),
        "baseline_max_abs_change_kg": float(np.max(np.abs(baseline))),
        "initial_weight_kg": initial_weight,
        "initial_bmi_kg_per_m2": initial_weight / height**2,
        "restriction_kcal_per_day": restriction,
        "weight_change_at_day_180_kg": float(released[release_day]),
        "weight_change_at_day_900_sustained_kg": float(sustained[-1]),
        "weight_change_at_day_900_released_kg": float(released[-1]),
        "weight_regain_from_day_180_to_900_kg": float(released[-1] - released[release_day]),
        "equilibrium_change_under_restriction_kg": restriction / model.epsilon_kcal_per_kg_day,
        "max_abs_analytic_error_kg": max(
            float(np.max(np.abs(sustained - exact_sustained))),
            float(np.max(np.abs(released - exact_released))),
        ),
    }

    fig, (weight_ax, intake_ax) = plt.subplots(
        2, 1, figsize=(9, 6.4), sharex=True, layout="constrained",
        height_ratios=[2, 1],
    )
    series = (
        ("Baseline", baseline, np.zeros_like(time), "#66717f", ":"),
        ("Restrizione continua", sustained, np.full_like(time, restriction), "#006273", "-"),
        ("Ripristino dell’apporto", released, np.where(after_release, 0, restriction),
         "#a45216", "--"),
    )
    for label, weight_change, intake, color, linestyle in series:
        weight_ax.plot(time, weight_change, label=label, color=color, linestyle=linestyle)
        intake_ax.step(time, intake, where="post", color=color, linestyle=linestyle)
    weight_ax.set_ylabel("Variazione del peso (kg)")
    bmi_ax = weight_ax.secondary_yaxis(
        "right", functions=(
            lambda change: (initial_weight + change) / height**2,
            lambda bmi: bmi * height**2 - initial_weight,
        ),
    )
    bmi_ax.set_ylabel("BMI (kg/m²)")
    intake_ax.set_ylabel("Variazione dell’apporto\n(kcal/giorno)")
    intake_ax.set_xlabel("Tempo (giorni)")
    intake_ax.set_yticks([restriction, restriction / 2, 0])
    for axis in (weight_ax, intake_ax):
        axis.axvline(release_day, color="#adb5bd", linestyle=":", linewidth=1)
        axis.grid(axis="y", alpha=0.22)
    weight_ax.legend(loc="lower left", frameon=False)
    fig.suptitle("Modello lineare di Hall · risposta a una perturbazione dell’apporto")

    figures = output_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "hall_linear.png", dpi=170)
    plt.close(fig)
    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "hall_linear.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    return metrics


def main() -> None:
    """Run the reference simulation from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
