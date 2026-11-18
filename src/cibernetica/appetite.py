"""Proportional appetite feedback and intervention ramp from Hall (2024)."""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import ArrayLike, NDArray

from cibernetica.metabolism import LinearParameters


@dataclass(frozen=True)
class AppetiteFeedback:
    """Convert weight deviation and intervention to an intake deviation."""

    gain_kcal_per_kg_day: float

    def __post_init__(self) -> None:
        if not isfinite(self.gain_kcal_per_kg_day) or self.gain_kcal_per_kg_day < 0:
            raise ValueError("Appetite feedback gain must be finite and nonnegative.")

    def intake_change(self, weight_change_kg: float, intervention_kcal_per_day: float) -> float:
        """Evaluate delta EI = -P(t) - k * delta W."""
        return -intervention_kcal_per_day - self.gain_kcal_per_kg_day * weight_change_kg

    def close_linear_loop(self, metabolism: LinearParameters) -> LinearParameters:
        """Return the equivalent first-order system driven by minus P(t)."""
        return LinearParameters(
            metabolism.rho_kcal_per_kg,
            metabolism.epsilon_kcal_per_kg_day + self.gain_kcal_per_kg_day,
        )


@dataclass(frozen=True)
class InterventionRamp:
    """Phenomenological onset, linear escalation and constant intervention."""

    initial_kcal_per_day: float
    maximum_kcal_per_day: float
    escalation_days: float

    def __post_init__(self) -> None:
        values = (
            self.initial_kcal_per_day, self.maximum_kcal_per_day, self.escalation_days,
        )
        if not (
            all(map(isfinite, values))
            and 0 <= self.initial_kcal_per_day <= self.maximum_kcal_per_day
            and self.escalation_days > 0
        ):
            raise ValueError("Intervention must be finite, nonnegative and increasing over time.")

    def magnitude(self, time_days: ArrayLike) -> NDArray[np.float64]:
        """Evaluate P(t), using zero before intervention onset."""
        times = np.asarray(time_days, dtype=float)
        fraction = np.clip(times / self.escalation_days, 0.0, 1.0)
        return np.where(
            times < 0,
            0.0,
            self.initial_kcal_per_day
            + (self.maximum_kcal_per_day - self.initial_kcal_per_day) * fraction,
        )
