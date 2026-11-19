"""Deterministic bounded multi-start fitting and local identifiability diagnostics."""

from dataclasses import asdict, replace
from typing import Callable

import numpy as np
from scipy.optimize import least_squares

from identification.config import (
    BOUND_FRACTION, EC50, MAX_CONDITION, MAX_COSINE, MAX_NFEV, MIN_GAIN_PP, MIN_RELATIVE_GAIN,
    SEED, STARTS, TOL, ParameterSpec, Parameters,
)
from identification.objective import FloatArray, error_metrics

ResidualFunction = Callable[[Parameters], FloatArray]


def analyze_jacobian(matrix: FloatArray, names: list[str]) -> dict:
    """Report singular values, rank and cosines in the prescribed coordinate scales."""
    singular = np.linalg.svd(matrix, compute_uv=False)
    tolerance = np.finfo(float).eps * max(matrix.shape) * singular[0]
    rank = int(np.sum(singular > tolerance))
    condition = float(singular[0] / singular[-1]) if rank == len(names) else None
    norms = np.linalg.norm(matrix, axis=0)
    unit = np.divide(matrix, norms, out=np.zeros_like(matrix), where=norms > 0)
    cosine = np.clip(unit.T @ unit, -1, 1)
    off_diagonal = np.abs(cosine[np.triu_indices(len(names), k=1)])
    return {
        "coordinates": names, "singular_values": singular.tolist(), "rank": rank,
        "condition_number": condition, "column_cosines": cosine.tolist(),
        "max_abs_off_diagonal_cosine": float(np.max(off_diagonal, initial=0)),
    }


def fit_multistart(
    residuals: ResidualFunction, specs: tuple[ParameterSpec, ...], *, starts: int = STARTS,
    seed: int = SEED, max_nfev: int = MAX_NFEV,
) -> dict:
    """Run bounded least squares and preserve every start, including failed attempts."""
    if starts < 1 or max_nfev < 1:
        raise ValueError("At least one start and evaluation are required.")
    scale = np.array([spec.scale for spec in specs])
    lower = np.array([spec.lower for spec in specs]) / scale
    upper = np.array([spec.upper for spec in specs]) / scale
    nominal = np.array([spec.nominal for spec in specs]) / scale
    names = [spec.name for spec in specs]

    def decode(z: FloatArray) -> Parameters:
        return Parameters(**dict(zip(names, z * scale, strict=True)))

    rng = np.random.default_rng(seed)
    random = lower + (upper - lower) * rng.uniform(0.10, 0.90, (starts - 1, len(specs)))
    attempts = []
    converged = []
    for index, start in enumerate(np.vstack((nominal, random))):
        entry = {"index": index, "initial_parameters": asdict(decode(start))}
        try:
            result = least_squares(
                lambda z: residuals(decode(z)), start, bounds=(lower, upper),
                method="trf", max_nfev=max_nfev, ftol=TOL, xtol=TOL, gtol=TOL,
            )
        except (ValueError, RuntimeError, FloatingPointError) as exc:
            attempts.append({**entry, "success": False, "status": None, "message": str(exc)})
            continue
        near_bound = (np.minimum(result.x - lower, upper - result.x) / (upper - lower)) <= BOUND_FRACTION
        entry.update({
            "parameters": asdict(decode(result.x)), "sse_pp2": float(2 * result.cost),
            **error_metrics(result.fun), "nfev": result.nfev, "njev": result.njev,
            "optimality": float(result.optimality), "status": result.status, "message": result.message,
            "success": bool(result.success), "near_bounds": [name for name, hit in zip(names, near_bound) if hit],
            "active_mask": result.active_mask.tolist(),
        })
        attempts.append(entry)
        if result.success:
            converged.append((entry, result))
    report = {"specs": [asdict(spec) for spec in specs], "starts": attempts, "best": None,
              "minimum_reproduced": False}
    if converged:
        best, result = min(converged, key=lambda item: item[0]["sse_pp2"])
        costs = [entry["sse_pp2"] for entry, _ in converged]
        agreement = max(0.0001, 0.001 * best["sse_pp2"])
        report.update({
            "best": best, "minimum_reproduced": sum(cost - best["sse_pp2"] <= agreement for cost in costs) >= 2,
            "jacobian": analyze_jacobian(result.jac, names), "scaled_jacobian": result.jac.tolist(),
        })
    return report


def diagnose_shape(residuals: ResidualFunction, fit: dict) -> dict:
    """Append local shape derivatives to the fitted Jacobian without refitting them."""
    parameters = Parameters(**fit["best"]["parameters"])
    step = 1e-4
    n_column = (residuals(replace(parameters, hill=parameters.hill + step))
                - residuals(replace(parameters, hill=parameters.hill - step))) / (2 * step)
    e_column = (residuals(replace(parameters, ec50_nmol_per_l=EC50 * (1 + step)))
                - residuals(replace(parameters, ec50_nmol_per_l=EC50 * (1 - step)))) / (2 * step)
    matrix = np.column_stack((np.array(fit["scaled_jacobian"]), n_column))
    coordinates = [*fit["jacobian"]["coordinates"], "hill"]
    return {
        "step": step, "hill_only": analyze_jacobian(matrix, coordinates),
        "hill_and_ec50": analyze_jacobian(np.column_stack((matrix, e_column)), [*coordinates, "relative_ec50"]),
    }


def adequate_jacobian(diagnostic: dict) -> bool:
    """Check the predeclared local rank and collinearity gates."""
    return (diagnostic["rank"] == len(diagnostic["coordinates"])
            and diagnostic["condition_number"] is not None and diagnostic["condition_number"] <= MAX_CONDITION
            and diagnostic["max_abs_off_diagonal_cosine"] < MAX_COSINE)


def selection_checks(reference: dict, complex_fit: dict, added_parameter: str) -> dict[str, bool]:
    """Return auditable calibration-only gates for preferring an extra parameter."""
    if reference["best"] is None or complex_fit["best"] is None:
        return {"converged": False}
    baseline = reference["best"]["rmse_pp"]
    gain = baseline - complex_fit["best"]["rmse_pp"]
    return {
        "converged": True,
        "absolute_improvement": gain >= MIN_GAIN_PP,
        "relative_improvement": gain >= MIN_RELATIVE_GAIN * baseline,
        "both_minima_reproduced": reference["minimum_reproduced"] and complex_fit["minimum_reproduced"],
        "jacobian_adequate": adequate_jacobian(complex_fit["jacobian"]),
        "added_parameter_interior": added_parameter not in complex_fit["best"]["near_bounds"],
    }
