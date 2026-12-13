"""Regression, physics, causality and prescribed failure paths for M15–M16."""

from dataclasses import replace
import hashlib

import numpy as np
import pytest

from analysis.control_linearization import derivatives, INDEX, SCALES
from analysis.control_robustness import experiment, nondominated
from analysis.references import load_references
from analysis.sensitivity import PROTOCOLS
from cibernetica import optimal_control
from cibernetica.control import ACTIVE, HORIZON, exposure, propagate, proportional, ramp
from cibernetica.model import simulate_integrated
from cibernetica.optimal_control import cost, optimize
from cibernetica.pk import Dose
from cibernetica.scenarios import MAINTENANCE_DOSE_MG
from identification.objective import ROOT
from simulations.control_benchmark import simulate
from simulations.weight_regain import follow_up, run_in


@pytest.fixture(scope="module")
def example():
    """Share the nominal post-run-in state without modifying it."""
    return experiment("STEP4", "nominal")


def test_frozen_hashes() -> None:
    for line in (ROOT / "results/m15/baseline.sha256").read_text().splitlines():
        expected, name = line.split("  ")
        assert hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected


@pytest.mark.parametrize("protocol", PROTOCOLS)
def test_stop_matches_frozen_followup(protocol: str) -> None:
    base, weeks, length = PROTOCOLS[protocol]
    model = load_references()["M09"].model(base)
    before = run_in(model, weeks)
    after = replace(model, lifestyle_deficit_kcal_per_day=0) if protocol == "Extension" else model
    reference = follow_up(after, before, length)
    states = propagate(after, before.states[:, -1], np.zeros(length))
    np.testing.assert_allclose(states, reference.states[:, ::7], rtol=0, atol=1e-7)
    np.testing.assert_allclose(after.metabolism.weight_kg(states[2:]), reference.weight_kg[::7],
                               rtol=0, atol=1e-6)


def test_sampling_jump_convergence_and_exposure(example) -> None:
    model, x = example.plant, example.initial
    u = np.array([0.25, 1.])
    states = propagate(model, x, u)
    dense = simulate_integrated(model, np.linspace(0, 14, 1401),
                                [Dose(i*7, a*MAINTENANCE_DOSE_MG) for i, a in enumerate(u)], initial_state=x)
    difference = dense.states[:, ::700] - states
    np.testing.assert_allclose(difference[1:], 0, atol=1e-10)
    np.testing.assert_allclose(difference[0], np.r_[u*MAINTENANCE_DOSE_MG, 0], atol=1e-10)
    assert exposure(model, states, u) == pytest.approx(
        np.trapezoid(dense.concentration_nmol_per_l, dense.days), rel=2e-6)
    np.testing.assert_allclose(states, propagate(model, x, u, rtol=1e-11, atol=1e-13), rtol=1e-7, atol=1e-8)
    with pytest.raises(ValueError):
        exposure(model, states, u[:1])


@pytest.mark.parametrize("u", [[-1.], [1.01], [np.nan], [], [[1]]])
def test_bad_commands(example, u: list) -> None:
    with pytest.raises(ValueError):
        propagate(example.plant, example.initial, np.array(u))


def test_feedback_causality_and_stop(example) -> None:
    assert [proportional(e) for e in (-3, 0, 4, 9)] == [0, 0, 0.5, 1]
    with pytest.raises(ValueError):
        proportional(float("nan"))
    noise = np.zeros(ACTIVE)
    noise[2] = 4
    a, u, _ = simulate(example, "P", 0)
    b, v, _ = simulate(replace(example, noise=noise), "P", 0)
    np.testing.assert_array_equal(a[:, :3], b[:, :3])
    assert u[2] < v[2] and not v[ACTIVE:].any()
    assert ramp(12).sum() == pytest.approx(6)
    assert ramp(8).sum() == pytest.approx(4)


def test_cost_and_constraints(example) -> None:
    assert cost(np.array([2., -4.]), np.array([0.5, 0.]), 1, 2) == 5 + 0.5 + 0.125 + 8
    with pytest.raises(ValueError):
        cost(np.zeros(1), np.ones(2), 1, 1)
    target = example.plant.metabolism.weight_kg(example.initial[2:])
    args = (example.plant, example.initial, target, 1., 8)
    first, second = optimize(*args)[0.5], optimize(*args)[0.5]
    assert first.evaluated == 3 and not first.rejected and not first.plan[4:].any()
    np.testing.assert_array_equal(first.plan, second.plan)
    assert first.objective == second.objective
    empty = optimize(*args, levels=())[0.5]
    assert empty.objective is None and not empty.plan.any()


def test_solver_failure_is_reported(example, monkeypatch) -> None:
    def failed(*args) -> None:
        raise RuntimeError("Injected failure")

    monkeypatch.setattr(optimal_control, "propagate", failed)
    result = optimize(example.plant, example.initial, 90, 0, 0)[0.5]
    assert result.objective is None and len(result.rejected) == 9
    assert "Injected failure" in result.rejected[0] and not result.plan.any()
    with pytest.raises(ValueError):
        optimize(example.plant, example.initial, 90, 0, HORIZON)


def test_map_input_derivative(example) -> None:
    x, m = example.initial, example.plant
    _, b, c, _ = derivatives(m, x, 0.5, 1e-4)
    h = 1e-4
    perturbed = [propagate(m, x, np.array([0.5+s*h]), rtol=1e-11, atol=1e-13)[INDEX, -1]
                 for s in (1, -1)]
    np.testing.assert_allclose(b[:, 0], (perturbed[0] - perturbed[1])/(2*h*SCALES), atol=1e-6)
    assert c.shape == (2, 6) and c[0, 0] == c[0, 1] == 0


def test_pareto_ties_and_tradeoffs() -> None:
    assert nondominated(np.array([[0, 1], [1, 0], [1, 1], [1, 0]])) == [True, True, False, True]
