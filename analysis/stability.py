"""Autonomous equilibria and local stability of the integrated Hall system."""

from dataclasses import replace

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from analysis.linearization import (
    METABOLIC_SCALES, PK_SCALES, REDUCED, check_hall_trajectory, eigen_summary, jacobian, lift,
)
from cibernetica.hall_nonlinear import (
    CARB_SODIUM_MG_PER_DAY, ECF_MASS_KG_PER_L, GLYCOGEN_WATER_KG_PER_KG, SODIUM_FEEDBACK_MG_PER_L_DAY,
    HallMetabolism,
)
from cibernetica.metabolism import (
    ADAPTIVE_THERMOGENESIS_FRACTION, FAT_EE_KCAL_PER_KG_DAY, KJ_PER_KCAL, LEAN_EE_KCAL_PER_KG_DAY,
    THERMIC_EFFECT_FRACTION, LinearParameters,
)
from cibernetica.model import IntegratedModel
from identification.objective import FloatArray


def equivalent_linear(model: IntegratedModel) -> IntegratedModel:
    """Use the baseline Hall reduction with the same Forbes slope and activity."""
    hall = model.metabolism
    if not isinstance(hall, HallMetabolism):
        return model
    reduced = LinearParameters.from_lancet(
        hall.baseline_fat_kg, hall.activity_kcal_per_kg_day * KJ_PER_KCAL, forbes_kg=hall.forbes_kg,
    )
    return replace(model, metabolism=reduced, linear_baseline_weight_kg=hall.baseline_weight_kg)


def pk_jacobian(model: IntegratedModel) -> FloatArray:
    """Return the triangular PK generator for depot and central amount."""
    ka, ke = model.pk.absorption_per_day, model.pk.elimination_per_day
    return np.array([[-ka, 0.0], [ka, -ke]])


def clamped_rates(model: IntegratedModel, metabolic: FloatArray, concentration: float) -> FloatArray:
    """Evaluate only metabolic rates at an externally prescribed concentration."""
    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    _, suppression, gain = model.pd.response(concentration)
    intake_change = -model.lifestyle_deficit_kcal_per_day - suppression - gain * (
        hall.weight_kg(metabolic) - hall.baseline_weight_kg
    )
    return hall.rates(metabolic, model._diet(float(intake_change)))[0]


def nonlinear_equilibrium(model: IntegratedModel, concentration: float = 0.0, *, invariant: float = 0.0) -> FloatArray:
    """Solve equilibrium by energy balance and appetite closure on one Forbes leaf."""
    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    _, suppression, gain = model.pd.response(concentration)
    energy = hall.baseline_diet.energy_kcal_per_day
    activity = hall.activity_kcal_per_kg_day

    def steady_at_ratio(ratio: float) -> FloatArray:
        glycogen = hall.baseline_glycogen_kg * np.sqrt(ratio)
        fluid = CARB_SODIUM_MG_PER_DAY / SODIUM_FEEDBACK_MG_PER_L_DAY * (ratio - 1)
        at = ADAPTIVE_THERMOGENESIS_FRACTION * energy * (ratio - 1)
        accessory = (1 + GLYCOGEN_WATER_KG_PER_KG) * (glycogen - hall.baseline_glycogen_kg) + ECF_MASS_KG_PER_L * fluid
        target = (1 - THERMIC_EFFECT_FRACTION - ADAPTIVE_THERMOGENESIS_FRACTION) * energy * (ratio - 1)

        def balance(fat: float) -> float:
            lean = invariant + hall.forbes_kg * np.log(fat / hall.baseline_fat_kg)
            return ((FAT_EE_KCAL_PER_KG_DAY + activity) * (fat - hall.baseline_fat_kg)
                    + (LEAN_EE_KCAL_PER_KG_DAY + activity) * lean + activity * accessory - target)

        fat = brentq(balance, 1e-40, hall.baseline_weight_kg + 1000.0, xtol=1e-12)
        return lift(hall, np.array([fat, glycogen, fluid, at]), invariant)

    def closure(ratio: float) -> float:
        shift = hall.weight_kg(steady_at_ratio(ratio)) - hall.baseline_weight_kg
        return float(energy * (ratio - 1) + model.lifestyle_deficit_kcal_per_day + suppression + gain * shift)

    ratio = brentq(closure, 1e-9, 2.0, xtol=1e-13)
    steady = steady_at_ratio(ratio)
    check_hall_trajectory(model, np.r_[0.0, 0.0, steady])
    return steady


def reduced_jacobian(model: IntegratedModel, steady: FloatArray, concentration: float, *, step: float = 1e-4) -> FloatArray:
    """Differentiate on the invariant leaf through an equilibrium."""
    from analysis.linearization import forbes_invariant

    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    invariant = float(forbes_invariant(hall, steady))
    return jacobian(lambda state: clamped_rates(model, lift(hall, state, invariant), concentration)[REDUCED],
                    steady[REDUCED], METABOLIC_SCALES[REDUCED], step=step,
                    lower=np.array([0.0, 0.0, -np.inf, -np.inf]))


def linear_check(model: IntegratedModel, concentration: float) -> dict:
    """Compare the frozen-concentration solution and pole with an independent integrator."""
    linear = equivalent_linear(model)
    p = linear.metabolism
    assert isinstance(p, LinearParameters)
    _, suppression, gain = linear.pd.response(concentration)
    equilibrium, pole = linear.linear_equilibrium(concentration)

    def rhs(x: FloatArray) -> FloatArray:
        return np.array([p.rate(x[0], -linear.lifestyle_deficit_kcal_per_day - suppression - gain * x[0])])

    days = np.linspace(0, -4 / pole, 65)
    initial = 2.0
    exact = equilibrium + (initial - equilibrium) * np.exp(pole * days)
    numerical = solve_ivp(lambda _, x: rhs(x), (0, days[-1]), [initial], t_eval=days, rtol=1e-11, atol=1e-13)
    return {
        "equilibrium_weight_change_kg": equilibrium, "pole_per_day": pole, "time_constant_days": -1 / pole,
        "input_gain_kg_per_kcal_day": 1 / (p.epsilon_kcal_per_kg_day + gain),
        "numeric_jacobian_per_day": float(jacobian(rhs, np.array([equilibrium]), np.array([30.0]))[0, 0]),
        "solution_max_abs_error_kg": float(np.max(np.abs(numerical.y[0] - exact))),
        "rho_kcal_kg": p.rho_kcal_per_kg, "epsilon_kcal_kg_day": p.epsilon_kcal_per_kg_day,
    }


def analyze_equilibrium(model: IntegratedModel, concentration: float) -> dict:
    """Report ambient and reduced modes, and qualify the Hill boundary derivative."""
    steady = nonlinear_equilibrium(model, concentration)
    lower = np.array([0.0, -np.inf, 0.0, -np.inf, -np.inf])
    rhs = lambda state: clamped_rates(model, state, concentration)
    ambient = jacobian(rhs, steady, METABOLIC_SCALES, lower=lower)
    reduced = reduced_jacobian(model, steady, concentration)
    fine = reduced_jacobian(model, steady, concentration, step=5e-5)
    result = {
        "concentration_input_nmol_L": concentration, "deficit_kcal_day": model.lifestyle_deficit_kcal_per_day,
        "metabolic_state": steady.tolist(), "weight_kg": float(model.metabolism.weight_kg(steady)),
        "energy_intake_kcal_day": float(model.metabolism.baseline_diet.energy_kcal_per_day
                                       + steady[-1] / ADAPTIVE_THERMOGENESIS_FRACTION),
        "residual_inf_scaled_per_day": float(np.max(np.abs(rhs(steady) / METABOLIC_SCALES))),
        "ambient_metabolic": {"jacobian": ambient.tolist(), **eigen_summary(ambient)},
        "reduced_metabolic": {"jacobian": reduced.tolist(), **eigen_summary(reduced),
                              "half_step_delta_inf": float(np.linalg.norm(reduced - fine, ord=np.inf))},
        "linear": linear_check(model, concentration),
        "pk_poles_per_day": np.diagonal(pk_jacobian(model)).tolist(),
    }
    if concentration == 0 and model.pd.effect.hill_coefficient >= 1:
        state = np.r_[0.0, 0.0, steady]
        scales = np.r_[PK_SCALES, METABOLIC_SCALES]
        block = jacobian(model.rates, state, scales, lower=np.r_[0.0, 0.0, lower])
        fine_block = jacobian(model.rates, state, scales, lower=np.r_[0.0, 0.0, lower], step=5e-5)
        result["coupled_ambient"] = {"jacobian": block.tolist(), **eigen_summary(block),
                                     "half_step_delta_inf": float(np.linalg.norm(block - fine_block, ord=np.inf))}
    elif concentration == 0:
        result["coupled_ambient"] = {"status": "The Hill slope at C=0 is unbounded for n<1."}
    return result
