"""Concentration-dependent appetite hypotheses with reference-exposure scaling."""

from dataclasses import dataclass, field
from math import isfinite

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import expit

EffectValue = NDArray[np.float64] | np.float64


@dataclass(frozen=True)
class NormalizedEffect:
    """Hill response in [0, 1], equivalent to normalized Emax when n=1."""

    ec50_nmol_per_l: float
    hill_coefficient: float = 1.0

    def __post_init__(self) -> None:
        if not all(
            isfinite(value) and value > 0
            for value in (self.ec50_nmol_per_l, self.hill_coefficient)
        ):
            raise ValueError("EC50 and Hill coefficient must be finite and positive.")

    def evaluate(self, concentration_nmol_per_l: ArrayLike) -> EffectValue:
        """Evaluate the curve without raising concentrations to large powers."""
        concentration = np.asarray(concentration_nmol_per_l, dtype=float)
        if not np.isfinite(concentration).all() or (concentration < 0).any():
            raise ValueError("Concentrations must be finite and nonnegative.")
        with np.errstate(divide="ignore", over="ignore"):
            return expit(
                self.hill_coefficient * (np.log(concentration) - np.log(self.ec50_nmol_per_l))
            )


@dataclass(frozen=True)
class AppetitePD:
    """Scale drug suppression and feedback reduction at a stated concentration."""

    effect: NormalizedEffect
    reference_concentration_nmol_per_l: float
    suppression_at_reference_kcal_per_day: float
    baseline_gain_kcal_per_kg_day: float
    gain_reduction_at_reference_kcal_per_kg_day: float = 0.0
    _reference_fraction: float = field(init=False, repr=False)

    def __post_init__(self) -> None:
        values = (
            self.reference_concentration_nmol_per_l, self.suppression_at_reference_kcal_per_day,
            self.baseline_gain_kcal_per_kg_day, self.gain_reduction_at_reference_kcal_per_kg_day,
        )
        if not all(isfinite(value) and value >= 0 for value in values) or values[0] == 0:
            raise ValueError("Reference concentration must be positive and amplitudes nonnegative.")
        fraction = float(self.effect.evaluate(self.reference_concentration_nmol_per_l))
        if fraction == 0:
            raise ValueError("Reference effect must be numerically greater than zero.")
        if not isfinite(self.suppression_at_reference_kcal_per_day / fraction):
            raise ValueError("The suppression asymptote must be finite.")
        if self.gain_reduction_at_reference_kcal_per_kg_day / fraction > self.baseline_gain_kcal_per_kg_day:
            raise ValueError("The reference gain reduction would make feedback negative at high exposures.")
        object.__setattr__(self, "_reference_fraction", fraction)

    @property
    def suppression_asymptote_kcal_per_day(self) -> float:
        """Return P at infinite concentration, distinct from P at reference."""
        return self.suppression_at_reference_kcal_per_day / self._reference_fraction

    @property
    def gain_reduction_asymptote_kcal_per_kg_day(self) -> float:
        """Return the limiting reduction of the baseline feedback gain."""
        return self.gain_reduction_at_reference_kcal_per_kg_day / self._reference_fraction

    def response(self, concentration_nmol_per_l: ArrayLike) -> tuple[EffectValue, EffectValue, EffectValue]:
        """Return normalized effect, intake suppression and remaining feedback gain."""
        effect = self.effect.evaluate(concentration_nmol_per_l)
        suppression = self.suppression_asymptote_kcal_per_day * effect
        gain = self.baseline_gain_kcal_per_kg_day - self.gain_reduction_asymptote_kcal_per_kg_day * effect
        return effect, suppression, gain
