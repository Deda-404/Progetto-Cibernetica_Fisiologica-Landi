"""Check nuisance reoptimization and weak directions on controlled residuals."""

from dataclasses import asdict, replace

import numpy as np
import pytest

from analysis.identifiability import ProfileParameters, check_candidate, profiled_fit, weak_directions
from cibernetica.scenarios import HALL_BASELINE_GAIN
from identification import objective as objective_module
from identification.config import PD0_SPECS
from identification.objective import StepObjective, load_step_one


def test_baseline_gain_changes_both_step_one_arms() -> None:
    objective = StepObjective(load_step_one(), "original")
    nominal = ProfileParameters(400.0, 1300.0, gain_fraction=0.2, hill=1.2, ec50_nmol_per_l=60.0)
    lower_gain = replace(nominal, gain_scale=0.9)
    higher_gain = replace(nominal, gain_scale=1.1)
    active, placebo = objective.arm_models(lower_gain)
    assert active.pd.baseline_gain_kcal_per_kg_day == pytest.approx(0.9 * HALL_BASELINE_GAIN)
    assert placebo.pd.baseline_gain_kcal_per_kg_day == active.pd.baseline_gain_kcal_per_kg_day
    assert placebo.pd.effect == active.pd.effect
    assert active.pd.suppression_at_reference_kcal_per_day == nominal.suppression
    assert active.pd.gain_reduction_at_reference_kcal_per_kg_day > 0
    assert placebo.pd.suppression_at_reference_kcal_per_day == 0
    assert placebo.pd.gain_reduction_at_reference_kcal_per_kg_day == 0
    for low, base, high in zip(objective.predict(lower_gain), objective.predict(nominal),
                               objective.predict(higher_gain), strict=True):
        assert low[-1] < base[-1] < high[-1]


def test_placebo_cache_matches_fresh_predictions_at_changed_gain(monkeypatch: pytest.MonkeyPatch) -> None:
    targets = load_step_one()
    nominal = ProfileParameters(400.0, 1300.0)
    drug_only = replace(nominal, suppression=900.0, gain_fraction=0.2, hill=1.2, ec50_nmol_per_l=60.0)
    higher_gain = replace(drug_only, gain_scale=1.1)
    changed_deficit = replace(higher_gain, deficit=425.0)
    settings = (nominal, drug_only, higher_gain, higher_gain, changed_deficit, nominal)
    original_simulate = objective_module.simulate_integrated
    placebo_simulations = []

    def count_placebo(model, times, doses):
        if not doses:
            placebo_simulations.append(model.pd.baseline_gain_kcal_per_kg_day)
        return original_simulate(model, times, doses)

    with monkeypatch.context() as patch:
        patch.setattr(objective_module, "simulate_integrated", count_placebo)
        cached = StepObjective(targets, "original")
        predictions = [cached.predict(parameters) for parameters in settings]
    np.testing.assert_allclose(placebo_simulations, HALL_BASELINE_GAIN * np.array([1.0, 1.1, 1.1, 1.0]))
    for parameters, prediction in zip(settings, predictions, strict=True):
        uncached = StepObjective(targets, "original").predict(parameters)
        np.testing.assert_allclose(prediction, uncached, atol=1e-10, rtol=0)


def test_candidate_physical_check_uses_shared_gain_and_no_placebo_exposure() -> None:
    row = {"success": True, "parameters": asdict(ProfileParameters(400.0, 1450.0, gain_scale=0.9))}
    check_candidate(row, StepObjective(load_step_one(), "original"))
    assert row["success"]
    for arm in ("semaglutide", "placebo"):
        margins = row["physical_by_arm"][arm]
        assert margins["min_gain_kcal_kg_day"] == pytest.approx(0.9 * HALL_BASELINE_GAIN)
        assert margins["min_intake_kcal_day"] > 0
        assert margins["min_expenditure_kcal_day"] > 0
    assert row["physical_by_arm"]["placebo"]["max_concentration_nmol_L"] == 0
    assert row["physical_by_arm"]["semaglutide"]["max_concentration_nmol_L"] > 0


def test_profile_reoptimizes_remaining_parameter_with_fixed_coordinate() -> None:
    def residuals(p: ProfileParameters) -> np.ndarray:
        return np.array([(p.deficit + p.suppression - 800) / 100, (p.suppression - 600) / 200])

    result = profiled_fit(residuals, PD0_SPECS, ProfileParameters(300, 800), fixed={"suppression": 700})
    assert result["success"]
    assert result["parameters"]["deficit"] == pytest.approx(100, abs=1e-7)
    assert result["parameters"]["suppression"] == 700
    assert result["sse_pp2"] == pytest.approx(0.25)


def test_svd_recovers_an_unobservable_compensation() -> None:
    matrix = np.array([[1.0, 2.0], [2.0, 4.0], [3.0, 6.0]])
    summary = weak_directions(matrix)
    assert summary["rank"] == 1
    assert summary["condition_number"] is None
    np.testing.assert_allclose(matrix @ summary["weakest_direction_scaled"], 0, atol=1e-12)
    wide = np.array([[1.0, 2.0, -1.0], [2.0, 2.0, 0.0]])
    result = weak_directions(wide)
    assert result["rank"] == 2
    np.testing.assert_allclose(wide @ result["weakest_direction_scaled"], 0, atol=1e-12)
