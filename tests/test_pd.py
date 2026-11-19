"""Verification of response shape, anchoring and physiological bounds."""

import numpy as np
import pytest

from cibernetica.pd import AppetitePD, NormalizedEffect
from cibernetica.pk import PKParameters
from cibernetica.scenarios import exploratory_pd, reference_exposure_nmol_per_l


def test_emax_is_the_hill_case_at_n_one() -> None:
    concentration = np.array([0, 2, 20, 50, 200], dtype=float)
    result = NormalizedEffect(50).evaluate(concentration)
    np.testing.assert_allclose(result, concentration / (50 + concentration))


@pytest.mark.parametrize("n", [1, 2, 12])
def test_normalized_response_is_monotonic_bounded_and_saturating(n: float) -> None:
    response = NormalizedEffect(60, n)
    concentration = np.r_[0.0, np.geomspace(1e-200, 1e200, 1000)]
    effect = response.evaluate(concentration)
    assert effect[0] == 0
    assert effect[-1] == pytest.approx(1.0)
    assert np.all(np.diff(effect) >= 0)
    assert response.evaluate(60) == pytest.approx(0.5)
    jump_bracket = response.evaluate([60 - 1e-8, 60 + 1e-8])
    assert jump_bracket[1] - jump_bracket[0] < 1e-8


@pytest.mark.parametrize(("hypothesis", "n"), [("PD0", 1), ("PD1", 1), ("PD1", 2)])
def test_reference_anchors_and_gain_bounds(hypothesis: str, n: float) -> None:
    pk = PKParameters.from_fda_reference()
    model = exploratory_pd(pk, hypothesis, hill_coefficient=n)
    reference = reference_exposure_nmol_per_l(pk)
    effect, suppression, gain = model.response([0, reference, 1e300])
    assert effect[0] == suppression[0] == 0
    assert gain[0] == 95
    assert gain[1] == pytest.approx(95 if hypothesis == "PD0" else 49)
    assert suppression[1] == pytest.approx(1300)
    assert suppression[-1] == pytest.approx(model.suppression_asymptote_kcal_per_day)
    assert suppression[-1] > suppression[1]
    assert np.all(gain >= 0)
    assert np.all(np.diff(gain) <= 0)


def test_lifestyle_allocation_preserves_total_suppression_only_at_reference() -> None:
    pk = PKParameters.from_fda_reference()
    pd = exploratory_pd(pk, "PD1", lifestyle_deficit_kcal_per_day=500)
    assert pd.response(0)[1] == 0
    assert pd.response(reference_exposure_nmol_per_l(pk))[1] + 500 == pytest.approx(1300)


def test_gain_reduction_can_reach_zero_only_in_the_saturation_limit() -> None:
    pd = AppetitePD(NormalizedEffect(50), 50, 500, 100, 50)
    assert pd.response(50)[2] == 50
    assert pd.response(1e300)[2] == 0


@pytest.mark.parametrize(("half_effect", "n"), [(0, 1), (50, -1), (np.inf, 1), (30, np.nan)])
def test_invalid_hill_parameters(half_effect: float, n: float) -> None:
    with pytest.raises(ValueError):
        NormalizedEffect(half_effect, n)


@pytest.mark.parametrize("concentration", [-1, [0, np.nan], np.inf])
def test_invalid_concentrations(concentration) -> None:
    with pytest.raises(ValueError):
        NormalizedEffect(50).evaluate(concentration)


@pytest.mark.parametrize("inputs", [(0, 100, 95, 0), (50, -100, 95, 0), (50, 100, 95, 55)])
def test_invalid_anchors_and_negative_limiting_gain(inputs) -> None:
    with pytest.raises(ValueError):
        AppetitePD(NormalizedEffect(50), *inputs)
