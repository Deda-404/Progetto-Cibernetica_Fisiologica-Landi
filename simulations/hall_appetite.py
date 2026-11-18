"""Compare the reduced and reconstructed nonlinear models with Hall (2024)."""

import argparse
import json
from pathlib import Path

import matplotlib
import numpy as np
from scipy.integrate import solve_ivp

from cibernetica.appetite import AppetiteFeedback, InterventionRamp
from cibernetica.hall_nonlinear import Diet, HallMetabolism
from cibernetica.metabolism import (
    ADAPTIVE_THERMOGENESIS_FRACTION,
    FAT_EE_KCAL_PER_KG_DAY,
    FAT_ENERGY_KCAL_PER_KG,
    FAT_SYNTHESIS_KCAL_PER_KG,
    FORBES_KG,
    LEAN_EE_KCAL_PER_KG_DAY,
    LEAN_ENERGY_KCAL_PER_KG,
    LEAN_SYNTHESIS_KCAL_PER_KG,
    THERMIC_EFFECT_FRACTION,
    LinearParameters,
)

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def alpha_from_density(rho_kcal_per_kg: float) -> float:
    """Invert Lancet Webappendix eq. 12 for the local lean-to-fat slope."""
    remaining_intake = 1 - THERMIC_EFFECT_FRACTION - ADAPTIVE_THERMOGENESIS_FRACTION
    mean_tissue_energy = rho_kcal_per_kg * remaining_intake
    return (
        FAT_ENERGY_KCAL_PER_KG + FAT_SYNTHESIS_KCAL_PER_KG - mean_tissue_energy
    ) / (
        mean_tissue_energy - LEAN_ENERGY_KCAL_PER_KG - LEAN_SYNTHESIS_KCAL_PER_KG
    )


def reconstruct_baseline(parameters: LinearParameters) -> HallMetabolism:
    """Infer the nonlinear baseline from the published local coefficients."""
    remaining_intake = 1 - THERMIC_EFFECT_FRACTION - ADAPTIVE_THERMOGENESIS_FRACTION
    alpha = alpha_from_density(parameters.rho_kcal_per_kg)
    activity = parameters.epsilon_kcal_per_kg_day * remaining_intake - (
        FAT_EE_KCAL_PER_KG_DAY + alpha * LEAN_EE_KCAL_PER_KG_DAY
    ) / (1 + alpha)
    weight = 105.4  # STEP 1, Table 1, semaglutide group.
    pal = 1.65  # Hall (2024), Methods.
    baseline_energy = activity * weight * pal / ((1 - THERMIC_EFFECT_FRACTION) * pal - 1)
    return HallMetabolism(
        weight, FORBES_KG / alpha, Diet(baseline_energy, 0.5 * baseline_energy), activity,
    )


def run(output_dir: Path) -> dict[str, float]:
    """Integrate both models and compare with digitized published simulations."""
    metabolism = LinearParameters(10800, 19)
    feedback = AppetiteFeedback(49)
    ramp = InterventionRamp(610, 1300, 112)
    loop = feedback.close_linear_loop(metabolism)
    nonlinear_model = reconstruct_baseline(metabolism)
    weight = nonlinear_model.baseline_weight_kg
    baseline = nonlinear_model.baseline_diet.energy_kcal_per_day
    days = np.arange(731, dtype=float)
    ramp_days = int(ramp.escalation_days)

    def derivative(time: float, state: np.ndarray) -> list[float]:
        return [loop.rate(state[0], -float(ramp.magnitude(time)))]

    def nonlinear_derivative(time: float, state: np.ndarray) -> np.ndarray:
        weight_change = nonlinear_model.weight_kg(state) - weight
        intake = baseline + feedback.intake_change(weight_change, float(ramp.magnitude(time)))
        return nonlinear_model.rates(state, Diet(intake, 0.5 * intake))[0]

    states = []
    initial_change = 0.0
    for start, end in [(0, ramp_days), (ramp_days, int(days[-1]))]:
        solution = solve_ivp(
            derivative, (start, end), [initial_change], t_eval=days[start:end + 1],
            rtol=1e-10, atol=1e-11,
        )
        if not solution.success:
            raise RuntimeError(solution.message)
        initial_change = float(solution.y[0, -1])
        states.append(solution.y[0, 1:] if start else solution.y[0])

    change = np.concatenate(states)
    nonlinear = solve_ivp(
        nonlinear_derivative, (0, days[-1]), nonlinear_model.initial_state(),
        dense_output=True, rtol=1e-9, atol=1e-10,
    )
    if not nonlinear.success or nonlinear.sol is None:
        raise RuntimeError(nonlinear.message)
    reference_file = Path(__file__).resolve().parents[1] / "data/processed/hall_2024_figure_1g.csv"
    reference_months, reference_pct = np.loadtxt(
        reference_file, delimiter=",", skiprows=1, usecols=(0, 1), unpack=True,
    )
    reference_days = reference_months * (365 / 12)
    nonlinear_pct = 100 * (nonlinear_model.weight_kg(nonlinear.sol(days)) / weight - 1)
    estimated_pct = 100 * (
        nonlinear_model.weight_kg(nonlinear.sol(reference_days)) / weight - 1
    )
    residual = estimated_pct - reference_pct
    intervention = ramp.magnitude(days)
    compensation = -feedback.gain_kcal_per_kg_day * change
    plateau = -ramp.maximum_kcal_per_day / loop.epsilon_kcal_per_kg_day
    metrics = {
        "time_constant_days": loop.time_constant_days,
        "published_time_constant_days": 160.0,
        "equilibrium_weight_change_kg": plateau,
        "published_equilibrium_weight_change_kg": -19.1,
        "weight_change_end_of_escalation_kg": float(change[ramp_days]),
        "weight_change_day_730_kg": float(change[-1]),
        "reconstructed_baseline_fat_kg": nonlinear_model.baseline_fat_kg,
        "reconstructed_baseline_intake_kcal_per_day": baseline,
        "figure_1g_weight_rmse_percentage_points": float(np.sqrt(np.mean(residual**2))),
        "figure_1g_weight_mean_error_percentage_points": float(np.mean(residual)),
        "figure_1g_weight_max_abs_error_percentage_points": float(np.max(np.abs(residual))),
    }

    fig, axes = plt.subplots(2, 1, figsize=(8.6, 6.4), sharex=True, layout="constrained")
    axes[0].plot(days, 100 * change / weight, color="#485171", linestyle="--", label="Lineare")
    axes[0].plot(days, nonlinear_pct, color="#006273", label="Non lineare ricostruito")
    axes[0].scatter(
        reference_days, reference_pct, marker="o", facecolors="white", edgecolors="#a45216",
        label="Simulazione pubblicata, Fig. 1G", zorder=4,
    )
    axes[0].set_ylabel("Variazione del peso (%)")
    axes[1].plot(days, -intervention, color="#a45216", label="Termine d’intervento −P")
    axes[1].plot(days, compensation, color="#485171", label="Retroazione −kΔW")
    axes[1].plot(days, compensation - intervention, color="#006273", label="Variazione dell’apporto")
    axes[1].set_title("Termini dell’apporto nel modello lineare", loc="left", fontsize=10)
    axes[1].set_ylabel("Energia (kcal/giorno)")
    axes[1].set_xlabel("Tempo (giorni)")
    for axis in axes:
        axis.axvline(ramp_days, color="#adb5bd", linestyle=":", linewidth=1)
        axis.grid(axis="y", alpha=0.22)
    axes[0].legend(loc="upper right", frameon=False)
    axes[1].legend(loc="center right", bbox_to_anchor=(0.99, 0.57), frameon=False)
    fig.suptitle("Retroazione dell’appetito · confronto con Hall (2024)")

    figures = output_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "hall_appetite.png", dpi=170)
    plt.close(fig)
    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "hall_appetite.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    return metrics


def main() -> None:
    """Run the closed-loop reference benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
