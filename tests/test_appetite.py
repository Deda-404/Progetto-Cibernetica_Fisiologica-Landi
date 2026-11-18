"""Verify feedback sign, onset and the rounded Hall (2024) reference table."""

import numpy as np
import pytest

from cibernetica.appetite import AppetiteFeedback, InterventionRamp
from cibernetica.metabolism import LinearParameters


def test_weight_loss_offsets_intake_suppression() -> None:
    appetite = AppetiteFeedback(49)
    assert appetite.intake_change(0, 610) == -610
    assert appetite.intake_change(-5, 610) == -365
    assert appetite.intake_change(0, 0) == 0


def test_zero_feedback_leaves_open_loop_dynamics() -> None:
    metabolic = LinearParameters.from_ajcn()
    assert AppetiteFeedback(0).close_linear_loop(metabolic) == metabolic


def test_reference_ramp() -> None:
    ramp = InterventionRamp(610, 1300, 112)
    np.testing.assert_array_equal(ramp.magnitude([-1, 0, 56, 112, 350]), [0, 610, 955, 1300, 1300])


def test_hall_2024_table_1_semaglutide_linear_summary() -> None:
    loop = AppetiteFeedback(49).close_linear_loop(LinearParameters(10800, 19))
    assert loop.time_constant_days == pytest.approx(160, abs=2)
    plateau = -1300 / loop.epsilon_kcal_per_kg_day
    assert plateau == pytest.approx(-19.1, abs=0.05)
    assert loop.rate(plateau, -1300) == 0
