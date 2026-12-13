"""Replay M16 on two group profiles. Run from the repository root."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np

from analysis.control_robustness import CASES, Experiment, experiment, nondominated
from analysis.linearization import check_hall_trajectory
from analysis.sensitivity import PROTOCOLS
from cibernetica.control import ACTIVE, BLOCK, HORIZON, exposure, propagate, proportional, ramp
from cibernetica.model import FloatArray
from cibernetica.optimal_control import Decision, PENALTIES, optimize
from validation.m13 import write_csv


def offline(protocol: str) -> tuple[dict[float, Decision], float]:
    """Plan once per nominal group with shared rollouts."""
    ex = experiment(protocol, "nominal")
    target = ex.plant.metabolism.weight_kg(ex.initial[2:])
    start = perf_counter()
    plans = optimize(ex.predictor, ex.initial, target, 1, 0, open_loop=True)
    return plans, perf_counter() - start


def simulate(ex: Experiment, policy: str, penalty: float, plan: Decision | None = None
             ) -> tuple[FloatArray, FloatArray, list[Decision]]:
    """Apply decisions causally, including a common washout after week 12."""
    plant = ex.plant
    target = plant.metabolism.weight_kg(ex.initial[2:])
    u = np.zeros(HORIZON)
    states = np.empty((7, HORIZON + 1))
    states[:, 0] = ex.initial
    decisions = []
    if policy in ("P", "NMPC"):
        length = 1 if policy == "P" else BLOCK
        for j in range(0, ACTIVE, length):
            current = states[:, j]
            if policy == "P":
                error = plant.metabolism.weight_kg(current[2:]) + ex.noise[j] - target
                u[j] = proportional(error)
            else:
                measured = current.copy()
                measured[1] *= ex.central_factor
                decision = optimize(ex.predictor, measured, target, u[j-1] if j else 1,
                                    j, penalties=(penalty,))[penalty]
                decisions.append(decision)
                u[j:j+length] = decision.plan[:length]
            states[:, j+1:j+length+1] = propagate(plant, current, u[j:j+length])[:, 1:]
        states[:, ACTIVE+1:] = propagate(plant, states[:, ACTIVE], u[ACTIVE:])[:, 1:]
    else:
        if policy == "OL" and plan is not None:
            u[:] = plan.plan
        elif policy in ("R8", "R12"):
            u[:ACTIVE] = ramp(int(policy[1:]))
        elif policy == "Flat":
            u[:ACTIVE] = 0.5
        elif policy != "Stop":
            raise ValueError("Unknown or incomplete policy.")
        states = propagate(plant, ex.initial, u)
    check_hall_trajectory(plant, states)
    return states, u, decisions


def metrics(ex: Experiment, states: FloatArray, u: FloatArray) -> dict:
    """Compare equal elapsed times, separating post-control from overall regain."""
    model = ex.plant
    w = model.metabolism.weight_kg(states[2:])
    c = states[1] * model.concentration_per_central_mg
    e = w - w[0]
    du = np.diff(u, prepend=1.)
    bad = (u < -1e-10) | (u > 1+1e-10) | (abs(du) > 1+1e-10)
    bad[ACTIVE:] |= abs(u[ACTIVE:]) > 1e-10
    return dict(start_kg=w[0], final_kg=e[-1], max_kg=e.max(), week12_kg=e[ACTIVE],
                tail_kg=w[-1] - w[ACTIVE], mean_kg_week=e[-1]/HORIZON,
                peak_kg_week=np.diff(w).max(), iae_kg_week=np.trapezoid(abs(e)),
                sum_u=u.sum(), auc=exposure(model, states, u),
                tail_auc=exposure(model, states[:, ACTIVE:], u[ACTIVE:]),
                c12=c[ACTIVE], c48=c[-1], tv=abs(du).sum(), roughness=du @ du,
                violations=int(bad.sum()))


def run_case(job: tuple[str, str, dict[float, Decision]]) -> tuple[list, list, list]:
    """Execute every policy from the same state and compute within-case dominance."""
    protocol, case, plans = job
    ex = experiment(protocol, case)
    nominal = case == "nominal"
    fixed = ["Stop", "R12", "P"] + (["R8", "Flat"] if nominal else [])
    policies = [(name, 0.) for name in fixed] + list(product(("OL", "NMPC"), PENALTIES if nominal else (0.5,)))
    rows, traces, times = [], [], []
    for policy, r in policies:
        label = policy + (f"-{r:g}" if r else "")
        key = dict(protocol=protocol, case=case, policy=label)
        start = perf_counter()
        states, u, decisions = simulate(ex, policy, r, plans.get(r))
        times.append({**key, "seconds": perf_counter() - start})
        if nominal and policy == "OL":
            decisions.append(plans[r])
        rows.append({**key, **metrics(ex, states, u), "solves": len(decisions),
                     "success": sum(d.objective is not None for d in decisions),
                     "evaluated": sum(d.evaluated for d in decisions),
                     "rejected": sum(len(d.rejected) for d in decisions),
                     "failures": " | ".join(s for d in decisions for s in d.rejected)})
        if nominal:
            w = ex.plant.metabolism.weight_kg(states[2:])
            c = states[1] * ex.plant.concentration_per_central_mg
            for j in range(HORIZON + 1):
                traces.append({**key, "week": j, "weight_kg": w[j], "error_kg": w[j]-w[0],
                               "u": u[j] if j < HORIZON else 0., "c_nmol_l": c[j],
                               "effect": ex.plant.pd.effect.evaluate(c[j])})
    objectives = np.array([[row[f] for f in ("final_kg", "auc", "sum_u", "roughness")] for row in rows])
    for n in (2, 4):
        for row, flag in zip(rows, nondominated(objectives[:, :n]), strict=True):
            row[f"pareto{n}"] = int(flag)
    print(protocol, case, flush=True)
    return rows, traces, times


def run(output: Path, workers: int) -> None:
    """Write deterministic scientific tables separately from wall times."""
    output.mkdir(parents=True, exist_ok=True)
    rows, traces, timing = [], [], []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        plans = dict(zip(PROTOCOLS, pool.map(offline, PROTOCOLS), strict=True))
        for protocol, (_, seconds) in plans.items():
            timing.append(dict(protocol=protocol, case="nominal", policy="OL-shared", seconds=seconds))
        jobs = [(p, c, plans[p][0]) for c, p in product(CASES, PROTOCOLS)]
        for data, profiles, times in pool.map(run_case, jobs):
            rows.extend(data)
            traces.extend(profiles)
            timing.extend(times)
    write_csv(output / "metrics.csv", rows)
    write_csv(output / "traces.csv", traces)
    write_csv(output / "timing.csv", timing)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    run(args.output, args.workers)
