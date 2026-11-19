"""Verify the M07 phase transitions, recovery metrics and benchmark alignment."""

from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pytest

from cibernetica.scenarios import MAINTENANCE_DOSE_MG, STEP_LIFESTYLE_TARGET
from simulations.weight_regain import FROZEN, follow_up, recovery_metrics, run_in, treatment_model
from validation.withdrawal_benchmark import (
    COMPARISONS, CSV_NAME, JSON_NAME, PROCESSED, compare_phase, content_sha256, curve_for,
    load_rows, run_benchmark,
)


def test_recovery_uses_three_distinct_denominators_and_first_crossing() -> None:
    result = recovery_metrics(np.array([0., 7., 14., 21.]), np.array([80., 84., 92., 91.]), 100.)
    assert result["signed_weight_change_kg"] == pytest.approx(11)
    assert result["change_pct_of_baseline"] == pytest.approx(11)
    assert result["change_pct_of_phase_start"] == pytest.approx(13.75)
    assert result["pct_of_weight_loss_recovered"] == pytest.approx(55)
    assert result["days_to_half_regain"] == pytest.approx(12.25)
    assert result["mean_weight_change_kg_per_week"] == pytest.approx(11 / 3)


@pytest.mark.parametrize(("baseline", "end", "expected"), [(100., 83., 15.), (80., 85., None)])
def test_half_regain_is_undefined_when_unreached_or_no_prior_loss(
    baseline: float, end: float, expected: float | None,
) -> None:
    result = recovery_metrics(np.array([0., 7.]), np.array([80., end]), baseline)
    assert result["days_to_half_regain"] is None
    if expected is None:
        assert result["pct_of_weight_loss_recovered"] is None
    else:
        assert result["pct_of_weight_loss_recovered"] == pytest.approx(expected)


def test_step4_arms_share_state_and_lifestyle_at_randomization() -> None:
    model = treatment_model(107.2)
    before = run_in(model, 20)
    continued = follow_up(model, before, 48, continue_drug=True)
    stopped = follow_up(model, before, 48)
    np.testing.assert_array_equal(stopped.states[:, 0], before.states[:, -1])
    np.testing.assert_array_equal(continued.states[1:, 0], stopped.states[1:, 0])
    assert continued.states[0, 0] - stopped.states[0, 0] == pytest.approx(MAINTENANCE_DOSE_MG)
    assert continued.intake_kcal_per_day[0] == pytest.approx(stopped.intake_kcal_per_day[0])
    assert stopped.concentration_nmol_per_l[49] < 0.01 * stopped.concentration_nmol_per_l[0]
    assert stopped.gain_kcal_per_kg_day[-1] == pytest.approx(model.pd.baseline_gain_kcal_per_kg_day)
    assert stopped.weight_kg[-1] > stopped.weight_kg[0] > continued.weight_kg[-1]


def test_extension_stops_both_inputs_without_resetting_thermogenesis() -> None:
    model = treatment_model(105.6)
    before = run_in(model, 68)
    stopped = follow_up(replace(model, lifestyle_deficit_kcal_per_day=0), before, 52)
    np.testing.assert_array_equal(stopped.states[:, 0], before.states[:, -1])
    assert stopped.days[-1] == 52 * 7
    assert stopped.intake_kcal_per_day[0] - before.intake_kcal_per_day[-1] == pytest.approx(
        STEP_LIFESTYLE_TARGET,
    )
    assert stopped.concentration_nmol_per_l[0] == before.concentration_nmol_per_l[-1]
    assert stopped.fat_kg[-1] > stopped.fat_kg[0]
    assert stopped.fat_free_kg[-1] > stopped.fat_free_kg[0]


def test_benchmark_excludes_anchor_and_preserves_week_zero_denominator() -> None:
    comparison = COMPARISONS["S07-B"]
    observations = [
        {"week": str(week), "n": "30", "value": str(value), "reading_uncertainty_pp": "0.2",
         "source": "Synthetic", "doi": "synthetic"}
        for week, value in [(20, -10), (24, -8), (68, -4)]
    ]
    days = np.array([0., 140., 168., 476.])
    weights = np.array([100., 92., 93., 95.])
    metrics, residuals = compare_phase(comparison, observations, days, weights)

    assert metrics["anchor_residual_pp"] == pytest.approx(2)
    assert metrics["n_scored_visits"] == 2
    assert metrics["from_week_zero"]["rmse_pp"] == pytest.approx(1)
    assert metrics["change_since_anchor_in_pp_of_baseline"]["rmse_pp"] == pytest.approx(np.sqrt(5))
    assert metrics["observed_group_loss_recovered_pct"] == pytest.approx(60)
    assert metrics["observed_group_days_to_half_regain_interpolated"] == pytest.approx(37 * 7)
    assert residuals[-1]["observed_change_since_anchor_pp_of_baseline"] == pytest.approx(6)
    with pytest.raises(ValueError, match="span"):
        compare_phase(comparison, observations, days[:-1], weights[:-1])


def test_benchmark_uses_frozen_primary_and_separates_published_endpoints(tmp_path: Path) -> None:
    expected_hashes = {name: content_sha256(FROZEN / name) for name in (CSV_NAME, JSON_NAME)}
    run_benchmark(FROZEN, tmp_path)
    output = json.loads((tmp_path / "metrics" / "weight_regain.json").read_text(encoding="utf-8"))
    assert output["frozen_sha256_lf"] == expected_hashes
    assert {name: content_sha256(FROZEN / name) for name in expected_hashes} == expected_hashes
    assert len(output["S07-D"]) == 8
    assert all(set(variant) == set(COMPARISONS) for variant in output["S07-D"].values())
    for name, expected in {"S07-A": 7, "S07-B": 7, "S07-C": 4}.items():
        assert output["clinical_benchmark"][name]["n_scored_visits"] == expected
    step4_rows = output["clinical_benchmark"]["S07-B"]["published_endpoints"]
    policy = next(row for row in step4_rows
                  if row["series"] == "treatment_policy" and row["unit"] == "percent" and row["reference_week"] == 20)
    assert policy["observed"] == pytest.approx(6.9)
    assert policy["predicted"] == output["primary"]["S07-B"]["change_pct_of_phase_start"]
    extension_rows = output["clinical_benchmark"]["S07-C"]["published_endpoints"]
    regain = {row["unit"]: row for row in extension_rows if row["series"] == "observed_phase_change"}
    assert regain["kg"]["observed"] == pytest.approx(12)
    assert regain["percent"]["reference_week"] == 68
    assert regain["percentage_points"]["reference_week"] == 0
    assert regain["percentage_points"]["observed"] == pytest.approx(11.6)
    assert (tmp_path / "figures" / "weight_regain.png").stat().st_size > 0


def test_step1_sources_are_kept_separate_for_future_calibration() -> None:
    data = load_rows(PROCESSED / "step_1.csv")
    on_treatment = [row for row in data if row["series"] == "observed_on_treatment" and row["arm"] == "semaglutide"]
    in_trial = curve_for(data, "semaglutide")
    assert len(on_treatment) == len(in_trial) == 12
    assert on_treatment[-1]["n"] == "1059"
    assert in_trial[-1]["n"] == "1212"
