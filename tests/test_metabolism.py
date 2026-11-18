"""Verification of the linear energy balance and its numerical integration."""

import numpy as np
import pytest

from cibernetica.metabolism import IntakePhase, LinearParameters, simulate_linear


def test_ajcn_coefficients_and_time_constant() -> None:
    model = LinearParameters.from_ajcn()
    assert model.rho_kcal_per_kg == 9100
    assert model.epsilon_kcal_per_kg_day == 22
    assert model.time_constant_days == pytest.approx(413.636363636364)


def test_lancet_coefficients_with_equal_fat_and_lean_increment() -> None:
    # F0 = C gives alpha = 1. Zero activity makes the arithmetic independent.
    model = LinearParameters.from_lancet(10.4, 0.0)
    assert model.rho_kcal_per_kg * 4.184 * 0.76 == pytest.approx(24405.0)
    assert model.epsilon_kcal_per_kg_day * 4.184 * 0.76 == pytest.approx(52.5)


@pytest.mark.parametrize(("intake", "weight_change"), [(0.0, 0.0), (-220.0, -10.0)])
def test_equilibrium(intake: float, weight_change: float) -> None:
    actual = simulate_linear(
        LinearParameters.from_ajcn(), [0, 180, 360], [IntakePhase(360, intake)],
        initial_change_kg=weight_change,
    )
    np.testing.assert_array_equal(actual, [weight_change] * 3)


def test_energy_flux_integrates_to_stored_energy() -> None:
    model = LinearParameters.from_ajcn()
    times = np.linspace(0, 365, 3651)
    response = simulate_linear(model, times, [IntakePhase(365, -300)])
    flux = -300 - model.epsilon_kcal_per_kg_day * response
    np.testing.assert_allclose(
        np.trapezoid(flux, times), model.rho_kcal_per_kg * response[-1],
        rtol=1e-7,
    )


def test_restriction_and_release_match_analytic_response() -> None:
    model = LinearParameters.from_ajcn()
    times = np.array([0, 1, 179.9, 180, 180.1, 365, 900])
    actual = simulate_linear(
        model, times, [IntakePhase(180, -300), IntakePhase(900, 0)]
    )
    at_switch = (-300 / 22) * (1 - np.exp(-180 * 22 / 9100))
    expected = np.where(
        times <= 180,
        (-300 / 22) * (1 - np.exp(-times * 22 / 9100)),
        at_switch * np.exp(-(times - 180) * 22 / 9100),
    )
    np.testing.assert_allclose(actual, expected, atol=2e-8, rtol=0)
    assert 0 > actual[-1] > actual[4] > actual[3]


def test_unsampled_phase_still_changes_state() -> None:
    model = LinearParameters.from_ajcn()
    actual = simulate_linear(
        model, [200], [IntakePhase(180, -300), IntakePhase(200, 0)]
    )
    assert actual[0] < -4


@pytest.mark.parametrize(
    ("times", "phases"),
    [
        ([0, 1], []),
        ([0, 1], [IntakePhase(0, 0)]),
        ([0, 2], [IntakePhase(1, 0)]),
        ([1, 0], [IntakePhase(1, 0)]),
        ([0, np.nan], [IntakePhase(1, 0)]),
        ([0, 1], [IntakePhase(1, np.inf)]),
    ],
)
def test_invalid_schedule(times: list[float], phases: list[IntakePhase]) -> None:
    with pytest.raises(ValueError):
        simulate_linear(LinearParameters.from_ajcn(), times, phases)
