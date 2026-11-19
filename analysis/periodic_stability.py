"""Pre-dose Poincaré map and Floquet multipliers of fixed-time maintenance dosing."""

import numpy as np
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.optimize import root

from analysis.linearization import (
    METABOLIC_SCALES, PK_SCALES, REDUCED, eigen_summary, forbes_invariant, jacobian, lift,
)
from analysis.stability import equivalent_linear, nonlinear_equilibrium, pk_jacobian
from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.model import IntegratedModel, simulate_integrated
from cibernetica.pk import Dose
from cibernetica.scenarios import DAYS_PER_WEEK, MAINTENANCE_DOSE_MG
from identification.objective import FloatArray

PERIOD = DAYS_PER_WEEK
JUMP = np.array([MAINTENANCE_DOSE_MG, 0.0])


def dose_jump(state: FloatArray) -> FloatArray:
    """Apply the fixed-time additive map in full or reduced coordinates."""
    after = state.copy()
    after[:2] += JUMP
    return after


def one_week(model: IntegratedModel, pre: FloatArray) -> FloatArray:
    """Map the state immediately before one dose to the next pre-dose state."""
    trace = simulate_integrated(model, [0, PERIOD], [Dose(0, MAINTENANCE_DOSE_MG)],
                                initial_state=pre, rtol=1e-11, atol=1e-13)
    return trace.states[:, -1]


def periodic_pk(model: IntegratedModel) -> FloatArray:
    """Solve the analytic fixed point of the pre-dose PK map."""
    transition = expm(PERIOD * pk_jacobian(model))
    return np.linalg.solve(np.eye(2) - transition, transition @ JUMP)


def linear_periodic(model: IntegratedModel) -> dict:
    """Compare the exact PK and scalar weight multipliers to their numerical analogues."""
    linear = equivalent_linear(model)
    pre_pk = periodic_pk(linear)
    matrix = pk_jacobian(linear)

    def gain(day: float) -> float:
        central = (expm(day * matrix) @ (pre_pk + JUMP))[1]
        return float(linear.pd.response(central * linear.concentration_per_central_mg)[2])

    p = linear.metabolism
    period_gain = quad(gain, 0, PERIOD, epsabs=1e-9)[0]
    multiplier = np.exp(-(PERIOD * p.epsilon_kcal_per_kg_day + period_gain) / p.rho_kcal_per_kg)
    zero_map = one_week(linear, np.r_[pre_pk, 0.0])
    pre = np.r_[pre_pk, zero_map[-1] / (1 - multiplier)]
    derivative = jacobian(lambda x: one_week(linear, x), pre, np.r_[PK_SCALES, 30.0])
    expected = np.r_[np.exp(PERIOD * np.diag(matrix)), multiplier]
    return {
        "pre_dose_state": pre.tolist(), "analytic_multipliers": expected.tolist(),
        "numeric": eigen_summary(derivative, discrete=True),
        "residual_inf_scaled": float(np.max(np.abs((one_week(linear, pre) - pre) / np.r_[PK_SCALES, 30]))),
        "max_multiplier_error": float(np.max(np.abs(np.sort(expected) - np.sort(np.linalg.eigvals(derivative))))),
    }


def nonlinear_periodic(model: IntegratedModel) -> dict:
    """Find the fixed point on the basal Forbes leaf and differentiate both maps."""
    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    pre_pk = periodic_pk(model)
    reduced_scales = METABOLIC_SCALES[REDUCED]
    scales = np.r_[PK_SCALES, reduced_scales]

    def to_full(state: FloatArray) -> FloatArray:
        return np.r_[state[:2], lift(hall, state[2:])]

    def reduced_map(state: FloatArray) -> FloatArray:
        result = one_week(model, to_full(state))
        return np.r_[result[:2], result[2:][REDUCED]]

    def error(q: FloatArray) -> FloatArray:
        state = np.r_[pre_pk, q * reduced_scales]
        return (reduced_map(state) - state)[2:] / reduced_scales

    guess = nonlinear_equilibrium(model, model.pd.reference_concentration_nmol_per_l)[REDUCED]
    result = root(error, guess / reduced_scales, tol=1e-10, options={"maxfev": 80})
    state = np.r_[pre_pk, result.x * reduced_scales]
    residual = float(np.max(np.abs((reduced_map(state) - state) / scales)))
    if residual >= 1e-8:
        raise RuntimeError(f"Pre-dose fixed point failed: {result.message} (scaled residual {residual:.3g}).")
    full = to_full(state)
    tangent = jacobian(reduced_map, state, scales)
    fine = jacobian(reduced_map, state, scales, step=5e-5)
    full_scales = np.r_[PK_SCALES, METABOLIC_SCALES]
    ambient = jacobian(lambda x: one_week(model, x), full, full_scales)
    jump = jacobian(dose_jump, full, full_scales)
    grid = np.linspace(0, PERIOD, 29)
    cycle = simulate_integrated(model, grid, [Dose(0, MAINTENANCE_DOSE_MG)], initial_state=full)
    return {
        "section": "pre-dose", "period_days": PERIOD, "pre_dose_state": full.tolist(),
        "root_success": bool(result.success), "root_message": str(result.message),
        "residual_inf_scaled": residual,
        "ambient_residual_inf_scaled": float(np.max(np.abs((one_week(model, full) - full) / full_scales))),
        "jump_derivative_max_error": float(np.max(np.abs(jump - np.eye(full.size)))),
        "max_forbes_drift_kg": float(np.max(np.abs(forbes_invariant(hall, cycle.states[2:])))),
        "reduced_monodromy": {"matrix": tangent.tolist(), **eigen_summary(tangent, discrete=True),
                             "half_step_delta_inf": float(np.linalg.norm(tangent - fine, ord=np.inf))},
        "ambient_monodromy": {"matrix": ambient.tolist(), **eigen_summary(ambient, discrete=True)},
        "cycle": {"days": grid.tolist(), "concentration_nmol_L": cycle.concentration_nmol_per_l.tolist(),
                  "weight_kg": cycle.weight_kg.tolist(), "intake_kcal_day": cycle.intake_kcal_per_day.tolist()},
    }
