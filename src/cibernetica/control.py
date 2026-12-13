"""Normalized controls and weekly pre-event samples for the frozen Hall plant."""

import numpy as np

from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.model import FloatArray, IntegratedModel, simulate_integrated
from cibernetica.pk import Dose
from cibernetica.scenarios import DAYS_PER_WEEK, MAINTENANCE_DOSE_MG

ACTIVE = 12
HORIZON = 48
BLOCK = 4
SCALE_KG = 2.0


def proportional(error_kg: float) -> float:
    """Respond to measured regain with a saturated dimensionless command."""
    if not np.isfinite(error_kg):
        raise ValueError("Invalid measurement.")
    return float(np.clip(0.25 * error_kg / SCALE_KG, 0, 1))


def ramp(length: int) -> FloatArray:
    """Midpoint samples of a finite linear decay."""
    if length not in (8, 12):
        raise ValueError("Unregistered ramp.")
    return np.maximum(0, 1 - (np.arange(ACTIVE) + 0.5) / length)


def propagate(model: IntegratedModel, start: FloatArray, actions: FloatArray,
              *, rtol: float = 1e-9, atol: float = 1e-11) -> FloatArray:
    """Return one column per pre-event state, including both boundaries."""
    u = np.asarray(actions, dtype=float)
    if not isinstance(model.metabolism, HallMetabolism):
        raise TypeError("Expected the nonlinear Hall model.")
    if u.ndim != 1 or not u.size or not np.all((0 <= u) & (u <= 1)):
        raise ValueError("Expected a sequence of normalized actions.")
    events = [Dose(i * DAYS_PER_WEEK, a * MAINTENANCE_DOSE_MG) for i, a in enumerate(u) if a]
    trace = simulate_integrated(model, DAYS_PER_WEEK * np.arange(u.size + 1), events,
                                initial_state=start, rtol=rtol, atol=atol)
    states = trace.states.copy()
    # The historical solver samples after jumps. Undo only the current depot jump.
    states[0, :-1] -= MAINTENANCE_DOSE_MG * u
    states[:, 0] = start
    return states


def exposure(model: IntegratedModel, states: FloatArray, actions: FloatArray) -> float:
    """Integrated concentration in nmol day/L by exact two-compartment balance."""
    if states.shape != (7, len(actions) + 1):
        raise ValueError("Inconsistent action and state dimensions.")
    eliminated = (states[:2, 0] - states[:2, -1]).sum() + MAINTENANCE_DOSE_MG * actions.sum()
    return float(eliminated * model.concentration_per_central_mg / model.pk.elimination_per_day)
