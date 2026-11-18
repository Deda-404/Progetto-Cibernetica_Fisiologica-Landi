"""Energy conservation and local consistency of the Webappendix model."""

from pathlib import Path

import numpy as np
import pytest

from simulations.hall_lancet import run
from cibernetica.hall_nonlinear import Diet, GLYCOGEN_ENERGY_KCAL_PER_KG, HallMetabolism
from cibernetica.metabolism import (
    ADAPTIVE_THERMOGENESIS_FRACTION,
    FAT_ENERGY_KCAL_PER_KG,
    FORBES_KG,
    KJ_PER_KCAL,
    LEAN_ENERGY_KCAL_PER_KG,
    LinearParameters,
)


def test_nonlinear_baseline_is_in_equilibrium() -> None:
    diet = Diet(3000, 1500)
    model = HallMetabolism(105, 35, diet, 7)
    state = model.initial_state()
    derivative, expenditure = model.rates(state, diet)
    np.testing.assert_allclose(derivative, np.zeros(5), atol=1e-13)
    assert expenditure == pytest.approx(diet.energy_kcal_per_day, abs=1e-12)
    assert model.weight_kg(state) == 105


def test_tissue_glycogen_and_expenditure_close_energy_balance() -> None:
    diet = Diet(2100, 1000, -450)
    model = HallMetabolism(105, 35, Diet(3000, 1500), 7)
    state = np.array([33, -0.5, 0.46, -0.1, -80])
    derivative, expenditure = model.rates(state, diet)
    storage = (
        FAT_ENERGY_KCAL_PER_KG * derivative[0]
        + LEAN_ENERGY_KCAL_PER_KG * derivative[1]
        + GLYCOGEN_ENERGY_KCAL_PER_KG * derivative[2]
    )
    assert storage == pytest.approx(diet.energy_kcal_per_day - expenditure, abs=1e-12)
    assert derivative[1] / derivative[0] == pytest.approx(FORBES_KG / state[0])
    assert all(derivative < 0)


def test_slow_reduction_agrees_with_linearized_lancet_equations() -> None:
    # Keep glycogen and ECF equilibrated at baseline, AT at its steady value.
    baseline = Diet(3000, 1500)
    model = HallMetabolism(105, 35, baseline, 7)
    linear = LinearParameters.from_lancet(35, 7 * KJ_PER_KCAL)
    delta_intake = -1.0
    state = model.initial_state()
    state[-1] = ADAPTIVE_THERMOGENESIS_FRACTION * delta_intake
    derivative, _ = model.rates(state, Diet(2999, 1500))
    assert sum(derivative[:2]) == pytest.approx(linear.rate(0, delta_intake), rel=1e-10)


@pytest.mark.parametrize(("energy", "carbohydrate"), [(2000, 2010), (100, -1), (np.nan, 0)])
def test_invalid_diet(energy: float, carbohydrate: float) -> None:
    with pytest.raises(ValueError):
        Diet(energy, carbohydrate)


def test_reconstructed_lancet_figure_3(tmp_path: Path) -> None:
    metrics = run(tmp_path)
    assert metrics["weight_day_180_kg"] == pytest.approx(80.0, abs=0.25)
    assert metrics["weight_day_365_kg"] == pytest.approx(80.5, abs=0.05)
    assert metrics["fat_day_365_pct"] == pytest.approx(18.1, abs=0.05)
    assert metrics["minimum_glycogen_kg"] > 0
