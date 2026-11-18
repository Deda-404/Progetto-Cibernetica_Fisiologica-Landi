"""Tests of hybrid integration and reduction to known Hall solutions."""

from dataclasses import replace

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from cibernetica.appetite import AppetiteFeedback
from cibernetica.hall_nonlinear import Diet, GLYCOGEN_ENERGY_KCAL_PER_KG, HallMetabolism
from cibernetica.metabolism import (
    FAT_ENERGY_KCAL_PER_KG,
    LEAN_ENERGY_KCAL_PER_KG,
    IntakePhase,
    simulate_linear,
)
from cibernetica.model import IntegratedModel, simulate_integrated
from cibernetica.pk import Dose, PKParameters, simulate_pk
from cibernetica.scenarios import (
    HALL_ORIGINAL_LINEAR,
    SCENARIOS,
    STEP_1_BASELINE_WEIGHT_KG,
    exploratory_pd,
    hall_reference_models,
)


@pytest.fixture
def models() -> tuple[IntegratedModel, IntegratedModel]:
    pk = PKParameters.from_fda_reference()
    pd = exploratory_pd(pk, "PD1", hill_coefficient=2)
    baseline, _ = hall_reference_models()
    return (
        IntegratedModel(pk, pd, HALL_ORIGINAL_LINEAR, STEP_1_BASELINE_WEIGHT_KG),
        IntegratedModel(pk, pd, baseline),
    )


@pytest.mark.parametrize("index", [0, 1])
def test_drug_free_equilibrium_and_baseline_feedback(models, index: int) -> None:
    model = models[index]
    np.testing.assert_allclose(model.rates(model.initial_state()), 0, atol=1e-13)
    trajectory = simulate_integrated(model, [0, 28, 300], [])
    np.testing.assert_array_equal(trajectory.concentration_nmol_per_l, [0, 0, 0])
    np.testing.assert_array_equal(trajectory.gain_kcal_per_kg_day, [95, 95, 95])
    np.testing.assert_allclose(trajectory.weight_kg, model.baseline_weight_kg, atol=1e-10)


def test_reduces_to_drug_free_hall_linear_model_with_lifestyle(models) -> None:
    model = replace(models[0], lifestyle_deficit_kcal_per_day=500)
    times = [0, 7, 45, 200]
    actual = simulate_integrated(model, times, [])
    closed_hall = AppetiteFeedback(95).close_linear_loop(HALL_ORIGINAL_LINEAR)
    expected = simulate_linear(closed_hall, times, [IntakePhase(200, -500)])
    np.testing.assert_allclose(actual.states[2], expected, atol=2e-8)
    assert actual.expenditure_kcal_per_day is None


def test_modified_partition_preserves_drug_free_equilibrium(models) -> None:
    adjusted = replace(models[1], metabolism=hall_reference_models()[1])
    np.testing.assert_allclose(adjusted.rates(adjusted.initial_state()), 0, atol=1e-13)
    trajectory = simulate_integrated(adjusted, [0, 180], [])
    np.testing.assert_allclose(trajectory.weight_kg, adjusted.baseline_weight_kg, atol=1e-10)


def test_reduces_to_drug_free_nonlinear_hall_model_at_the_same_gain(models) -> None:
    model = replace(models[1], lifestyle_deficit_kcal_per_day=500)
    assert isinstance(model.metabolism, HallMetabolism)
    state = model.initial_state()
    state[2] -= 1.0
    state[3] -= 0.3
    weight_change = model.metabolism.weight_kg(state[2:]) - model.baseline_weight_kg
    baseline = model.metabolism.baseline_diet
    energy = baseline.energy_kcal_per_day + AppetiteFeedback(95).intake_change(weight_change, 500)
    carbohydrate = energy * baseline.carb_kcal_per_day / baseline.energy_kcal_per_day
    rates, _ = model.metabolism.rates(state[2:], Diet(energy, carbohydrate))
    np.testing.assert_allclose(model.rates(state)[2:], rates)


@pytest.mark.parametrize("index", [0, 1])
def test_dose_jumps_only_in_the_depot_even_at_the_endpoint(models, index: int) -> None:
    model = models[index]
    start = [Dose(0, 0.25)]
    before_event = simulate_integrated(model, [0, 7], start)
    after_event = simulate_integrated(model, [0, 7], [*start, Dose(7, 0.5)])
    jump = after_event.states[:, -1] - before_event.states[:, -1]
    assert jump[0] == pytest.approx(0.5)
    np.testing.assert_array_equal(jump[1:], 0)
    assert after_event.concentration_nmol_per_l[-1] == before_event.concentration_nmol_per_l[-1]
    interior = simulate_integrated(model, [np.nextafter(7.0, 0.0), 7, 8], [*start, Dose(7, 0.5)])
    assert interior.states[0, 1] - interior.states[0, 0] == pytest.approx(0.5)
    np.testing.assert_allclose(interior.states[1:, 1], interior.states[1:, 0], atol=1e-12)


def test_integrated_pk_matches_isolated_pk_and_washout_restores_gain(models) -> None:
    model = models[1]
    doses = SCENARIOS["S04"].doses
    times = np.arange(477, dtype=float)
    actual = simulate_integrated(model, times, doses)
    isolated = simulate_pk(model.pk, times, doses)
    np.testing.assert_allclose(actual.concentration_nmol_per_l, isolated.concentration_nmol_per_l, atol=1e-7)
    assert np.min(actual.concentration_nmol_per_l) >= 0
    assert actual.gain_kcal_per_kg_day[140] < 95
    assert actual.gain_kcal_per_kg_day[-1] == pytest.approx(95, abs=1e-9)
    assert actual.weight_kg[-1] > actual.weight_kg[140]


@pytest.mark.parametrize("adjusted", [False, True])
def test_nonlinear_composition_and_energy_balance(models, adjusted: bool) -> None:
    model = replace(models[1], metabolism=hall_reference_models()[int(adjusted)])
    scenario = SCENARIOS["S02"]
    trajectory = simulate_integrated(model, np.linspace(0, 476, 40), scenario.doses)
    assert np.all(trajectory.fat_kg > 0)
    assert np.all(trajectory.fat_free_kg > 0)
    assert np.all(trajectory.intake_kcal_per_day > 0)
    assert np.all(trajectory.expenditure_kcal_per_day > 0)
    np.testing.assert_allclose(trajectory.fat_kg + trajectory.fat_free_kg, trajectory.weight_kg)
    rates = np.column_stack([model.rates(state) for state in trajectory.states.T])
    accumulated = np.array([
        FAT_ENERGY_KCAL_PER_KG, LEAN_ENERGY_KCAL_PER_KG, GLYCOGEN_ENERGY_KCAL_PER_KG,
    ]) @ rates[2:5]
    np.testing.assert_allclose(
        accumulated, trajectory.intake_kcal_per_day - trajectory.expenditure_kcal_per_day,
        atol=1e-9,
    )


def test_constant_concentration_pole_and_exact_solution(models) -> None:
    model = models[0]
    concentration = model.pd.reference_concentration_nmol_per_l
    equilibrium, pole = model.linear_equilibrium(concentration)
    assert equilibrium == pytest.approx(-1300 / (19 + 49))
    assert pole == pytest.approx(-(19 + 49) / 10800)
    assert pole < 0
    amount = concentration / model.concentration_per_central_mg

    def clamped_rates(_time, state):
        return model.rates(np.r_[0, amount, state])[2:]

    times = np.linspace(0, 400, 41)
    solution = solve_ivp(clamped_rates, (0, 400), [0], t_eval=times, rtol=1e-11, atol=1e-12)
    np.testing.assert_allclose(solution.y[0], equilibrium * (1 - np.exp(pole * times)), atol=2e-9)


def test_solver_convergence(models) -> None:
    days = np.linspace(0, 240, 241)
    doses = SCENARIOS["S04"].doses
    model = models[1]
    loose = simulate_integrated(model, days, doses, rtol=1e-5, atol=1e-7)
    tight = simulate_integrated(model, days, doses, rtol=1e-11, atol=1e-13)
    np.testing.assert_allclose(loose.weight_kg, tight.weight_kg, rtol=0, atol=2e-4)
    np.testing.assert_allclose(loose.concentration_nmol_per_l, tight.concentration_nmol_per_l, rtol=0, atol=2e-5)
