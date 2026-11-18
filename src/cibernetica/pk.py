"""Subcutaneous semaglutide PK with first-order absorption and elimination."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from math import isfinite, log

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.integrate import solve_ivp

HOURS_PER_DAY = 24
SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL = 4113.6


@dataclass(frozen=True)
class PKParameters:
    """Absorption per day, apparent clearance in L/day and apparent volume in L."""

    absorption_per_day: float
    apparent_clearance_l_per_day: float
    apparent_volume_l: float

    def __post_init__(self) -> None:
        values = (
            self.absorption_per_day, self.apparent_clearance_l_per_day,
            self.apparent_volume_l,
        )
        if not all(isfinite(value) and value > 0 for value in values):
            raise ValueError("PK parameters must be finite and positive.")
        if not isfinite(self.elimination_per_day) or self.elimination_per_day <= 0:
            raise ValueError("PK parameters and elimination rate must be finite and positive.")

    @classmethod
    def from_fda_reference(cls) -> "PKParameters":
        """Typical reference profile in FDA review 5098541, Table 4.1.4."""
        return cls(0.0331 * HOURS_PER_DAY, 0.0457 * HOURS_PER_DAY, 10.6)

    @property
    def elimination_per_day(self) -> float:
        """Return the systemic rate constant (CL/F)/(V/F)."""
        return self.apparent_clearance_l_per_day / self.apparent_volume_l

    @property
    def elimination_half_life_days(self) -> float:
        """Return the elimination half-life, which is terminal when ka > ke."""
        return log(2) / self.elimination_per_day

    def rates(self, amounts_mg: NDArray[np.float64]) -> NDArray[np.float64]:
        """Return derivatives of the dose-scaled depot and central amounts."""
        depot, central = amounts_mg
        absorption = self.absorption_per_day * depot
        return np.array([-absorption, absorption - self.elimination_per_day * central])


@dataclass(frozen=True)
class Dose:
    """An injection time in days and a strictly positive dose in mg."""

    day: float
    amount_mg: float

    def __post_init__(self) -> None:
        if not isfinite(self.day) or self.day < 0:
            raise ValueError("Injection day must be finite and nonnegative.")
        if not isfinite(self.amount_mg) or self.amount_mg <= 0:
            raise ValueError("Injection amount must be finite and positive.")


@dataclass(frozen=True)
class PKTrajectory:
    """States and plasma concentration sampled at the requested times."""

    times_days: NDArray[np.float64]
    depot_mg: NDArray[np.float64]
    central_scaled_mg: NDArray[np.float64]
    concentration_mg_per_l: NDArray[np.float64]

    @property
    def concentration_nmol_per_l(self) -> NDArray[np.float64]:
        """Convert measured mass concentration to molar concentration."""
        return self.concentration_mg_per_l * (1e6 / SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL)


def _sample_days(times_days: ArrayLike) -> NDArray[np.float64]:
    times = np.asarray(times_days, dtype=float)
    if (
        times.ndim != 1 or times.size == 0 or not np.isfinite(times).all()
        or times[0] < 0 or (np.diff(times) <= 0).any()
    ):
        raise ValueError("Sample days must be finite, nonnegative and strictly increasing.")
    return times


def _integrate_dose_events(
    parameters: PKParameters, times: NDArray[np.float64], doses: Sequence[Dose],
    initial_state: NDArray[np.float64],
    rates: Callable[[NDArray[np.float64]], NDArray[np.float64]],
    *, rtol: float = 1e-10, atol: float = 1e-13,
) -> NDArray[np.float64]:
    """Integrate between injections, applying each jump to the depot at index zero."""
    horizon = float(times[-1])
    events = {0.0: 0.0, horizon: 0.0}
    for dose in doses:
        if dose.day <= horizon:
            events[dose.day] = events.get(dose.day, 0.0) + dose.amount_mg

    boundaries = sorted(events)
    state = initial_state.copy()
    samples = np.empty((state.size, times.size))

    def derivative(_time: float, values: NDArray[np.float64]) -> NDArray[np.float64]:
        return rates(values)

    for start, end in zip(boundaries[:-1], boundaries[1:], strict=True):
        state[0] += events[start]
        solution = solve_ivp(
            derivative, (start, end), state, method="DOP853", dense_output=True,
            rtol=rtol, atol=atol,
            max_step=1 / max(parameters.absorption_per_day, parameters.elimination_per_day),
        )
        if not solution.success or solution.sol is None:
            raise RuntimeError(f"PK integration failed: {solution.message}")
        first, last = np.searchsorted(times, [start, end])
        if first < last:
            samples[:, first:last] = solution.sol(times[first:last])
        state = solution.y[:, -1].copy()
    state[0] += events[horizon]
    samples[:, -1] = state
    return samples


def simulate_pk(
    parameters: PKParameters, times_days: ArrayLike, doses: Sequence[Dose],
) -> PKTrajectory:
    """Integrate drug-free initial states, with post-dose values at event times."""
    times = _sample_days(times_days)
    amounts = _integrate_dose_events(parameters, times, doses, np.zeros(2), parameters.rates)
    return PKTrajectory(times, amounts[0], amounts[1], amounts[1] / parameters.apparent_volume_l)


def analytic_pk(
    parameters: PKParameters, times_days: ArrayLike, doses: Sequence[Dose],
) -> PKTrajectory:
    """Evaluate the single-dose Bateman response and add shifted copies."""
    times = _sample_days(times_days)
    depot = np.zeros(times.size)
    central = np.zeros(times.size)
    ka = parameters.absorption_per_day
    ke = parameters.elimination_per_day
    gap = abs(ka - ke)
    for dose in doses:
        first = np.searchsorted(times, dose.day)
        elapsed = times[first:] - dose.day
        depot[first:] += dose.amount_mg * np.exp(-ka * elapsed)
        if gap == 0:
            transfer = elapsed
        else:
            transfer = -np.expm1(-gap * elapsed) / gap
        central[first:] += dose.amount_mg * ka * np.exp(-min(ka, ke) * elapsed) * transfer
    return PKTrajectory(times, depot, central, central / parameters.apparent_volume_l)
