"""Scaled local derivatives on the baseline Forbes leaf and finite-window tests."""

import argparse
import json
from pathlib import Path

import numpy as np

from analysis.control_robustness import experiment
from analysis.linearization import METABOLIC_SCALES, PK_SCALES, REDUCED, jacobian, lift
from analysis.sensitivity import PROTOCOLS
from cibernetica.control import ACTIVE, SCALE_KG, propagate
from cibernetica.model import FloatArray, IntegratedModel
from cibernetica.scenarios import MAINTENANCE_DOSE_MG
from simulations.control_benchmark import simulate

INDEX = np.r_[0, 1, 2 + REDUCED]
SCALES = np.r_[PK_SCALES, METABOLIC_SCALES[REDUCED]]
LOWER = np.array([0., 0., 0., 0., -np.inf, -np.inf])


def derivatives(model: IntegratedModel, state: FloatArray, action: float, step: float) -> tuple:
    """Differentiate the pre-event flow and output at a fixed nominal action."""
    z = state[INDEX] / SCALES

    def full(point: FloatArray) -> FloatArray:
        """Lift scaled coordinates with H=0."""
        raw = point * SCALES
        return np.r_[raw[:2], lift(model.metabolism, raw[2:])]

    def outputs(point: FloatArray) -> FloatArray:
        """Return weight and concentration in the declared output scales."""
        x = full(point)
        return np.array([model.metabolism.weight_kg(x[2:]) / SCALE_KG,
                         x[1] * model.concentration_per_central_mg / model.pd.reference_concentration_nmol_per_l])

    def flow(point: FloatArray) -> FloatArray:
        """Sample the nonlinear map with tight tolerances for differentiation."""
        end = propagate(model, full(point), np.array([action]), rtol=1e-11, atol=1e-13)
        return end[INDEX, -1] / SCALES

    options = dict(step=step, lower=LOWER)
    scale = np.ones(6)
    a = jacobian(flow, z, scale, **options)
    ac = jacobian(lambda p: model.rates(full(p))[INDEX] / SCALES, z, scale, **options)
    c = jacobian(outputs, z, scale, **options)
    b = a[:, :1] * MAINTENANCE_DOSE_MG / SCALES[0]
    return a, b, c, ac


def spectrum(matrix: FloatArray) -> dict:
    """Report effective ranks at two relative cutoffs alongside singular values."""
    s = np.linalg.svd(matrix, compute_uv=False)
    return dict(singular=s.tolist(), condition=float(s[0]/s[-1]) if s[-1] else None,
                rank8=int(sum(s > 1e-8*s[0])), rank6=int(sum(s > 1e-6*s[0])))


def modes(a: FloatArray) -> list:
    """Represent complex eigenvalues as real-imaginary pairs."""
    return [[v.real.item(), v.imag.item()] for v in np.linalg.eigvals(a)]


def window(protocol: str, policy: str, step: float) -> dict:
    """Use known inputs for observation and unconstrained independent increments for reachability."""
    ex = experiment(protocol, "nominal")
    states, actions, _ = simulate(ex, policy, 0)
    reach = np.empty((6, 0))
    phi = np.eye(6)
    closed = np.eye(6)
    obs, history = [], []
    for j in range(ACTIVE):
        u = actions[j]
        a, b, c, ac = derivatives(ex.plant, states[:, j], u, step)
        obs.append(c @ phi)
        reach = np.column_stack((a @ reach, b))
        phi = a @ phi
        linear = a + 0.25 * b @ c[:1]
        # At clipping boundaries we record the saturated branch and both one-sided radii.
        closed = (linear if policy == "P" and 0 < u < 1 else a) @ closed
        history.append(dict(week=j, u=u, A=a.tolist(), B=b.tolist(), C=c.tolist(), Ac=ac.tolist(),
                            continuous=modes(ac), discrete=modes(a), P_linear=modes(linear),
                            radius=max(abs(np.linalg.eigvals(a))), radius_P=max(abs(np.linalg.eigvals(linear)))))
    return dict(history=history, reach=spectrum(reach), weight=spectrum(np.stack(obs)[:, 0]),
                both=spectrum(np.vstack(obs)), known=spectrum(np.eye(6)),
                free_norm=np.linalg.norm(phi, 2), branch_norm=np.linalg.norm(closed, 2))


def run(output: Path) -> None:
    """Repeat the derivatives after halving the finite difference step."""
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for protocol in PROTOCOLS:
        for policy in ("Stop", "P"):
            base = window(protocol, policy, 1e-4)
            refined = window(protocol, policy, 5e-5)
            base["step_check"] = {key: refined[key] for key in ("reach", "weight", "both")}
            base["max_change"] = {key: max(float(np.max(abs(np.array(h[key])-k[key])))
                                           for h, k in zip(base["history"], refined["history"], strict=True))
                                  for key in ("A", "B", "C", "Ac")}
            results[protocol + "_" + policy] = base
    (output / "local.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)
