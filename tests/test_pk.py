"""Check the PK jump law, mass balance, numerical integration and washout."""

import numpy as np
import pytest

from cibernetica.pk import Dose, PKParameters, analytic_pk, simulate_pk


def test_fda_reference_units_and_terminal_half_life() -> None:
    parameters = PKParameters.from_fda_reference()
    assert parameters.absorption_per_day == pytest.approx(0.7944)
    assert parameters.apparent_clearance_l_per_day == pytest.approx(1.0968)
    assert parameters.apparent_volume_l == pytest.approx(10.6)
    assert parameters.elimination_half_life_days == pytest.approx(6.70, abs=0.01)


def test_zero_dose_and_zero_horizon() -> None:
    parameters = PKParameters.from_fda_reference()
    no_dose = simulate_pk(parameters, [0, 5, 100], [])
    np.testing.assert_array_equal(no_dose.concentration_mg_per_l, [0, 0, 0])
    at_first_dose = simulate_pk(parameters, [0], [Dose(0, 2.4), Dose(7, 2.4)])
    assert at_first_dose.depot_mg[0] == 2.4
    assert at_first_dose.concentration_mg_per_l[0] == 0


def test_dose_changes_only_depot_including_duplicates_and_final_time() -> None:
    parameters = PKParameters.from_fda_reference()
    at_day_7 = simulate_pk(parameters, [7], [Dose(0, 0.25)])
    with_doses = simulate_pk(
        parameters, [7], [Dose(8, 10), Dose(7, 0.25), Dose(0, 0.25), Dose(7, 0.5)],
    )
    assert with_doses.concentration_mg_per_l[0] == at_day_7.concentration_mg_per_l[0]
    assert with_doses.depot_mg[0] - at_day_7.depot_mg[0] == pytest.approx(0.75)


@pytest.mark.parametrize(("ka", "ke"), [(0.8, 0.1), (0.1, 0.1), (0.1, 0.8), (0.1000001, 0.1)])
def test_analytic_superposition_matches_numerical(ka: float, ke: float) -> None:
    parameters = PKParameters(ka, 10.0 * ke, 10.0)
    times = np.unique(np.r_[np.linspace(0, 140, 601), 7.3, 21.0])
    doses = [Dose(21.0, 2.4), Dose(0.0, 0.25), Dose(7.3, 1.0), Dose(7.3, 0.5)]
    exact = analytic_pk(parameters, times, doses)
    numerical = simulate_pk(parameters, times, doses)
    np.testing.assert_allclose(numerical.depot_mg, exact.depot_mg, atol=3e-10, rtol=0)
    np.testing.assert_allclose(numerical.central_scaled_mg, exact.central_scaled_mg, atol=3e-10, rtol=0)
    assert np.min(numerical.concentration_mg_per_l) >= 0


def test_single_dose_matches_bateman_formula_and_mass_balance() -> None:
    parameters = PKParameters.from_fda_reference()
    times = np.linspace(0, 120, 24001)
    dose = 2.4
    numerical = simulate_pk(parameters, times, [Dose(0, dose)])
    ka = parameters.absorption_per_day
    ke = parameters.elimination_per_day
    expected_amount = dose * ka / (ka - ke) * (np.exp(-ke * times[800]) - np.exp(-ka * times[800]))
    assert numerical.central_scaled_mg[800] == pytest.approx(expected_amount, abs=3e-10)
    auc = np.trapezoid(numerical.concentration_mg_per_l, times)
    remaining = numerical.depot_mg[-1] + numerical.central_scaled_mg[-1]
    assert remaining + parameters.apparent_clearance_l_per_day * auc == pytest.approx(dose, rel=3e-7)


def test_single_dose_peaks_at_expected_time() -> None:
    parameters = PKParameters.from_fda_reference()
    ka = parameters.absorption_per_day
    ke = parameters.elimination_per_day
    expected_peak = np.log(ka / ke) / (ka - ke)
    doses = [Dose(0, 2.4)]
    points = [expected_peak - 0.1, expected_peak, expected_peak + 0.1]
    before, peak, after = simulate_pk(parameters, points, doses).concentration_mg_per_l
    assert peak > max(before, after)


def test_weekly_accumulation_converges_to_periodic_average() -> None:
    parameters = PKParameters.from_fda_reference()
    dose = 2.4
    times = np.linspace(0, 280, 28001)
    result = simulate_pk(parameters, times, [Dose(7 * week, dose) for week in range(40)])
    concentration = result.concentration_mg_per_l
    assert 0 < concentration[700] < concentration[1400] < concentration[-1]
    final_week = times >= 273
    mean = np.trapezoid(concentration[final_week], times[final_week]) / 7
    assert mean == pytest.approx(dose / (7 * parameters.apparent_clearance_l_per_day), rel=1e-6)


def test_treatment_pauses_preserve_absorption_and_terminal_elimination() -> None:
    parameters = PKParameters.from_fda_reference()
    half_life = parameters.elimination_half_life_days
    times = [14, 15, 21, 42, 42 + half_life]
    doses = [Dose(0, 0.5), Dose(7, 1), Dose(14, 2.4)]
    trajectory = simulate_pk(parameters, times, doses)
    concentration = trajectory.concentration_mg_per_l
    continued = simulate_pk(parameters, times, [*doses, Dose(21, 2.4)])
    assert concentration[1] > concentration[0]
    assert trajectory.depot_mg[2] < trajectory.depot_mg[1]
    assert concentration[2] == pytest.approx(continued.concentration_mg_per_l[2], abs=1e-12)
    assert concentration[3] < continued.concentration_mg_per_l[3]
    assert concentration[-1] / concentration[-2] == pytest.approx(0.5, rel=1e-6)


@pytest.mark.parametrize("days", [[], [-1], [7, 7], [7, 5], [np.nan]])
def test_invalid_sample_days_rejected(days: list[float]) -> None:
    with pytest.raises(ValueError):
        simulate_pk(PKParameters.from_fda_reference(), days, [])


@pytest.mark.parametrize(("day", "dose"), [(-1, 0.5), (0, -0.5), (0, 0), (np.inf, 1)])
def test_invalid_doses_rejected(day: float, dose: float) -> None:
    with pytest.raises(ValueError):
        Dose(day, dose)


@pytest.mark.parametrize("values", [(0.0, 1, 1), (1, -1, 1), (1, 1, 0), (1, 1, np.nan)])
def test_invalid_parameters_rejected(values: tuple[float, float, float]) -> None:
    with pytest.raises(ValueError):
        PKParameters(*values)
