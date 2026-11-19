"""Verify the multivariate scenario design without a massive simulation suite."""

import numpy as np
import pytest

from analysis.references import load_references
from analysis.uncertainty import envelope, map_scenario, sobol_design


def test_sobol_prefixes_and_seed_are_reproducible() -> None:
    first = sobol_design(4)
    np.testing.assert_array_equal(first, sobol_design(6)[:16])
    assert np.all((first >= 0) & (first < 1))
    assert not np.array_equal(first, sobol_design(4, seed=44))


def test_compensating_scenario_drivers_share_the_intended_dependence() -> None:
    model = load_references()["PD1_original"].model(107.2)
    point = np.full(8, 0.5)
    changed = point.copy()
    changed[2] = 0.75
    first = map_scenario(model, point, modulate=True)
    second = map_scenario(model, changed, modulate=True)
    assert second["eta"] - first["eta"] == pytest.approx(0.06)
    assert second["suppression"] - first["suppression"] == pytest.approx(-51)


def test_envelope_is_descriptive_and_componentwise() -> None:
    result = envelope([np.array([1, 5]), np.array([3, 2]), np.array([4, 4])])
    assert result["min"] == [1, 2]
    assert result["median"] == [3, 4]
    assert result["max"] == [4, 5]
