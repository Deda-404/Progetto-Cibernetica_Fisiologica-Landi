"""Check scaled perturbations, admissible stencils and numerical convergence."""

import numpy as np
import pytest

from analysis.references import load_references
from analysis.sensitivity import Coordinate, coordinates, stencil, withdrawal, with_parameters


@pytest.mark.parametrize("value", [0.0, 0.5, 1.0])
def test_scaled_stencils_respect_domain_and_converge(value: float) -> None:
    coord = Coordinate("synthetic", value, 0.4, upper=1.0)
    estimates = []
    for step in (0.01, 0.005):
        offsets, weights = stencil(coord, step)
        z = value + np.array(offsets)
        assert np.all((0 <= z) & (z <= 1))
        estimates.append(float(weights @ np.exp(z)))
    exact = np.exp(value) * coord.scale
    assert abs(estimates[1] - exact) < 0.3 * abs(estimates[0] - exact)


def test_pk_perturbation_holds_the_pd_reference_fixed() -> None:
    model = load_references()["M09"].model(107.2)
    coord = next(item for item in coordinates(model) if item.name == "apparent_clearance_l_per_day")
    changed = with_parameters(model, {coord.name: coord.value + 0.01 * coord.scale})
    assert changed.pd.reference_concentration_nmol_per_l == model.pd.reference_concentration_nmol_per_l
    assert changed.pk.elimination_per_day > model.pk.elimination_per_day
    original, _ = withdrawal(model, "STEP4")
    varied, _ = withdrawal(changed, "STEP4")
    assert varied.concentration_nmol_per_l[42] < original.concentration_nmol_per_l[42]
