"""Check nuisance reoptimization and weak directions on controlled residuals."""

import numpy as np
import pytest

from analysis.identifiability import ProfileParameters, profiled_fit, weak_directions
from identification.config import PD0_SPECS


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
