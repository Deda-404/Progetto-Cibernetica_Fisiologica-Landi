"""Regression tests for the literature-based M12 calculations."""

import pytest

from scripts.m12_analysis import DATA, csv_rows, risk_difference, summarize_events, wilson


def test_step1_risk_difference_uses_people_not_episodes() -> None:
    nausea = summarize_events()["STEP 1"]["nausea"]
    assert nausea["active_episodes"] == 1068
    assert nausea["difference_pp"] == pytest.approx(26.7761, abs=0.0001)
    assert nausea["ci95_pp"] == pytest.approx([22.6898, 30.6071], abs=0.0001)


def test_step4_keeps_randomized_period_and_comparator() -> None:
    step4 = summarize_events()["STEP 4"]
    gi = step4["all_gi"]
    assert (gi["active_total"], gi["control_total"]) == (535, 268)
    assert gi["difference_pp"] == pytest.approx(100 * (224 / 535 - 70 / 268))
    assert gi["window"] == "randomized_on_treatment_49d"
    discontinuation = step4["discontinuation_any"]
    assert discontinuation["window"] == "randomized_end_of_treatment_form"
    assert discontinuation["active_rate_100py"] is None


def test_sparse_outcomes_preserve_uncertainty() -> None:
    event = risk_difference(0, 535, 0, 268)
    assert event["difference_pp"] == 0
    assert event["ci95_pp"][0] < 0 < event["ci95_pp"][1]
    with pytest.raises(ValueError):
        wilson(11, 10)


def test_extension_keeps_marker_specific_denominators() -> None:
    rows = csv_rows(DATA / "m12_extension_markers.csv")
    indexed = {(row["marker"], row["arm"], row["week"]): row for row in rows}
    assert len(indexed) == len(rows) == 18
    assert indexed["systolic_bp", "former_semaglutide", "120"]["n"] == "197"
    assert indexed["hba1c", "former_semaglutide", "120"]["n"] == "196"
    assert indexed["triglycerides", "former_semaglutide", "120"]["dispersion_kind"] == "CV_percent"
