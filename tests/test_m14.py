"""Check the frozen discrepancy diagnostics without fitting any trial."""

import json

import numpy as np
import pytest

from analysis.m14 import (OUT, PROTOCOLS, WEEKS, equivalent_scale, settings, spectrum,
                          load_references, load_rows, with_parameters)
from simulations.weight_regain import run_in, follow_up
from validation.m13 import change_pct, gain


def report() -> dict:
    """Read the reproducible diagnostics archived with this checkpoint."""
    return json.loads((OUT / "diagnostics.json").read_text(encoding="utf-8"))


def test_symmetry_changes_exposure_but_preserves_weight() -> None:
    """Check the analytical reparameterization across both injection and withdrawal."""
    model = load_references()["M09"].model(107.2)
    other = equivalent_scale(model, .95)
    assert other.pd.suppression_at_reference_kcal_per_day < 1600
    a, b = run_in(model, 4), run_in(other, 4)
    np.testing.assert_allclose(a.concentration_nmol_per_l, .95 * b.concentration_nmol_per_l, atol=1e-8)
    np.testing.assert_allclose(a.suppression_kcal_per_day, b.suppression_kcal_per_day, atol=1e-7)
    np.testing.assert_allclose(follow_up(model, a, 8).weight_kg, follow_up(other, b, 8).weight_kg,
                                   rtol=0, atol=1e-8)
    with pytest.raises(ValueError):
        equivalent_scale(model, 1.05)


def test_design_limits() -> None:
    """No admissible vertex may increase the M09 ceiling or change the PD branch."""
    ref = load_references()["M09"]
    for x in (0., .5, 1.):
        w, p = settings(ref, "STEP4", np.full(9, x))
        assert 1439.99 <= p["suppression"] <= 1600 and p["eta"] == 0
        assert w == pytest.approx(107.2 * (.95 + .1*x))
    with pytest.raises(ValueError):
        settings(ref, "Extension", np.ones(8))


def test_svd_null_space() -> None:
    """Thin spectra must not hide unidentified columns in wide designs."""
    result = spectrum(np.array([[1., 1., 2.], [1., -1., 0.]]))
    assert result["condition"] is None and result["nullity"] == 1
    data = report()
    matrix = np.array(data["matrix_pp"])
    assert matrix.shape == (11, 9)
    np.testing.assert_allclose(matrix @ [0, 3/7, -1, 0, 0, 1, 1, 0, 0], 0, atol=.001)
    assert data["svd"]["early"]["nullity"] == 7


def test_normalization_derivative() -> None:
    """Compare an archived quotient-rule column against direct relative perturbations."""
    base = load_references()["M09"].model(PROTOCOLS["STEP4"][0])
    outputs = []
    for ratio in (.999, 1.001):
        model = with_parameters(base, {"deficit": base.lifestyle_deficit_kcal_per_day * ratio})
        trace = follow_up(model, run_in(model, 20), 48)
        outputs.append(change_pct(trace.weight_kg[np.array(WEEKS["STEP4"]) * 7], trace.weight_kg[0]))
    np.testing.assert_allclose((outputs[1] - outputs[0]) / .002, np.array(report()["matrix_pp"])[:7, 0],
                               atol=2e-5, rtol=0)


def test_paired_design_scores() -> None:
    """Recompute every paired contrast and exclude factorial corners from quantiles."""
    rows = load_rows(OUT / "scenarios.csv")
    assert len(rows) == 72 and sum(r["design"] == "sobol" for r in rows) == 64
    scores = []
    for row in rows:
        a, b = np.array([float(row[k]) for k in ("a24", "a28", "b24", "b28")]).reshape(2, 2)
        scores.append(gain(a, b, np.array([.58, 1.59])))
        assert scores[-1] == pytest.approx(float(row["gain_pp"]))
    np.testing.assert_allclose(np.quantile(scores[:64], [0, .05, .5, .95, 1]),
                               report()["ensemble"]["gain_pp"]["prefixes"]["64"])
