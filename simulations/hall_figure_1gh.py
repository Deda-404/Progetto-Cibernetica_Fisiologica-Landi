"""Reconstruct Hall (2024), Figure 1G–H, and diagnose reference discrepancies."""

import argparse
import csv
from dataclasses import replace
from itertools import product
import json
from pathlib import Path

import matplotlib
import numpy as np
from numpy.typing import NDArray
from scipy.integrate import solve_ivp

from cibernetica.appetite import AppetiteFeedback, InterventionRamp
from cibernetica.hall_nonlinear import Diet, HallMetabolism
from cibernetica.metabolism import KJ_PER_KCAL, LinearParameters, alpha_from_density
from simulations.hall_appetite import reconstruct_baseline

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

DAYS_PER_MONTH = 365 / 12
ESCALATION_DAYS = 16 * 7
ORIGINAL = LinearParameters(10800, 19)
ADJUSTED = LinearParameters(8800, 24)
ORIGINAL_FEEDBACK = AppetiteFeedback(49)
ADJUSTED_FEEDBACK = AppetiteFeedback(31)
ORIGINAL_RAMP = InterventionRamp(610, 1300, ESCALATION_DAYS)
ADJUSTED_RAMP = InterventionRamp(535, 1040, ESCALATION_DAYS)
PARTITION_MULTIPLIER = 3.0
STEP_1_DEXA_WEIGHT_KG = 98.3  # STEP 1 supplement, Table S1, semaglutide group.
DATA = Path(__file__).resolve().parents[1] / "data/processed"
Series = dict[str, NDArray[np.float64]]


def load_reference() -> tuple[Series, Series]:
    """Load separate simulated traces and observed markers from the publication."""
    weight = np.loadtxt(
        DATA / "hall_2024_figure_1g.csv", delimiter=",", skiprows=1, usecols=(0, 1),
    )
    published = {"weight": weight}
    simulated = np.genfromtxt(
        DATA / "hall_2024_figure_1gh_simulated.csv", delimiter=",", names=True,
        dtype=None, encoding="utf-8",
    )
    for quantity in ("fat_mass", "intake", "expenditure"):
        rows = simulated[simulated["quantity"] == quantity]
        published[quantity] = np.column_stack([rows["month"], rows["change"]])

    clinical = np.genfromtxt(
        DATA / "hall_2024_figure_1g_observed.csv", delimiter=",", names=True,
        dtype=None, encoding="utf-8",
    )
    observed = {}
    for quantity in ("weight", "fat_mass"):
        rows = clinical[clinical["quantity"] == quantity]
        observed[quantity] = np.column_stack([rows["week"] * 7 / DAYS_PER_MONTH, rows["change_pct"]])
    return published, observed


def simulate_reference(
    model: HallMetabolism, feedback: AppetiteFeedback, ramp: InterventionRamp,
    days: NDArray[np.float64], *, fixed_carbohydrate: bool = False,
) -> Series:
    """Integrate the model at day-zero baseline, splitting at the escalation kink."""
    baseline_ei = model.baseline_diet.energy_kcal_per_day
    baseline_carb = model.baseline_diet.carb_kcal_per_day

    def diet_at(day: float, weight: float) -> Diet:
        intake = baseline_ei + feedback.intake_change(
            weight - model.baseline_weight_kg, float(ramp.magnitude(day)),
        )
        carbohydrate = baseline_carb if fixed_carbohydrate else baseline_carb * intake / baseline_ei
        return Diet(intake, carbohydrate)

    def derivative(day: float, state: NDArray[np.float64]) -> NDArray[np.float64]:
        return model.rates(state, diet_at(day, model.weight_kg(state)))[0]

    state = model.initial_state()
    states = []
    horizon = float(days[-1])
    boundaries = [0.0, horizon]
    if 0 < ramp.escalation_days < horizon:
        boundaries.insert(1, ramp.escalation_days)
    for start, end in zip(boundaries[:-1], boundaries[1:], strict=True):
        sample = (days >= start) & (days <= end)
        if start > 0:
            sample &= days > start
        solution = solve_ivp(
            derivative, (start, end), state, dense_output=True, rtol=1e-9, atol=1e-10,
        )
        if not solution.success or solution.sol is None:
            raise RuntimeError(solution.message)
        if sample.any():
            states.append(solution.sol(days[sample]))
        state = solution.y[:, -1]

    states_at_days = np.column_stack(states)
    weight = model.weight_kg(states_at_days)
    diets = [diet_at(day, mass) for day, mass in zip(days, weight, strict=True)]
    return {
        "weight": 100 * (weight / model.baseline_weight_kg - 1),
        "fat_mass": 100 * (states_at_days[0] / model.baseline_fat_kg - 1),
        "intake": np.array([diet.energy_kcal_per_day - baseline_ei for diet in diets]),
        "expenditure": np.array([
            model.rates(state, diet)[1] - baseline_ei
            for state, diet in zip(states_at_days.T, diets, strict=True)
        ]),
    }


def error_summary(residual: NDArray[np.float64]) -> dict[str, float]:
    """Summarize signed model-minus-reference residuals in their native units."""
    return {
        "n": int(residual.size),
        "rmse": float(np.sqrt(np.mean(residual**2))),
        "mae": float(np.mean(np.abs(residual))),
        "mean_signed_error": float(np.mean(residual)),
        "max_abs_error": float(np.max(np.abs(residual))),
    }


def table_1_metrics(
    metabolism: LinearParameters, feedback: AppetiteFeedback, ramp: InterventionRamp,
) -> dict[str, float]:
    """Evaluate the reduced equilibrium and time constant using rounded inputs."""
    loop = feedback.close_linear_loop(metabolism)
    return {
        "time_constant_days": loop.time_constant_days,
        "equilibrium_weight_change_kg": -ramp.maximum_kcal_per_day / loop.epsilon_kcal_per_kg_day,
    }


def run(output_dir: Path) -> dict[str, object]:
    """Compare both parametrizations, preserve observed outcomes, and write artifacts."""
    published, observed = load_reference()
    days = np.arange(731, dtype=float)
    months = days / DAYS_PER_MONTH
    baseline = reconstruct_baseline(ORIGINAL)
    implied_multiplier = (
        alpha_from_density(ADJUSTED.rho_kcal_per_kg) / alpha_from_density(ORIGINAL.rho_kcal_per_kg)
    )
    modified = replace(baseline, forbes_kg=baseline.forbes_kg * implied_multiplier)
    threefold = replace(baseline, forbes_kg=baseline.forbes_kg * PARTITION_MULTIPLIER)
    original = simulate_reference(baseline, ORIGINAL_FEEDBACK, ORIGINAL_RAMP, days)
    adjusted = simulate_reference(modified, ADJUSTED_FEEDBACK, ADJUSTED_RAMP, days)
    partition_only = simulate_reference(modified, ORIGINAL_FEEDBACK, ORIGINAL_RAMP, days)
    threefold_adjusted = simulate_reference(threefold, ADJUSTED_FEEDBACK, ADJUSTED_RAMP, days)

    def errors(curves: Series) -> dict[str, dict[str, float]]:
        return {
            name: error_summary(np.interp(points[:, 0], months, curves[name]) - points[:, 1])
            for name, points in published.items()
        }

    def at_week_68(curves: Series) -> dict[str, float]:
        return {name: float(values[68 * 7]) for name, values in curves.items()}

    # Diagonal and off-diagonal endpoints of the displayed rounding intervals.
    rounding = [
        errors(simulate_reference(
            reconstruct_baseline(LinearParameters(ORIGINAL.rho_kcal_per_kg + drho,
                                                 ORIGINAL.epsilon_kcal_per_kg_day + deps)),
            ORIGINAL_FEEDBACK, ORIGINAL_RAMP, days,
        ))
        for drho, deps in product((-50, 0, 50), (-0.5, 0, 0.5))
    ]
    fixed_carbs = simulate_reference(
        baseline, ORIGINAL_FEEDBACK, ORIGINAL_RAMP, days, fixed_carbohydrate=True,
    )
    weight_reference = published["weight"]
    intake_reference = published["intake"]
    overlap = intake_reference[
        (intake_reference[:, 0] >= weight_reference[0, 0])
        & (intake_reference[:, 0] <= weight_reference[-1, 0])
    ]
    weight_from_figure_fraction = np.interp(
        overlap[:, 0], weight_reference[:, 0], weight_reference[:, 1],
    ) / 100
    feedback_per_kg_baseline = -ORIGINAL_FEEDBACK.gain_kcal_per_kg_day * weight_from_figure_fraction
    published_intervention = ORIGINAL_RAMP.magnitude(overlap[:, 0] * DAYS_PER_MONTH)

    def cross_panel_intake_error(baseline_weight: float) -> dict[str, float]:
        implied_intake = -published_intervention + baseline_weight * feedback_per_kg_baseline
        return error_summary(implied_intake - overlap[:, 1])

    implied_weight = (overlap[:, 1] + published_intervention) / feedback_per_kg_baseline
    adjusted_coefficients = LinearParameters.from_lancet(
        modified.baseline_fat_kg, modified.activity_kcal_per_kg_day * KJ_PER_KCAL,
        forbes_kg=modified.forbes_kg,
    )
    threefold_coefficients = LinearParameters.from_lancet(
        threefold.baseline_fat_kg, threefold.activity_kcal_per_kg_day * KJ_PER_KCAL,
        forbes_kg=threefold.forbes_kg,
    )
    metrics = {
        "units": {"weight": "percentage points", "fat_mass": "percentage points",
                  "intake": "kcal/day", "expenditure": "kcal/day"},
        "original": {
            "reduced": table_1_metrics(ORIGINAL, ORIGINAL_FEEDBACK, ORIGINAL_RAMP),
            "week_68_change": at_week_68(original),
            "errors_against_published_original_simulation": errors(original),
        },
        "adjusted_reconstruction": {
            "reduced_from_table": table_1_metrics(ADJUSTED, ADJUSTED_FEEDBACK, ADJUSTED_RAMP),
            "derived_rho_kcal_per_kg": adjusted_coefficients.rho_kcal_per_kg,
            "derived_epsilon_kcal_per_kg_day": adjusted_coefficients.epsilon_kcal_per_kg_day,
            "week_68_change": at_week_68(adjusted),
        },
        "partition_only_counterfactual": {"week_68_change": at_week_68(partition_only)},
        "observed_markers_digitized": {
            "week_68_weight_change_pct": float(observed["weight"][-1, 1]),
            "week_68_fat_mass_change_pct": float(observed["fat_mass"][-1, 1]),
        },
        "diagnostics": {
            "original_rho_epsilon_rounding_grid_weight_mean_signed_error_range": [
                min(case["weight"]["mean_signed_error"] for case in rounding),
                max(case["weight"]["mean_signed_error"] for case in rounding),
            ],
            "original_rho_epsilon_rounding_grid_weight_rmse_range": [
                min(case["weight"]["rmse"] for case in rounding),
                max(case["weight"]["rmse"] for case in rounding),
            ],
            "fixed_carbohydrate_errors": errors(fixed_carbs),
            "cross_panel_intake_error_using_step_1_weight": cross_panel_intake_error(
                baseline.baseline_weight_kg),
            "cross_panel_intake_error_using_step_1_dexa_weight": cross_panel_intake_error(
                STEP_1_DEXA_WEIGHT_KG),
            "cross_panel_implied_baseline_weight_range_kg": [
                float(np.min(implied_weight)), float(np.max(implied_weight)),
            ],
            "nominal_partition_multiplier": PARTITION_MULTIPLIER,
            "partition_multiplier_implied_by_rounded_rho": implied_multiplier,
            "nominal_multiplier_derived_rho_kcal_per_kg": threefold_coefficients.rho_kcal_per_kg,
            "nominal_multiplier_derived_epsilon_kcal_per_kg_day": (
                threefold_coefficients.epsilon_kcal_per_kg_day
            ),
            "nominal_multiplier_week_68_change": at_week_68(threefold_adjusted),
        },
    }

    teal, purple, amber, charcoal = "#006273", "#624678", "#a45216", "#263849"
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 7.4), sharex=True, layout="constrained")
    panels = (
        ("weight", "1G · Peso corporeo", "Variazione dal basale (%)"),
        ("intake", "1H · Apporto energetico", "Variazione dal basale (kcal/giorno)"),
        ("fat_mass", "1G · Massa grassa", "Variazione dal basale (%)"),
        ("expenditure", "1H · Dispendio energetico", "Variazione dal basale (kcal/giorno)"),
    )
    for axis, (name, title, unit) in zip(axes.flat, panels, strict=True):
        for values, color, width, style in (
            (original[name], teal, 2, "-"), (adjusted[name], purple, 1.8, "--"),
        ):
            # Include the pre-intervention value to show the input/output jump at day zero.
            axis.plot(np.r_[0, months], np.r_[0, values], color=color, linewidth=width, linestyle=style)
        axis.scatter(*published[name].T, marker="o", s=22, facecolors="white",
                     edgecolors=amber, zorder=4)
        if name in observed:
            axis.scatter(*observed[name].T, marker="s" if name == "weight" else "^",
                         color=charcoal, s=19, zorder=5)
        axis.axvline(ESCALATION_DAYS / DAYS_PER_MONTH, color="#8a9aa3", linestyle=":", linewidth=0.9)
        axis.set_title(title, loc="left", fontsize=11, fontweight="bold")
        axis.set_ylabel(unit)
        axis.set(xlim=(-0.3, 24.3), xticks=np.arange(0, 25, 4))
        axis.grid(axis="y", alpha=0.22)
    for axis in axes[1]:
        axis.set_xlabel("Tempo (mesi)")
    handles = [
        Line2D([], [], color=teal, linewidth=2, label="Ricostruzione originale"),
        Line2D([], [], color=purple, linestyle="--", label="Ricostruzione modificata"),
        Line2D([], [], color=amber, linestyle="", marker="o", markerfacecolor="white",
               label="Simulazione originale pubblicata"),
        Line2D([], [], color=charcoal, linestyle="", marker="s", label="Osservazioni riportate (1G)"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncol=2, frameon=False)
    fig.suptitle("Ricostruzione dei pannelli 1G–H · Hall (2024)")
    figures = output_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "hall_figure_1gh.png", dpi=170)
    plt.close(fig)

    output_metrics = output_dir / "metrics"
    output_metrics.mkdir(parents=True, exist_ok=True)
    (output_metrics / "hall_figure_1gh.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    with (output_metrics / "hall_figure_1gh_residuals.csv").open(
        "w", encoding="utf-8", newline="",
    ) as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("quantity", "month", "published_simulation", "reconstruction", "residual"))
        for name, points in published.items():
            predictions = np.interp(points[:, 0], months, original[name])
            for (month, reference), prediction in zip(points, predictions, strict=True):
                writer.writerow((name, month, reference, prediction, prediction - reference))
    return metrics


def main() -> None:
    """Run the joint Hall Figure 1G–H benchmark."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
