"""Physical state checks, Forbes coordinates and scaled finite differences."""

from collections.abc import Callable

import numpy as np

from cibernetica.hall_nonlinear import GLYCOGEN_WATER_KG_PER_KG, HallMetabolism
from cibernetica.model import IntegratedModel
from identification.objective import FloatArray

METABOLIC_SCALES = np.array([50.0, 20.0, 0.5, 1.0, 200.0])
PK_SCALES = np.array([2.4, 5.0])
REDUCED = np.array([0, 2, 3, 4])


def jacobian(
    function: Callable[[FloatArray], FloatArray], point: FloatArray, scales: FloatArray, *,
    step: float = 1e-4, lower: FloatArray | None = None,
) -> FloatArray:
    """Differentiate with central or second-order forward stencils at lower bounds."""
    base = function(point)
    matrix = np.empty((base.size, point.size))
    for i, h in enumerate(step * scales):
        direction = np.zeros_like(point)
        direction[i] = h
        if lower is not None and point[i] - h < lower[i]:
            matrix[:, i] = (-3 * base + 4 * function(point + direction) - function(point + 2 * direction)) / (2 * h)
        else:
            matrix[:, i] = (function(point + direction) - function(point - direction)) / (2 * h)
    return matrix


def forbes_invariant(hall: HallMetabolism, metabolic: FloatArray) -> FloatArray:
    """Return the invariant relative to the baseline initialization."""
    return metabolic[1] - hall.forbes_kg * np.log(metabolic[0] / hall.baseline_fat_kg)


def lift(hall: HallMetabolism, reduced: FloatArray, invariant: float = 0.0) -> FloatArray:
    """Recover structural lean change from the reduced state and a Forbes leaf."""
    fat, glycogen, fluid, at = reduced
    if fat <= 0:
        raise ValueError("The Forbes chart requires positive fat mass.")
    lean = invariant + hall.forbes_kg * np.log(fat / hall.baseline_fat_kg)
    return np.array([fat, lean, glycogen, fluid, at])


def check_hall_trajectory(model: IntegratedModel, states: FloatArray) -> None:
    """Reject nonphysical samples without imposing bounds on signed state offsets."""
    hall = model.metabolism
    if not isinstance(hall, HallMetabolism):
        raise TypeError("Hall state checks require the nonlinear branch.")
    metabolic = states[2:]
    fat, lean, glycogen, _, _ = metabolic
    # The remaining reference mass includes baseline fluid, which is not an absolute ECF state.
    lean_reference = (hall.baseline_weight_kg - hall.baseline_fat_kg
                      - (1 + GLYCOGEN_WATER_KG_PER_KG) * hall.baseline_glycogen_kg)
    weight = hall.weight_kg(metabolic)
    if (not np.isfinite(states).all() or np.any(states[:2] < 0) or np.any(fat <= 0)
            or np.any(glycogen < 0) or np.any(weight <= fat) or np.any(lean_reference + lean <= 0)):
        raise ValueError("Trajectory is outside the physical domain of the Hall state.")


def eigen_summary(matrix: FloatArray, *, discrete: bool = False) -> dict:
    """Serialize eigenvalues, right eigenvectors and stable modal time scales."""
    values, vectors = np.linalg.eig(matrix)
    order = np.argsort(-np.abs(values) if discrete else -values.real, kind="stable")
    modes = []
    for i in order:
        value = values[i]
        rate = np.log(abs(value)) / 7 if discrete and abs(value) > 0 else value.real
        time_days = float(-1 / rate) if rate < -1e-9 else None
        modes.append({"real": float(value.real), "imag": float(value.imag), "time_days": time_days,
                      "right_eigenvector_real": vectors[:, i].real.tolist(),
                      "right_eigenvector_imag": vectors[:, i].imag.tolist()})
    summary = {"modes": modes}
    if discrete:
        summary["spectral_radius"] = float(np.max(np.abs(values)))
    else:
        summary["spectral_abscissa_per_day"] = float(np.max(values.real))
    return summary
