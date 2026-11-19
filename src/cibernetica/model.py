"""Hybrid closed-loop PK/PD with linear or nonlinear Hall metabolism."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import ArrayLike, NDArray

from cibernetica.hall_nonlinear import Diet, HallMetabolism
from cibernetica.metabolism import LinearParameters
from cibernetica.pd import AppetitePD
from cibernetica.pk import (
    Dose,
    PKParameters,
    SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL,
    _integrate_dose_events,
    _sample_days,
)

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class IntegratedModel:
    """Couple the PK, PD and metabolic states under a constant lifestyle input."""

    pk: PKParameters
    pd: AppetitePD
    metabolism: LinearParameters | HallMetabolism
    linear_baseline_weight_kg: float | None = None
    lifestyle_deficit_kcal_per_day: float = 0.0

    def __post_init__(self) -> None:
        lifestyle = self.lifestyle_deficit_kcal_per_day
        if not isfinite(lifestyle) or lifestyle < 0:
            raise ValueError("Lifestyle deficit must be finite and nonnegative.")
        if isinstance(self.metabolism, LinearParameters):
            weight = self.linear_baseline_weight_kg
            if weight is None or not isfinite(weight) or weight <= 0:
                raise ValueError("Linear metabolism requires a positive baseline weight.")
        elif self.linear_baseline_weight_kg is not None:
            raise ValueError("Nonlinear metabolism carries its own baseline weight.")

    @property
    def baseline_weight_kg(self) -> float:
        """Return the weight at the drug-free, lifestyle-free equilibrium."""
        if isinstance(self.metabolism, HallMetabolism):
            return self.metabolism.baseline_weight_kg
        assert self.linear_baseline_weight_kg is not None
        return self.linear_baseline_weight_kg

    def initial_state(self) -> FloatArray:
        """Return (depot, central, metabolic states) before the first dose."""
        if isinstance(self.metabolism, HallMetabolism):
            return np.r_[0.0, 0.0, self.metabolism.initial_state()]
        return np.zeros(3)

    @property
    def concentration_per_central_mg(self) -> float:
        """Return the conversion factor from central dose-equivalent mg to nmol/L."""
        return 1e6 / (self.pk.apparent_volume_l * SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL)

    def _diet(self, intake_change: float) -> Diet:
        assert isinstance(self.metabolism, HallMetabolism)
        baseline = self.metabolism.baseline_diet
        intake = baseline.energy_kcal_per_day + intake_change
        return Diet(intake, baseline.carb_kcal_per_day * intake / baseline.energy_kcal_per_day)

    def rates(self, state: FloatArray) -> FloatArray:
        """Evaluate derivatives between injection events."""
        metabolic = state[2:]
        concentration = state[1] * self.concentration_per_central_mg
        _, suppression, gain = self.pd.response(concentration)
        if isinstance(self.metabolism, HallMetabolism):
            weight_change = self.metabolism.weight_kg(metabolic) - self.baseline_weight_kg
        else:
            weight_change = metabolic[0]
        intake_change = -self.lifestyle_deficit_kcal_per_day - suppression - gain * weight_change
        if isinstance(self.metabolism, HallMetabolism):
            metabolic_rates, _ = self.metabolism.rates(metabolic, self._diet(float(intake_change)))
        else:
            metabolic_rates = np.array([self.metabolism.rate(weight_change, intake_change)])
        return np.r_[self.pk.rates(state[:2]), metabolic_rates]

    def linear_equilibrium(self, concentration_nmol_per_l: float) -> tuple[float, float]:
        """Return equilibrium weight change and stable pole for externally clamped C."""
        if not isinstance(self.metabolism, LinearParameters):
            raise TypeError("Closed-form eligibility is limited to linear metabolism.")
        _, suppression, gain = self.pd.response(concentration_nmol_per_l)
        slope = self.metabolism.epsilon_kcal_per_kg_day + gain
        offset = self.lifestyle_deficit_kcal_per_day + suppression
        return float(-offset / slope), float(-slope / self.metabolism.rho_kcal_per_kg)


@dataclass(frozen=True)
class IntegratedTrajectory:
    """Sampled states and outputs. Absolute energy rates require nonlinear metabolism."""

    days: FloatArray
    states: FloatArray
    concentration_nmol_per_l: FloatArray
    normalized_effect: FloatArray
    gain_kcal_per_kg_day: FloatArray
    suppression_kcal_per_day: FloatArray
    intake_change_kcal_per_day: FloatArray
    weight_kg: FloatArray
    intake_kcal_per_day: FloatArray | None = None
    expenditure_kcal_per_day: FloatArray | None = None
    fat_kg: FloatArray | None = None
    fat_free_kg: FloatArray | None = None


def simulate_integrated(
    model: IntegratedModel, times_days: ArrayLike, doses: Sequence[Dose],
    *, initial_state: ArrayLike | None = None, rtol: float = 1e-9, atol: float = 1e-11,
) -> IntegratedTrajectory:
    """Evaluate a phase with local times and doses and an optional carried state."""
    if not all(isfinite(value) and value > 0 for value in (rtol, atol)):
        raise ValueError("Solver tolerances must be finite and positive.")
    days = _sample_days(times_days)
    expected = model.initial_state()
    start = expected if initial_state is None else np.asarray(initial_state, dtype=float)
    if start.shape != expected.shape or not np.isfinite(start).all() or (start[:2] < 0).any():
        raise ValueError("Initial state must match the model and have nonnegative PK amounts.")
    states = _integrate_dose_events(
        model.pk, days, doses, start, model.rates, rtol=rtol, atol=atol,
    )
    if not np.isfinite(states).all() or (states[:2] < 0).any():
        raise ValueError("The trajectory is outside the physical PK domain.")
    concentration = states[1] * model.concentration_per_central_mg
    effect, suppression, gain = model.pd.response(concentration)
    metabolic = states[2:]
    if isinstance(model.metabolism, HallMetabolism):
        weight = model.metabolism.weight_kg(metabolic)
        fat = metabolic[0]
        fat_free = weight - fat
        if (fat <= 0).any() or (fat_free <= 0).any() or (metabolic[2] < 0).any():
            raise ValueError("Body composition is outside the physical domain.")
    else:
        weight = model.baseline_weight_kg + metabolic[0]
    if (weight <= 0).any():
        raise ValueError("Body weight is outside the physical domain.")
    intake_change = (
        -model.lifestyle_deficit_kcal_per_day - suppression - gain * (weight - model.baseline_weight_kg)
    )
    shared = (days, states, concentration, effect, gain, suppression, intake_change, weight)
    if isinstance(model.metabolism, HallMetabolism):
        diets = [model._diet(change) for change in intake_change]
        expenditure = np.array([
            model.metabolism.rates(state, diet)[1]
            for state, diet in zip(metabolic.T, diets, strict=True)
        ])
        if not np.isfinite(expenditure).all() or (expenditure <= 0).any():
            raise ValueError("Energy expenditure is outside the physical domain.")
        intake = model.metabolism.baseline_diet.energy_kcal_per_day + intake_change
        return IntegratedTrajectory(*shared, intake, expenditure, fat, fat_free)
    return IntegratedTrajectory(*shared)
