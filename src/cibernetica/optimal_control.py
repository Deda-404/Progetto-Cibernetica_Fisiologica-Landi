"""Finite-set nonlinear prediction with explicit failure accounting."""

from dataclasses import dataclass
from itertools import product

import numpy as np

from cibernetica.control import ACTIVE, BLOCK, HORIZON, SCALE_KG, propagate
from cibernetica.model import FloatArray, IntegratedModel

LEVELS = (0., 0.5, 1.)
PENALTIES = (0.05, 0.5, 5.)


def cost(errors_kg: FloatArray, actions: FloatArray, previous: float, penalty: float) -> float:
    """Score end-of-week errors and corresponding start-of-week decisions."""
    if (actions.ndim != 1 or not actions.size or errors_kg.shape != actions.shape
            or not np.isfinite(errors_kg).all() or not np.all((actions >= 0) & (actions <= 1))
            or not 0 <= previous <= 1 or not np.isfinite(penalty) or penalty < 0):
        raise ValueError("Invalid cost input.")
    e = errors_kg / SCALE_KG
    du = np.diff(actions, prepend=previous)
    return float(e @ e + penalty * (actions @ actions) + 0.25 * (du @ du) + 2 * e[-1]**2)


@dataclass(frozen=True)
class Decision:
    """Solution on the enumerated set, or a zero fallback with diagnostics."""

    plan: FloatArray
    objective: float | None
    evaluated: int
    rejected: tuple[str, ...]


def optimize(model: IntegratedModel, state: FloatArray, target: float, previous: float,
             week: int, *, open_loop: bool = False, levels: tuple[float, ...] = LEVELS,
             penalties: tuple[float, ...] = PENALTIES) -> dict[float, Decision]:
    """Reuse each nonlinear rollout for every requested objective."""
    if week not in range(0, ACTIVE, BLOCK) or (open_loop and week != 0):
        raise ValueError("Invalid decision epoch.")
    if not np.isfinite(target) or target <= 0 or not 0 <= previous <= 1 or not penalties:
        raise ValueError("Invalid planning request.")
    if any(not np.isfinite(r) or r < 0 for r in penalties) or any(not 0 <= a <= 1 for a in levels):
        raise ValueError("Invalid penalties or alphabet.")
    horizon = HORIZON if open_loop else 2 * BLOCK
    moves = min(horizon, ACTIVE - week) // BLOCK
    candidates = []
    failures = []
    for path in product(sorted(levels), repeat=moves):
        u = np.zeros(horizon)
        u[:moves * BLOCK] = np.repeat(path, BLOCK)
        try:
            states = propagate(model, state, u)
            errors = model.metabolism.weight_kg(states[2:, 1:]) - target
        except (ValueError, RuntimeError, FloatingPointError) as exc:
            failures.append(f"{path}: {exc}")
            continue
        candidates.append((u, errors))
    result = {}
    for r in penalties:
        scored = [(cost(e, u, previous, r), u) for u, e in candidates]
        value, plan = min(scored, key=lambda pair: pair[0], default=(None, np.zeros(horizon)))
        result[r] = Decision(plan, value, len(scored) + len(failures), tuple(failures))
    return result
