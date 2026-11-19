"""Verify equilibria, periodic stability and invariant coordinates."""

from dataclasses import replace

import numpy as np
import pytest

from analysis.linearization import METABOLIC_SCALES, check_hall_trajectory, forbes_invariant, jacobian
from analysis.periodic_stability import dose_jump, linear_periodic, nonlinear_periodic
from analysis.references import load_references, verify_archives
from analysis.sensitivity import withdrawal
from analysis.stability import analyze_equilibrium, linear_check


@pytest.fixture
def model():
    return load_references()["M09"].model(107.2)


def test_frozen_references_materialize_without_recalibration() -> None:
    assert len(verify_archives()) == 3
    refs = load_references()
    assert len(refs) == 5
    assert refs["M07"].pd.gain_reduction_at_reference_kcal_per_kg_day == 46
    assert refs["M09"].pd.suppression_at_reference_kcal_per_day == pytest.approx(1600)
    assert refs["Hill_modified"].pd.effect.hill_coefficient < 1


def test_linear_pole_and_forced_solution_agree(model) -> None:
    result = linear_check(model, model.pd.reference_concentration_nmol_per_l)
    assert result["numeric_jacobian_per_day"] == pytest.approx(result["pole_per_day"], abs=1e-10)
    assert result["time_constant_days"] * result["pole_per_day"] == pytest.approx(-1)
    assert result["equilibrium_weight_change_kg"] < 0
    assert result["solution_max_abs_error_kg"] < 1e-7


@pytest.mark.parametrize("deficit,clamp", [(0.0, 0.0), (250.0, 0.0), (250.0, 75.0)])
def test_nonlinear_equilibrium_residual_and_neutral_mode(model, deficit: float, clamp: float) -> None:
    result = analyze_equilibrium(replace(model, lifestyle_deficit_kcal_per_day=deficit), clamp)
    assert result["residual_inf_scaled_per_day"] < 1e-9
    assert result["reduced_metabolic"]["spectral_abscissa_per_day"] < 0
    assert result["ambient_metabolic"]["spectral_abscissa_per_day"] == pytest.approx(0, abs=1e-8)
    assert result["reduced_metabolic"]["half_step_delta_inf"] < 1e-5
    if deficit == clamp == 0:
        assert result["weight_kg"] == pytest.approx(model.baseline_weight_kg)


def test_step4_invariant_and_domain_validation(model) -> None:
    after, terminal = withdrawal(model, "STEP4")
    np.testing.assert_allclose(forbes_invariant(terminal.metabolism, after.states[2:]), 0, atol=1e-7)
    invalid = after.states.copy()
    invalid[2, 0] = -1
    with pytest.raises(ValueError, match="physical domain"):
        check_hall_trajectory(model, invalid)


def test_prescribed_dose_jump_and_floquet_multipliers(model) -> None:
    state = model.initial_state()
    np.testing.assert_allclose(dose_jump(state) - state, [2.4, 0, 0, 0, 0, 0, 0])
    np.testing.assert_allclose(jacobian(dose_jump, state, np.r_[2.4, 5, METABOLIC_SCALES]), np.eye(7), atol=1e-10)
    linear = linear_periodic(model)
    assert linear["max_multiplier_error"] < 1e-7
    assert max(linear["analytic_multipliers"]) < 1
    nonlinear = nonlinear_periodic(model)
    assert nonlinear["residual_inf_scaled"] < 1e-8
    assert nonlinear["reduced_monodromy"]["spectral_radius"] < 1
    assert nonlinear["ambient_monodromy"]["spectral_radius"] == pytest.approx(1, abs=1e-7)


def test_jacobian_uses_an_admissible_forward_stencil() -> None:
    def field(x):
        assert x[0] >= 0
        return np.array([3 * x[0] + x[0] ** 2])

    np.testing.assert_allclose(jacobian(field, np.zeros(1), np.ones(1), lower=np.zeros(1)), [[3]])
