"""Nonlinear energy balance from Hall et al. (2011), Webappendix eq. 1–9."""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import NDArray

from cibernetica.metabolism import (
    ADAPTIVE_THERMOGENESIS_FRACTION,
    FAT_EE_KCAL_PER_KG_DAY,
    FAT_ENERGY_KCAL_PER_KG,
    FAT_SYNTHESIS_KCAL_PER_KG,
    FORBES_KG,
    KJ_PER_KCAL,
    LEAN_EE_KCAL_PER_KG_DAY,
    LEAN_ENERGY_KCAL_PER_KG,
    LEAN_SYNTHESIS_KCAL_PER_KG,
    THERMIC_EFFECT_FRACTION,
    LinearParameters,
    alpha_from_density,
)

GLYCOGEN_ENERGY_KCAL_PER_KG = 17600 / KJ_PER_KCAL
GLYCOGEN_WATER_KG_PER_KG = 2.7
ECF_MASS_KG_PER_L = 1.0
SODIUM_MG_PER_L = 3220.0
SODIUM_FEEDBACK_MG_PER_L_DAY = 3000.0
CARB_SODIUM_MG_PER_DAY = 4000.0
THERMOGENESIS_TIME_DAYS = 14.0


@dataclass(frozen=True)
class Diet:
    """Total intake and carbohydrate energy (kcal/day), sodium change (mg/day)."""

    energy_kcal_per_day: float
    carb_kcal_per_day: float
    sodium_change_mg_per_day: float = 0.0

    def __post_init__(self) -> None:
        values = (
            self.energy_kcal_per_day, self.carb_kcal_per_day,
            self.sodium_change_mg_per_day,
        )
        if not all(map(isfinite, values)) or not (
            0 <= self.carb_kcal_per_day <= self.energy_kcal_per_day
        ):
            raise ValueError("Diet must be finite with 0 <= carbohydrate <= total energy.")


@dataclass(frozen=True)
class HallMetabolism:
    """Baseline and dynamics of F, delta L, G, delta ECF and AT in that order."""

    baseline_weight_kg: float
    baseline_fat_kg: float
    baseline_diet: Diet
    activity_kcal_per_kg_day: float
    baseline_glycogen_kg: float = 0.5
    forbes_kg: float = FORBES_KG

    def __post_init__(self) -> None:
        values = (
            self.baseline_weight_kg, self.baseline_fat_kg,
            self.baseline_glycogen_kg, self.activity_kcal_per_kg_day, self.forbes_kg,
        )
        if not (
            all(map(isfinite, values))
            and self.baseline_fat_kg > 0
            and self.baseline_glycogen_kg > 0
            and self.forbes_kg > 0
            and self.baseline_fat_kg + (1 + GLYCOGEN_WATER_KG_PER_KG)
            * self.baseline_glycogen_kg < self.baseline_weight_kg
            and self.activity_kcal_per_kg_day >= 0
            and self.baseline_diet.carb_kcal_per_day > 0
            and self.baseline_diet.sodium_change_mg_per_day == 0
        ):
            raise ValueError("Baseline must describe a physically admissible equilibrium.")

    def initial_state(self) -> NDArray[np.float64]:
        """Return the state at baseline energy balance."""
        return np.array([self.baseline_fat_kg, 0.0, self.baseline_glycogen_kg, 0.0, 0.0])

    @classmethod
    def from_linear_coefficients(
        cls, parameters: LinearParameters, weight_kg: float, pal: float,
    ) -> "HallMetabolism":
        """Reconstruct the Hall benchmark baseline from eq. 8 and 12–13."""
        pal_factor = (1 - THERMIC_EFFECT_FRACTION) * pal - 1
        if not isfinite(pal_factor) or pal_factor <= 0:
            raise ValueError("PAL must imply positive expenditure after the thermic effect.")
        remaining_intake = 1 - THERMIC_EFFECT_FRACTION - ADAPTIVE_THERMOGENESIS_FRACTION
        alpha = alpha_from_density(parameters.rho_kcal_per_kg)
        activity = parameters.epsilon_kcal_per_kg_day * remaining_intake - (
            FAT_EE_KCAL_PER_KG_DAY + alpha * LEAN_EE_KCAL_PER_KG_DAY
        ) / (1 + alpha)
        baseline_energy = activity * weight_kg * pal / pal_factor
        return cls(
            weight_kg, FORBES_KG / alpha,
            Diet(baseline_energy, 0.5 * baseline_energy), activity,
        )

    def weight_kg(self, state: NDArray[np.float64]) -> NDArray[np.float64] | np.float64:
        """Return whole-body mass from one state or a stack with states along axis 0."""
        fat, lean_change, glycogen, fluid_change, _ = state
        return (
            self.baseline_weight_kg + (fat - self.baseline_fat_kg) + lean_change
            + (1 + GLYCOGEN_WATER_KG_PER_KG) * (glycogen - self.baseline_glycogen_kg)
            + ECF_MASS_KG_PER_L * fluid_change
        )

    def rates(
        self, state: NDArray[np.float64], diet: Diet
    ) -> tuple[NDArray[np.float64], float]:
        """Return the five state derivatives and total expenditure (kcal/day)."""
        fat, lean_change, glycogen, fluid_change, thermogenesis = state
        baseline_ei = self.baseline_diet.energy_kcal_per_day
        baseline_carb = self.baseline_diet.carb_kcal_per_day
        delta_ei = diet.energy_kcal_per_day - baseline_ei
        glycogen_flux = diet.carb_kcal_per_day - baseline_carb * (
            glycogen / self.baseline_glycogen_kg
        )**2
        fluid_rate = (
            diet.sodium_change_mg_per_day
            - SODIUM_FEEDBACK_MG_PER_L_DAY * fluid_change
            - CARB_SODIUM_MG_PER_DAY * (1 - diet.carb_kcal_per_day / baseline_carb)
        ) / SODIUM_MG_PER_L
        thermogenesis_rate = (
            ADAPTIVE_THERMOGENESIS_FRACTION * delta_ei - thermogenesis
        ) / THERMOGENESIS_TIME_DAYS

        partition_kg = self.forbes_kg * LEAN_ENERGY_KCAL_PER_KG / FAT_ENERGY_KCAL_PER_KG
        lean_fraction = partition_kg / (partition_kg + fat)
        fat_fraction = 1 - lean_fraction
        synthesis = (
            lean_fraction * LEAN_SYNTHESIS_KCAL_PER_KG / LEAN_ENERGY_KCAL_PER_KG
            + fat_fraction * FAT_SYNTHESIS_KCAL_PER_KG / FAT_ENERGY_KCAL_PER_KG
        )
        base_expenditure = (
            baseline_ei
            + FAT_EE_KCAL_PER_KG_DAY * (fat - self.baseline_fat_kg)
            + LEAN_EE_KCAL_PER_KG_DAY * lean_change
            + self.activity_kcal_per_kg_day * (self.weight_kg(state) - self.baseline_weight_kg)
            + THERMIC_EFFECT_FRACTION * delta_ei
            + thermogenesis
        )
        expenditure = (
            base_expenditure + synthesis * (diet.energy_kcal_per_day - glycogen_flux)
        ) / (1 + synthesis)
        tissue_flux = diet.energy_kcal_per_day - expenditure - glycogen_flux
        return np.array([
            fat_fraction * tissue_flux / FAT_ENERGY_KCAL_PER_KG,
            lean_fraction * tissue_flux / LEAN_ENERGY_KCAL_PER_KG,
            glycogen_flux / GLYCOGEN_ENERGY_KCAL_PER_KG,
            fluid_rate,
            thermogenesis_rate,
        ]), float(expenditure)
