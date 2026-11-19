"""Run exploratory integrated scenarios and a weight-only sensitivity analysis."""

import argparse
from dataclasses import replace
import json
from pathlib import Path

import matplotlib
import numpy as np
from scipy.integrate import simpson

from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.model import IntegratedModel, IntegratedTrajectory, simulate_integrated
from cibernetica.pd import AppetitePD, NormalizedEffect
from cibernetica.pk import PKParameters
from cibernetica.scenarios import (
    DAYS_PER_WEEK,
    HALL_ORIGINAL_LINEAR,
    SCENARIOS,
    STEP_1_BASELINE_WEIGHT_KG,
    STEP_4_RUN_IN_WEEKS,
    STEP_LIFESTYLE_TARGET,
    exploratory_pd,
    hall_reference_models,
)
from simulations.hall_figure_1gh import ORIGINAL_FEEDBACK, ORIGINAL_RAMP, simulate_reference

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OMISSION_DAY = STEP_4_RUN_IN_WEEKS * DAYS_PER_WEEK


def run_scenario(name: str, model: IntegratedModel) -> IntegratedTrajectory:
    """Sample one registered scenario on a regular grid including both endpoints."""
    scenario = SCENARIOS[name]
    horizon = DAYS_PER_WEEK * scenario.horizon_weeks
    days = np.arange(0, horizon + 0.25, 0.25)
    return simulate_integrated(model, days, scenario.doses)


def weight_only_sensitivity(model: IntegratedModel) -> dict[str, object]:
    """Differentiate synthetic STEP-like weight samples in log-parameter coordinates."""
    metabolism = model.metabolism
    assert isinstance(metabolism, HallMetabolism)
    pd = model.pd
    names = ("EC50", "hill_coefficient", "P_infinity", "delta_k_infinity", "C_Forbes")
    nominal = np.array([
        pd.effect.ec50_nmol_per_l,
        pd.effect.hill_coefficient,
        pd.suppression_asymptote_kcal_per_day,
        pd.gain_reduction_asymptote_kcal_per_kg_day,
        metabolism.forbes_kg,
    ])
    log_step = 0.01
    weeks = np.array([4, 8, 12, 16, 20, 28, 36, 44, 52, 60, 68])
    days = DAYS_PER_WEEK * weeks
    scenario = SCENARIOS["S02"]
    derivatives = []
    for direction in np.eye(nominal.size):
        weights = []
        for sign in (-1, 1):
            ec50, hill, p_infinity, delta_k_infinity, forbes = (
                nominal * np.exp(sign * log_step * direction)
            )
            effect = NormalizedEffect(ec50, hill)
            reference = pd.reference_concentration_nmol_per_l
            factor = float(effect.evaluate(reference))
            perturbed = replace(
                model,
                pd=AppetitePD(
                    effect, reference, p_infinity * factor,
                    pd.baseline_gain_kcal_per_kg_day, delta_k_infinity * factor,
                ),
                metabolism=replace(metabolism, forbes_kg=forbes),
            )
            weights.append(simulate_integrated(perturbed, days, scenario.doses).weight_kg)
        derivatives.append((weights[1] - weights[0]) / (2 * log_step))

    jacobian = np.column_stack(derivatives)
    _, singular_values, directions = np.linalg.svd(jacobian, full_matrices=False)
    norms = np.linalg.norm(jacobian, axis=0)
    unit_columns = jacobian / norms
    weakest = directions[-1]
    weakest = weakest * np.sign(weakest[np.argmax(np.abs(weakest))])
    return {
        "data": "Synthetic weight only; no observations used.",
        "parameter_order": names,
        "nominal_parameters": nominal.tolist(),
        "sample_weeks": weeks.tolist(),
        "finite_difference_log_step": log_step,
        "jacobian_kg_per_log_parameter": jacobian.tolist(),
        "column_cosine": (unit_columns.T @ unit_columns).tolist(),
        "singular_values_kg_per_log_parameter": singular_values.tolist(),
        "condition_number": float(singular_values[0] / singular_values[-1]),
        "weakest_parameter_direction": weakest.tolist(),
    }


def endpoint(trajectory: IntegratedTrajectory) -> dict[str, float]:
    """Report weight and PK/PD outputs at the end of a scenario."""
    summary = {
        "end_week": float(trajectory.days[-1] / DAYS_PER_WEEK),
        "weight_change_kg": float(trajectory.weight_kg[-1] - trajectory.weight_kg[0]),
        "concentration_nmol_per_l": float(trajectory.concentration_nmol_per_l[-1]),
        "gain_kcal_per_kg_day": float(trajectory.gain_kcal_per_kg_day[-1]),
    }
    if trajectory.fat_kg is not None and trajectory.fat_free_kg is not None:
        summary["fat_change_kg"] = float(trajectory.fat_kg[-1] - trajectory.fat_kg[0])
        summary["fat_free_change_kg"] = float(trajectory.fat_free_kg[-1] - trajectory.fat_free_kg[0])
    return summary


def draw(
    figures: Path, continued: IntegratedTrajectory, withdrawn: IntegratedTrajectory,
    linear: IntegratedTrajectory, adjusted: IntegratedTrajectory,
    pd0: IntegratedTrajectory, hill: IntegratedTrajectory, hall_weights: np.ndarray,
) -> None:
    """Plot the chained signals, weight comparison and body composition."""
    teal, amber, blue, purple, grey = "#006273", "#a45216", "#365c90", "#69467e", "#59616b"
    fig, axes = plt.subplots(4, 2, figsize=(12.6, 11.6), sharex=True, layout="constrained")
    axes = axes.ravel()

    def trace(panel, trajectory, values, label, color=teal, style="-"):
        panel.plot(trajectory.days / DAYS_PER_WEEK, values, label=label, color=color, linestyle=style)

    both = (
        (continued, "Prosecuzione", teal, "-"),
        (withdrawn, "Sospensione", amber, "--"),
    )
    for trajectory, label, color, style in both:
        trace(axes[0], trajectory, trajectory.concentration_nmol_per_l, label, color, style)
        trace(axes[1], trajectory, trajectory.normalized_effect, label + " · Emax", color, style)
        trace(axes[2], trajectory, trajectory.gain_kcal_per_kg_day, label + " · PD1", color, style)
        trace(axes[3], trajectory, trajectory.suppression_kcal_per_day, label, color, style)
        trace(axes[5], trajectory, trajectory.weight_kg, label + " · non lineare", color, style)
        trace(axes[6], trajectory, trajectory.fat_kg, label + " · Forbes originale", color, style)
        trace(axes[7], trajectory, trajectory.fat_free_kg, label + " · Forbes originale", color, style)
    trace(axes[1], hill, hill.normalized_effect, "Prosecuzione · Hill", purple, ":")
    trace(axes[2], pd0, pd0.gain_kcal_per_kg_day, "Prosecuzione · PD0", blue, ":")
    trace(axes[4], continued, continued.intake_kcal_per_day, "Apporto · prosecuzione")
    trace(axes[4], continued, continued.expenditure_kcal_per_day, "Dispendio · prosecuzione", blue)
    trace(axes[4], withdrawn, withdrawn.intake_kcal_per_day, "Apporto · sospensione", amber, "--")
    trace(axes[4], withdrawn, withdrawn.expenditure_kcal_per_day, "Dispendio · sospensione", grey, ":")
    trace(axes[5], linear, linear.weight_kg, "Prosecuzione · lineare", blue, "--")
    trace(axes[5], continued, hall_weights, "Hall 2024 · rampa", grey, ":")
    trace(axes[5], pd0, pd0.weight_kg, "Prosecuzione · PD0", purple, "-.")
    trace(axes[6], adjusted, adjusted.fat_kg, "Prosecuzione · Forbes modificato", purple, ":")
    trace(axes[7], adjusted, adjusted.fat_free_kg, "Prosecuzione · Forbes modificato", purple, ":")

    panels = (
        ("Esposizione plasmatica", "Concentrazione (nmol/L)"),
        ("Effetto farmacodinamico", "Effetto normalizzato"),
        ("Retroazione omeostatica", "Guadagno (kcal/kg/giorno)"),
        ("Soppressione farmacologica", "P(C) (kcal/giorno)"),
        ("Bilancio non lineare", "Energia (kcal/giorno)"),
        ("Peso corporeo", "Peso (kg)"),
        ("Composizione corporea", "Massa grassa (kg)"),
        ("Composizione corporea", "Massa priva di grasso (kg)"),
    )
    legend_locations = (
        ("center right", None), ("center right", None), ("center right", None),
        ("center right", None), ("lower right", None), ("upper right", None),
        ("center right", None), ("center right", (0.99, 0.72)),
    )
    for axis, (title, unit), (position, anchor) in zip(axes, panels, legend_locations, strict=True):
        axis.set(title=title, ylabel=unit, xlim=(0, 104), xticks=[0, 20, 40, 60, 80, 104])
        axis.grid(axis="y", alpha=0.2)
        axis.axvline(STEP_4_RUN_IN_WEEKS, color="#a5a9ae", linestyle=":", linewidth=0.9)
        axis.legend(loc=position, bbox_to_anchor=anchor, fontsize=7.4)
    for axis in axes[-2:]:
        axis.set_xlabel("Tempo dall’inizio (settimane)")
    fig.suptitle("Integrazione PK/PD con Hall · scenari esplorativi", fontsize=17)
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "integrated_pkpd.png", dpi=165)
    plt.close(fig)


def run(output_dir: Path) -> dict[str, object]:
    """Execute S01–S06 and write the reproducible verification artifacts."""
    pk = PKParameters.from_fda_reference()
    baseline, adjusted_baseline = hall_reference_models()
    emax = exploratory_pd(pk, "PD1")
    model = IntegratedModel(pk, emax, baseline)
    linear_model = IntegratedModel(pk, emax, HALL_ORIGINAL_LINEAR, STEP_1_BASELINE_WEIGHT_KG)
    variants = {
        "PD0_Emax": exploratory_pd(pk, "PD0"),
        "PD0_Hill": exploratory_pd(pk, "PD0", hill_coefficient=2),
        "PD1_Emax": emax,
        "PD1_Hill": exploratory_pd(pk, "PD1", hill_coefficient=2),
    }
    absent = run_scenario("S01", model)
    nominal = run_scenario("S02", model)
    continued = run_scenario("S03", model)
    withdrawn = run_scenario("S04", model)
    linear = run_scenario("S03", linear_model)
    adjusted = run_scenario("S03", replace(model, metabolism=adjusted_baseline))
    comparisons = {
        name: run_scenario("S06", replace(model, pd=pd))
        for name, pd in variants.items()
    }
    hall_comparison = run_scenario("S05", model)
    hall_values = simulate_reference(
        baseline, ORIGINAL_FEEDBACK, ORIGINAL_RAMP, hall_comparison.days,
    )
    hall_weights = model.baseline_weight_kg * (1 + hall_values["weight"] / 100)
    with_lifestyle = run_scenario("S02", replace(
        model, pd=exploratory_pd(pk, "PD1", lifestyle_deficit_kcal_per_day=STEP_LIFESTYLE_TARGET),
        lifestyle_deficit_kcal_per_day=STEP_LIFESTYLE_TARGET,
    ))

    final_week = linear.days >= linear.days[-1] - DAYS_PER_WEEK
    periodic_pole = -(
        HALL_ORIGINAL_LINEAR.epsilon_kcal_per_kg_day + linear.gain_kcal_per_kg_day[final_week]
    ) / HALL_ORIGINAL_LINEAR.rho_kcal_per_kg
    multiplier = np.exp(simpson(periodic_pole, x=linear.days[final_week]))
    first, last = np.searchsorted(
        linear.days, linear.days[-1] - DAYS_PER_WEEK * np.array([2, 1]),
    )
    week_before = linear.concentration_nmol_per_l[first:last + 1]
    week_after = linear.concentration_nmol_per_l[final_week]
    omission_index = int(np.searchsorted(withdrawn.days, OMISSION_DAY))
    tighter = simulate_integrated(model, withdrawn.days, SCENARIOS["S04"].doses, rtol=1e-11, atol=1e-13)
    looser = simulate_integrated(model, withdrawn.days, SCENARIOS["S04"].doses, rtol=1e-5, atol=1e-7)
    hall_rmse = float(np.sqrt(np.mean((hall_comparison.weight_kg - hall_weights)**2)))
    metrics = {
        "scope": "Exploratory simulations; STEP protocols supply nominal inputs, not fit data.",
        "reference_concentration_nmol_per_l": emax.reference_concentration_nmol_per_l,
        "hypotheses": {
            name: {
                "hill_coefficient": pd.effect.hill_coefficient,
                "ec50_nmol_per_l_exploratory": pd.effect.ec50_nmol_per_l,
                "p_infinity_kcal_per_day": pd.suppression_asymptote_kcal_per_day,
                "delta_k_infinity_kcal_per_kg_day": pd.gain_reduction_asymptote_kcal_per_kg_day,
            }
            for name, pd in variants.items()
        },
        "PD2": "Deferred: current evidence does not isolate an appetite-specific effect delay.",
        "S01": endpoint(absent),
        "S02": endpoint(nominal),
        "S03": {
            "nonlinear_original": endpoint(continued),
            "nonlinear_adjusted_partition": endpoint(adjusted),
            "linear": endpoint(linear),
        },
        "S04": {
            **endpoint(withdrawn),
            "first_omitted_dose_day": OMISSION_DAY,
            "weight_regain_after_first_omission_kg": float(
                withdrawn.weight_kg[-1] - withdrawn.weight_kg[omission_index]
            ),
            "gain_at_first_omission_kcal_per_kg_day": float(
                withdrawn.gain_kcal_per_kg_day[omission_index]
            ),
        },
        "S05": {
            "weight_rmse_vs_phenomenological_hall_kg": hall_rmse,
            "hall_end_weight_change_kg": float(hall_weights[-1] - hall_weights[0]),
            "pkpd_end_weight_change_kg": endpoint(hall_comparison)["weight_change_kg"],
        },
        "S06": {name: endpoint(result) for name, result in comparisons.items()},
        "lifestyle_allocation": {
            "constant_deficit_kcal_per_day": STEP_LIFESTYLE_TARGET,
            "drug_suppression_at_reference_kcal_per_day": (
                emax.suppression_at_reference_kcal_per_day - STEP_LIFESTYLE_TARGET
            ),
            "week_68": endpoint(with_lifestyle),
        },
        "linear_stability": {
            "no_drug_equilibrium_kg_and_pole_per_day": linear_model.linear_equilibrium(0.0),
            "clamped_reference_equilibrium_kg_and_pole_per_day": linear_model.linear_equilibrium(
                emax.reference_concentration_nmol_per_l
            ),
            "final_week_linear_weight_multiplier": float(multiplier),
            "max_final_two_week_pk_profile_difference_nmol_per_l": float(
                np.max(np.abs(week_after - week_before))
            ),
            "final_week_weight_drift_kg": float(
                linear.weight_kg[-1] - linear.weight_kg[final_week][0]
            ),
        },
        "solver_convergence": {
            "rel_and_abs_tolerances_loose": [1e-5, 1e-7],
            "rel_and_abs_tolerances_tight": [1e-11, 1e-13],
            "max_abs_weight_difference_kg": float(np.max(np.abs(looser.weight_kg - tighter.weight_kg))),
            "max_abs_concentration_difference_nmol_per_l": float(np.max(np.abs(
                looser.concentration_nmol_per_l - tighter.concentration_nmol_per_l
            ))),
        },
        "weight_only_sensitivity_PD1_Hill": weight_only_sensitivity(
            replace(model, pd=variants["PD1_Hill"])
        ),
    }
    draw(
        output_dir / "figures", continued, withdrawn, linear, adjusted,
        comparisons["PD0_Emax"], comparisons["PD1_Hill"], hall_weights,
    )
    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "integrated_pkpd.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    return metrics


def main() -> None:
    """Run the PK/PD study and print the saved metrics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
