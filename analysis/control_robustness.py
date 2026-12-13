"""Predeclared challenges to the frozen predictor, no fitting."""

from dataclasses import dataclass, replace

import numpy as np
from scipy.stats import qmc

from analysis.linearization import check_hall_trajectory
from analysis.m14 import settings
from analysis.references import load_references
from analysis.sensitivity import PROTOCOLS, with_parameters
from analysis.uncertainty import SEED
from cibernetica.control import ACTIVE
from cibernetica.model import FloatArray, IntegratedModel
from simulations.weight_regain import run_in

SOBOL = tuple(f"S{i}" for i in range(8))
CASES = ("nominal", *SOBOL, "PD1_modified", "noise", "bias")


@dataclass(frozen=True)
class Experiment:
    """Hold the independent predictor, plant and common starting state."""

    plant: IntegratedModel
    predictor: IntegratedModel
    initial: FloatArray
    noise: FloatArray
    central_factor: float


def experiment(protocol: str, case: str) -> Experiment:
    """Rebuild the run-in for each plant, retaining its original support profile."""
    if case not in CASES:
        raise ValueError("Unknown stress.")
    refs = load_references()
    baseline, weeks, _ = PROTOCOLS[protocol]
    ref = refs["M09"]
    predictor = ref.model(baseline)
    model = predictor
    if case in SOBOL:
        unit = qmc.Sobol(d=9, scramble=True, seed=SEED).random_base2(3)[SOBOL.index(case)]
        weight, params = settings(ref, protocol, unit)
        model = with_parameters(ref.model(weight), params)
    elif case == "PD1_modified":
        model = refs[case].model(baseline)
    before = run_in(model, weeks)
    check_hall_trajectory(model, before.states)
    if protocol == "Extension":
        model = replace(model, lifestyle_deficit_kcal_per_day=0)
        predictor = replace(predictor, lifestyle_deficit_kcal_per_day=0)
    noise = np.random.default_rng(26116).normal(0, 0.5, ACTIVE) if case == "noise" else np.zeros(ACTIVE)
    return Experiment(model, predictor, before.states[:, -1], noise, 1.2 if case == "bias" else 1.)


def nondominated(values: FloatArray) -> list[bool]:
    """Minimize all columns, retaining ties within the preregistered tolerance."""
    if values.ndim != 2 or not np.isfinite(values).all():
        raise ValueError("Expected a finite matrix.")
    tol = 1e-8
    return [not np.any(np.all(values <= v + tol, axis=1) & np.any(values < v - tol, axis=1))
            for v in values]
