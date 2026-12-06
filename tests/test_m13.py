"""Regression checks specific to the prespecified withdrawal comparison."""

from pathlib import Path

import numpy as np
import pytest

from analysis.references import load_references
from cibernetica.model import IntegratedTrajectory, simulate_integrated
from cibernetica.pk import analytic_pk
from cibernetica.scenarios import nominal_step_doses
from simulations.weight_regain import STEP_4_BASELINE_KG, run_in
from validation.m13 import (
    DEFAULT_OUTPUT, INPUTS, PROCESSED, Pair, change_pct, gain, paired_follow_up, run, uncertainty_box,
)
from validation.withdrawal_benchmark import content_sha256, load_rows


@pytest.fixture(scope="module")
def phases() -> tuple[IntegratedTrajectory, Pair]:
    """Reuse the nominal, independently integrated withdrawal branches."""
    model = load_references()["M09"].model(STEP_4_BASELINE_KG)
    before = run_in(model, 20)
    return before, paired_follow_up(model, before, 8)


def test_scales_and_digitization() -> None:
    """Check trial weeks, denominator, digitizer calibration and the primary sample sizes."""
    rows = load_rows(PROCESSED / "m13_step4_fda40.csv")
    assert len(rows) == 16
    placebo = [r for r in rows if r["arm"] == "switched_to_placebo"]
    assert [int(r["week"]) for r in placebo] == [20, 24, 28, 36, 44, 52, 60, 68]
    assert [int(r["n"]) for r in placebo[:3]] == [268, 267, 265]
    for r in rows:
        assert r["reference_week"] == "20"
        assert float(r["observed_pct"]) == pytest.approx((434.5-float(r["y_px"]))*8/138, abs=.0051)
    np.testing.assert_allclose(change_pct(np.array([80., 82.]), 80.), [0., 2.5])
    with pytest.raises(ValueError):
        change_pct(np.ones(2), 0.)


def test_boundary_states_and_exposure_units(phases: tuple[IntegratedTrajectory, Pair]) -> None:
    """Both off-drug branches inherit seven states and match the analytical mg and nmol/L history."""
    before, pair = phases
    model = load_references()["M09"].model(STEP_4_BASELINE_KG)
    reference = analytic_pk(model.pk, 140 + pair["A"].days, nominal_step_doses(20))
    for after in pair.values():
        np.testing.assert_array_equal(after.states[:, 0], before.states[:, -1])
        np.testing.assert_allclose(after.states[0], reference.depot_mg, atol=1e-8)
        np.testing.assert_allclose(after.states[1], reference.central_scaled_mg, atol=1e-8)
        np.testing.assert_allclose(after.concentration_nmol_per_l, reference.concentration_nmol_per_l, atol=1e-6)


def test_effect_at_first_omission(phases: tuple[IntegratedTrajectory, Pair]) -> None:
    """Check the actual PD input and weight continuity for A and B."""
    before, pair = phases
    assert pair["A"].suppression_kcal_per_day[0] == before.suppression_kcal_per_day[-1] > 0
    assert np.all(np.diff(pair["A"].suppression_kcal_per_day) < 0)
    assert np.all(pair["B"].suppression_kcal_per_day == 0)
    for after in pair.values():
        assert after.weight_kg[0] == before.weight_kg[-1]
    assert np.ptp(pair["A"].gain_kcal_per_kg_day) == 0


def test_refined_time_grid(phases: tuple[IntegratedTrajectory, Pair]) -> None:
    """Half-day sampling and tighter tolerances preserve the early weight prediction."""
    before, pair = phases
    model = load_references()["M09"].model(STEP_4_BASELINE_KG)
    refined = simulate_integrated(model, np.arange(0, 56.5, .5), [], initial_state=before.states[:, -1],
                                  rtol=5e-10, atol=5e-12)
    np.testing.assert_allclose(refined.weight_kg[::2], pair["A"].weight_kg, atol=1e-5, rtol=0)


def test_no_residual_drug_limit() -> None:
    """The two hypotheses coincide when no semaglutide was administered."""
    model = load_references()["M09"].model(STEP_4_BASELINE_KG)
    start = simulate_integrated(model, [0, 1], [])
    pair = paired_follow_up(model, start, 1)
    np.testing.assert_array_equal(pair["A"].states, pair["B"].states)
    assert np.all(pair["A"].suppression_kcal_per_day == 0)


def test_uncertainty_bounds_and_symmetry() -> None:
    """The enclosure covers opposing signs and interior values with shared perturbations."""
    a, b = np.array([1., 0.]), np.array([-1., 0.])
    center, widths = np.zeros(2), np.array([.5, .3])
    box = uncertainty_box(a, b, center, widths)
    assert box["min_sse_b_minus_a"] < 0 < box["max_sse_b_minus_a"]
    for obs in (center, np.array([.497, -.026]), np.array([-.499, .081])):
        assert box["lower_pp"] <= gain(a,b,obs) <= box["upper_pp"]
    coincident = uncertainty_box(a, a, center, np.zeros(2))
    assert coincident["lower_pp"] == coincident["upper_pp"] == 0


def test_replay_metrics_and_separation(tmp_path: Path) -> None:
    """Replay the whole benchmark and independently recompute the primary contrast from its visits."""
    result = run(tmp_path)
    rows = load_rows(tmp_path / "visits.csv")
    early = [r for r in rows if r["scenario"] == "withdrawal" and int(r["week"]) in (24, 28)]
    scores = {m: np.sqrt(np.mean([float(r["residual_pp"])**2 for r in early if r["model"] == m]))
              for m in ("A","B")}
    assert result["primary"]["gain_pp"] == pytest.approx(scores["B"]-scores["A"])
    assert result["metrics"]["continued"]["A"] == result["metrics"]["continued"]["B"]
    assert result["metrics"]["extension"]["A"]["all"]["n_visits"] == 4
    assert result["metrics"]["withdrawal"]["A"]["all"]["n_visits"] == 7
    assert result["primary"]["max_solver_delta_pp"] < .001
    assert {r["series"] for r in result["endpoints"]["withdrawal"]["A"]} == {"trial_product","treatment_policy"}
    assert all(content_sha256(PROCESSED/name) == checksum for name, checksum in INPUTS.items())
    archived = load_rows(DEFAULT_OUTPUT / "visits.csv")
    np.testing.assert_allclose([float(r["residual_pp"]) for r in rows],
                               [float(r["residual_pp"]) for r in archived], atol=1e-7, rtol=0)
