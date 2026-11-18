"""Hall's linearized body-weight equation in kg, kcal and days."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp

KJ_PER_KCAL = 4.184
FORBES_KG = 10.4
FAT_ENERGY_KCAL_PER_KG = 39500 / KJ_PER_KCAL
LEAN_ENERGY_KCAL_PER_KG = 7600 / KJ_PER_KCAL
FAT_SYNTHESIS_KCAL_PER_KG = 750 / KJ_PER_KCAL
LEAN_SYNTHESIS_KCAL_PER_KG = 960 / KJ_PER_KCAL
FAT_EE_KCAL_PER_KG_DAY = 13 / KJ_PER_KCAL
LEAN_EE_KCAL_PER_KG_DAY = 92 / KJ_PER_KCAL
THERMIC_EFFECT_FRACTION = 0.10
ADAPTIVE_THERMOGENESIS_FRACTION = 0.14


def alpha_from_density(rho_kcal_per_kg: float) -> float:
    """Invert Lancet Webappendix eq. 12 for the local lean-to-fat slope."""
    remaining_intake = 1 - THERMIC_EFFECT_FRACTION - ADAPTIVE_THERMOGENESIS_FRACTION
    mean_tissue_energy = rho_kcal_per_kg * remaining_intake
    fat_total = FAT_ENERGY_KCAL_PER_KG + FAT_SYNTHESIS_KCAL_PER_KG
    lean_total = LEAN_ENERGY_KCAL_PER_KG + LEAN_SYNTHESIS_KCAL_PER_KG
    if not lean_total < mean_tissue_energy < fat_total:
        raise ValueError("Effective energy density must imply a positive finite partition slope.")
    return (fat_total - mean_tissue_energy) / (
        mean_tissue_energy - LEAN_ENERGY_KCAL_PER_KG - LEAN_SYNTHESIS_KCAL_PER_KG
    )


@dataclass(frozen=True)
class LinearParameters:
    """Effective energy density (kcal/kg) and weight response (kcal/kg/day)."""

    rho_kcal_per_kg: float
    epsilon_kcal_per_kg_day: float

    def __post_init__(self) -> None:
        for value in (self.rho_kcal_per_kg, self.epsilon_kcal_per_kg_day):
            if not isfinite(value) or value <= 0:
                raise ValueError("Both linear parameters must be finite and positive.")

    @classmethod
    def from_ajcn(cls) -> "LinearParameters":
        """Return Hall and Chow (2011), p. 67, mean coefficients."""
        return cls(9100.0, 22.0)

    @classmethod
    def from_lancet(
        cls, fat_mass_kg: float, activity_kj_per_kg_day: float, *, forbes_kg: float = FORBES_KG,
    ) -> "LinearParameters":
        """Evaluate Hall et al. (2011), Webappendix equations 12 and 13."""
        if not isfinite(fat_mass_kg) or fat_mass_kg <= 0:
            raise ValueError("Baseline fat mass must be finite and positive.")
        if not isfinite(activity_kj_per_kg_day) or activity_kj_per_kg_day < 0:
            raise ValueError("Activity coefficient must be finite and nonnegative.")
        if not isfinite(forbes_kg) or forbes_kg <= 0:
            raise ValueError("Forbes coefficient must be finite and positive.")

        alpha = forbes_kg / fat_mass_kg
        beta = ADAPTIVE_THERMOGENESIS_FRACTION + THERMIC_EFFECT_FRACTION
        rho = (
            FAT_SYNTHESIS_KCAL_PER_KG + FAT_ENERGY_KCAL_PER_KG
            + alpha * (LEAN_SYNTHESIS_KCAL_PER_KG + LEAN_ENERGY_KCAL_PER_KG)
        ) / ((1 - beta) * (1 + alpha))
        epsilon = (
            (FAT_EE_KCAL_PER_KG_DAY + alpha * LEAN_EE_KCAL_PER_KG_DAY) / (1 + alpha)
            + activity_kj_per_kg_day / KJ_PER_KCAL
        ) / (1 - beta)
        return cls(rho, epsilon)

    @property
    def time_constant_days(self) -> float:
        """Return the time constant at fixed intake."""
        return self.rho_kcal_per_kg / self.epsilon_kcal_per_kg_day

    def rate(self, weight_change_kg: float, intake_change_kcal_per_day: float) -> float:
        """Return the rate of weight change in kg/day."""
        return (
            intake_change_kcal_per_day
            - self.epsilon_kcal_per_kg_day * weight_change_kg
        ) / self.rho_kcal_per_kg

    def constant_intake_solution(
        self, elapsed_days: ArrayLike, initial_change_kg: float,
        intake_change_kcal_per_day: float,
    ) -> NDArray[np.float64]:
        """Evaluate the exact response on a single constant-intake interval."""
        time = np.asarray(elapsed_days, dtype=float)
        equilibrium_kg = intake_change_kcal_per_day / self.epsilon_kcal_per_kg_day
        fraction = -np.expm1(-time / self.time_constant_days)
        return initial_change_kg + (equilibrium_kg - initial_change_kg) * fraction


@dataclass(frozen=True)
class IntakePhase:
    """An interval ending on an absolute day, with constant change in intake."""

    end_day: float
    change_kcal_per_day: float


def simulate_linear(
    parameters: LinearParameters,
    times_days: ArrayLike,
    phases: Sequence[IntakePhase],
    *,
    initial_change_kg: float = 0.0,
) -> NDArray[np.float64]:
    """Integrate from day zero, restarting the solver at each intake step."""
    times = np.asarray(times_days, dtype=float)
    if not phases:
        raise ValueError("At least one intake phase is required.")
    ends = np.asarray([0.0, *(phase.end_day for phase in phases)])
    changes = np.asarray([phase.change_kcal_per_day for phase in phases])
    if not (
        np.isfinite(ends).all()
        and (np.diff(ends) > 0).all()
        and np.isfinite(changes).all()
        and isfinite(initial_change_kg)
    ):
        raise ValueError("Phase end days must increase from zero and inputs must be finite.")
    if (
        times.ndim != 1 or times.size == 0 or not np.isfinite(times).all()
        or (np.diff(times) <= 0).any() or times[0] < 0 or times[-1] > ends[-1]
    ):
        raise ValueError("Sample times must increase within the simulated schedule.")

    result = np.empty(times.size)
    weight_change = initial_change_kg
    for start, end, intake in zip(ends[:-1], ends[1:], changes, strict=True):
        def derivative(_time: float, state: NDArray[np.float64]) -> list[float]:
            return [parameters.rate(state[0], intake)]

        solution = solve_ivp(
            derivative, (start, end), [weight_change],
            dense_output=True, rtol=1e-10, atol=1e-11,
        )
        if not solution.success or solution.sol is None:
            raise RuntimeError(f"Weight integration failed: {solution.message}")
        sample = (times >= start) & (times <= end)
        if sample.any():
            result[sample] = solution.sol(times[sample])[0]
        weight_change = float(solution.y[0, -1])
    return result
