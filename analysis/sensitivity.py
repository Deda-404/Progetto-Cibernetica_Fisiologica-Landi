"""Withdrawal trajectories, local parameter derivatives and lifestyle scenarios."""

from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
from scipy.integrate import solve_ivp

from analysis.linearization import check_hall_trajectory, forbes_invariant
from analysis.references import Reference, eta
from analysis.stability import equivalent_linear, nonlinear_equilibrium, reduced_jacobian
from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.model import IntegratedModel, IntegratedTrajectory
from cibernetica.pd import NormalizedEffect
from identification.objective import FloatArray
from simulations.weight_regain import (
    EXTENSION_BASELINE_KG, EXTENSION_FOLLOW_UP_WEEKS, STEP_4_BASELINE_KG, STEP_4_RUN_IN_WEEKS,
    STEP_TREATMENT_WEEKS, follow_up, recovery_metrics, run_in,
)

PROTOCOLS = {
    "STEP4": (STEP_4_BASELINE_KG, STEP_4_RUN_IN_WEEKS, STEP_TREATMENT_WEEKS - STEP_4_RUN_IN_WEEKS),
    "Extension": (EXTENSION_BASELINE_KG, STEP_TREATMENT_WEEKS, EXTENSION_FOLLOW_UP_WEEKS),
}
SIGNALS = ("weight_kg", "concentration_nmol_per_l", "suppression_kcal_per_day", "gain_kcal_per_kg_day",
           "intake_kcal_per_day", "expenditure_kcal_per_day", "fat_kg", "fat_free_kg")
PK_NAMES = ("absorption_per_day", "apparent_clearance_l_per_day", "apparent_volume_l")


@dataclass(frozen=True)
class Coordinate:
    """Store a local coordinate's scale and admissible numerical bounds."""

    name: str
    value: float
    scale: float
    lower: float = 0.0
    upper: float = np.inf


def coordinates(model: IntegratedModel) -> tuple[Coordinate, ...]:
    """Predefined scales for the dimensionless local derivatives."""
    pd, pk, hall = model.pd, model.pk, model.metabolism
    assert isinstance(hall, HallMetabolism)
    return (
        Coordinate("deficit", model.lifestyle_deficit_kcal_per_day, 500, upper=500),
        Coordinate("suppression", pd.suppression_at_reference_kcal_per_day, 1600, upper=1600),
        Coordinate("eta", eta(pd), 1, upper=0.95),
        Coordinate("ec50", pd.effect.ec50_nmol_per_l, pd.reference_concentration_nmol_per_l, 1e-6),
        Coordinate("hill", pd.effect.hill_coefficient, 1, 0.5, 3),
        Coordinate("forbes_kg", hall.forbes_kg, hall.forbes_kg, 1e-6),
        *(Coordinate(name, getattr(pk, name), getattr(pk, name), 1e-6) for name in PK_NAMES),
        Coordinate("baseline_gain", pd.baseline_gain_kcal_per_kg_day, pd.baseline_gain_kcal_per_kg_day, 1e-6),
        Coordinate("activity_kcal_per_kg_day", hall.activity_kcal_per_kg_day, hall.activity_kcal_per_kg_day),
    )


def with_parameters(model: IntegratedModel, values: dict[str, float]) -> IntegratedModel:
    """Perturb named quantities, holding reference concentration and other parameters fixed."""
    pd, pk, hall = model.pd, model.pk, model.metabolism
    assert isinstance(hall, HallMetabolism)
    effect = NormalizedEffect(values.get("ec50", pd.effect.ec50_nmol_per_l),
                              values.get("hill", pd.effect.hill_coefficient))
    gain = values.get("baseline_gain", pd.baseline_gain_kcal_per_kg_day)
    reduced = values.get("eta", eta(pd)) * gain * float(effect.evaluate(pd.reference_concentration_nmol_per_l))
    pd = replace(pd, effect=effect, baseline_gain_kcal_per_kg_day=gain,
                 gain_reduction_at_reference_kcal_per_kg_day=reduced,
                 suppression_at_reference_kcal_per_day=values.get("suppression", pd.suppression_at_reference_kcal_per_day))
    pk = replace(pk, **{name: values[name] for name in PK_NAMES if name in values})
    hall = replace(hall, **{name: values[name] for name in ("forbes_kg", "activity_kcal_per_kg_day") if name in values})
    return replace(model, pk=pk, pd=pd, metabolism=hall,
                   lifestyle_deficit_kcal_per_day=values.get("deficit", model.lifestyle_deficit_kcal_per_day))


def withdrawal(model: IntegratedModel, protocol: str) -> tuple[IntegratedTrajectory, IntegratedModel]:
    """Run the two study phases and preserve the state at the first omitted dose."""
    _, initial_weeks, follow_weeks = PROTOCOLS[protocol]
    before = run_in(model, initial_weeks)
    after_model = replace(model, lifestyle_deficit_kcal_per_day=0) if protocol == "Extension" else model
    after = follow_up(after_model, before, follow_weeks)
    check_hall_trajectory(model, before.states)
    check_hall_trajectory(after_model, after.states)
    return after, after_model


def sample_trace(trace: IntegratedTrajectory) -> dict[str, FloatArray]:
    """Return weekly outputs on a common time axis, including the recovery baseline."""
    sampled = {name: getattr(trace, name)[::7] for name in SIGNALS}
    return {"days": trace.days[::7], **sampled, "regain_kg": sampled["weight_kg"] - sampled["weight_kg"][0]}


def summarize_withdrawal(trace: IntegratedTrajectory, model: IntegratedModel) -> dict:
    """Quantify recovery, tissue shifts and dominant terminal relaxation scales."""
    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    steady = nonlinear_equilibrium(model)
    slow = float(np.max(np.linalg.eigvals(reduced_jacobian(model, steady, 0)).real))
    return {
        **recovery_metrics(trace.days, trace.weight_kg, model.baseline_weight_kg),
        "fat_change_kg": float(trace.fat_kg[-1] - trace.fat_kg[0]),
        "fat_free_change_kg": float(trace.fat_free_kg[-1] - trace.fat_free_kg[0]),
        "final_fat_kg": float(trace.fat_kg[-1]), "final_fat_free_kg": float(trace.fat_free_kg[-1]),
        "forbes_drift_kg": float(np.max(np.abs(forbes_invariant(hall, trace.states[2:])))),
        "pk_terminal_tau_days": 1 / min(model.pk.absorption_per_day, model.pk.elimination_per_day),
        "terminal_equilibrium_weight_kg": float(hall.weight_kg(steady)),
        "terminal_reduced_spectral_abscissa_day": slow,
        "terminal_reduced_tau_days": -1 / slow if slow < 0 else None,
        "linear_terminal_tau_days": -1 / equivalent_linear(model).linear_equilibrium(0)[1],
    }


def stencil(coordinate: Coordinate, step: float) -> tuple[tuple[float, ...], FloatArray]:
    """Build a centered or second-order one-sided stencil in scaled coordinates."""
    z = coordinate.value
    h = step * coordinate.scale
    if z - h < coordinate.lower:
        return (0.0, h, 2 * h), np.array([-3, 4, -1]) / (2 * step)
    if z + h > coordinate.upper:
        return (0.0, -h, -2 * h), np.array([3, -4, 1]) / (2 * step)
    return (-h, h), np.array([-1, 1]) / (2 * step)


LOCAL_METRICS = ("end_weight_kg", "signed_weight_change_kg", "days_to_half_regain", "final_fat_kg",
                 "final_fat_free_kg", "terminal_reduced_tau_days", "terminal_reduced_spectral_abscissa_day",
                 "pk_terminal_tau_days", "linear_terminal_tau_days")


def local_sensitivity(model: IntegratedModel, protocol: str) -> dict:
    """Differentiate recovery metrics and trajectories at two physical step sizes."""
    nominal, terminal = withdrawal(model, protocol)
    base = (summarize_withdrawal(nominal, terminal), sample_trace(nominal))
    results = {}
    for coordinate in coordinates(model):
        by_step = []
        for step in (0.01, 0.005):
            offsets, weights = stencil(coordinate, step)
            runs = []
            for offset in offsets:
                if offset == 0:
                    runs.append(base)
                else:
                    candidate = with_parameters(model, {coordinate.name: coordinate.value + offset})
                    trace, after = withdrawal(candidate, protocol)
                    runs.append((summarize_withdrawal(trace, after), sample_trace(trace)))
            metrics = {}
            for metric in LOCAL_METRICS:
                values = [run[0][metric] for run in runs]
                metrics[metric] = None if None in values else float(weights @ np.array(values))
            time_series = {
                signal: weights @ np.stack([run[1][signal] for run in runs])
                for signal in ("weight_kg", "regain_kg", "fat_kg", "fat_free_kg", "intake_kcal_per_day")
            }
            by_step.append((metrics, time_series))
        coarse, fine = by_step
        results[coordinate.name] = {
            "nominal": coordinate.value, "scale": coordinate.scale, "steps": [0.01, 0.005],
            "fine_metrics": fine[0], "coarse_metrics": coarse[0],
            "fine_weekly": {metric: values.tolist() for metric, values in fine[1].items()},
            "step_difference_sup": {key: float(np.max(np.abs(fine[1][key] - coarse[1][key]))) for key in fine[1]},
        }
    return {"days": base[1]["days"].tolist(), "coordinates": results}


def lifestyle_paths(reference: Reference) -> dict:
    """Change the Extension lifestyle input alone and test separate BMI/fat starts."""
    baseline, treatment_weeks, follow_weeks = PROTOCOLS["Extension"]
    model = reference.model(baseline)
    before = run_in(model, treatment_weeks)
    days = np.arange(7 * follow_weeks + 1, dtype=float)
    start = before.states[:, -1]
    deficit = model.lifestyle_deficit_kcal_per_day
    profiles: dict[str, Callable[[float], float]] = {
        "interruption": lambda _: 0.0, "maintain": lambda _: deficit, "half": lambda _: deficit / 2,
        "ramp_4_weeks": lambda t: deficit * max(0.0, 1 - t / 28),
        "ramp_12_weeks": lambda t: deficit * max(0.0, 1 - t / 84),
    }
    outputs = {}
    for name, schedule in profiles.items():
        solution = solve_ivp(lambda t, x: replace(model, lifestyle_deficit_kcal_per_day=schedule(t)).rates(x),
                             (0, days[-1]), start, t_eval=days, method="DOP853", rtol=1e-10, atol=1e-12,
                             max_step=1 / model.pk.absorption_per_day)
        if not solution.success:
            raise RuntimeError(solution.message)
        check_hall_trajectory(model, solution.y)
        weight = model.metabolism.weight_kg(solution.y[2:])
        outputs[name] = {"metrics": recovery_metrics(days, weight, baseline), "weight_kg": weight[::7].tolist(),
                         "deficit_kcal_day": [schedule(t) for t in days[::7]]}

    initializations = []
    height = 1.70
    for bmi, fraction in ((30, 0.35), (35, 0.40), (35, 0.35), (40, 0.45)):
        weight = bmi * height**2
        candidate = reference.model(weight)
        candidate = replace(candidate, metabolism=replace(candidate.metabolism, baseline_fat_kg=weight * fraction))
        trace, after = withdrawal(candidate, "Extension")
        initializations.append({
            "bmi_kg_m2": bmi, "height_m": height, "baseline_weight_kg": weight, "baseline_fat_kg": weight * fraction,
            "baseline_energy_kcal_day": candidate.metabolism.baseline_diet.energy_kcal_per_day,
            "metrics": summarize_withdrawal(trace, after), "weight_kg": trace.weight_kg[::7].tolist(),
        })
    return {"days": days[::7].tolist(), "profiles": outputs, "initializations": initializations}
