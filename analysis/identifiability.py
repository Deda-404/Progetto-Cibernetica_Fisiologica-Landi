"""Describe STEP 1 cost profiles and sensitivity to the suppression bound."""

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from typing import Callable

import numpy as np
from scipy.linalg import expm
from scipy.optimize import least_squares, minimize_scalar

from analysis.linearization import check_hall_trajectory
from analysis.references import load_references
from cibernetica.model import IntegratedModel, simulate_integrated
from cibernetica.scenarios import DAYS_PER_WEEK, MAINTENANCE_DOSE_MG, nominal_step_doses
from identification.config import EC50, GAIN_FRACTION, PD0_SPECS, PD1_SPECS, REFERENCE, ParameterSpec, Parameters
from identification.objective import FloatArray, StepObjective, load_step_one, write_json
from validation.clinical_validation import CALIBRATION

SUPPRESSION_CEILINGS = (1400.0, 1600.0, 1800.0, 2000.0)
EC50_SPEC = ParameterSpec("ec50_nmol_per_l", EC50, 0.4 * REFERENCE, 1.4 * REFERENCE, REFERENCE)


@dataclass(frozen=True)
class ProfileParameters(Parameters):
    """Allow the registered fixed-gain sensitivity without modifying M09."""

    gain_scale: float = 1.0

    def apply(self, template: IntegratedModel) -> IntegratedModel:
        """Change the baseline gain while keeping its fractional reduction."""
        model = super().apply(template)
        pd = replace(model.pd, baseline_gain_kcal_per_kg_day=model.pd.baseline_gain_kcal_per_kg_day * self.gain_scale,
                     gain_reduction_at_reference_kcal_per_kg_day=self.gain_reduction_at_reference * self.gain_scale)
        return replace(model, pd=pd)


def profiled_fit(
    residuals: Callable[[ProfileParameters], FloatArray], specs: tuple[ParameterSpec, ...],
    seed: ProfileParameters, *, fixed: dict[str, float] | None = None, max_nfev: int = 35,
) -> dict:
    """Optimize nuisance coordinates at fixed values, saving status and raw SSE."""
    fixed = fixed or {}
    free = [spec for spec in specs if spec.name not in fixed]
    scales = np.array([spec.scale for spec in free])
    lower = np.array([spec.lower for spec in free]) / scales
    upper = np.array([spec.upper for spec in free]) / scales
    start = np.clip(np.array([getattr(seed, spec.name) for spec in free]) / scales, lower, upper)

    def decode(z: FloatArray) -> ProfileParameters:
        return replace(seed, **fixed, **dict(zip((spec.name for spec in free), scales * z, strict=True)))

    def objective(z: FloatArray) -> FloatArray:
        return residuals(decode(z))

    # A fixed absolute step in scaled coordinates avoids tiny stencils near zero.
    def jacobian(z: FloatArray) -> FloatArray:
        return np.column_stack([
            (objective(np.minimum(z + direction, upper)) - objective(np.maximum(z - direction, lower)))
            / (min(z[i] + 2e-5, upper[i]) - max(z[i] - 2e-5, lower[i]))
            for i, direction in enumerate(np.eye(z.size) * 2e-5)
        ])

    try:
        fit = least_squares(objective, start, jac=jacobian, bounds=(lower, upper),
                            ftol=1e-7, xtol=1e-7, gtol=1e-7, max_nfev=max_nfev)
    except (ValueError, RuntimeError, FloatingPointError) as exc:
        return {"fixed": fixed, "success": False, "message": str(exc), "sse_pp2": None}
    return {
        "fixed": fixed, "parameters": asdict(decode(fit.x)), "success": bool(fit.success), "status": fit.status,
        "message": fit.message, "nfev": fit.nfev, "sse_pp2": float(2 * fit.cost), "optimality": float(fit.optimality),
        "active_bounds": {spec.name: int(bound) for spec, bound in zip(free, fit.active_mask, strict=True) if bound},
    }


def weak_directions(jacobian: FloatArray) -> dict:
    """Describe numerical rank and the weakest right singular direction."""
    _, singular, right = np.linalg.svd(jacobian, full_matrices=jacobian.shape[0] < jacobian.shape[1])
    rank = int(np.linalg.matrix_rank(jacobian))
    return {"singular_values": singular.tolist(), "rank": rank,
            "condition_number": float(singular[0] / singular[-1]) if rank == jacobian.shape[1] else None,
            "weakest_direction_scaled": right[-1].tolist()}


def peak_periodic_concentration(model: IntegratedModel) -> float:
    """Calculate the nominal steady weekly PK peak before computing a PD0 intake bound."""
    ka, ke = model.pk.absorption_per_day, model.pk.elimination_per_day
    pk_jac = np.array([[-ka, 0.0], [ka, -ke]])
    flow = expm(pk_jac * DAYS_PER_WEEK)
    post = np.linalg.solve(np.eye(2) - flow, [MAINTENANCE_DOSE_MG, 0.0])
    peak = minimize_scalar(lambda t: -(expm(pk_jac * t) @ post)[1],
                           bounds=(0, DAYS_PER_WEEK), method="bounded")
    return float(max(-peak.fun, post[1]) * model.concentration_per_central_mg)


def check_candidate(row: dict, objective: StepObjective) -> None:
    """Record full-grid physical margins for both arms of an exploratory fit."""
    if not row["success"]:
        return
    parameters = ProfileParameters(**row["parameters"])
    margins = {}
    for target, candidate in zip(objective.targets, objective.arm_models(parameters), strict=True):
        weeks = target.weeks[-1]
        doses = nominal_step_doses(weeks) if target.arm == "semaglutide" else []
        try:
            trace = simulate_integrated(candidate, np.arange(weeks * DAYS_PER_WEEK + 1), doses)
            check_hall_trajectory(candidate, trace.states)
        except (ValueError, RuntimeError) as exc:
            row.update({"success": False, "physical_error": f"{target.arm}: {exc}"})
            return
        margins[target.arm] = {
            "min_intake_kcal_day": float(np.min(trace.intake_kcal_per_day)),
            "min_expenditure_kcal_day": float(np.min(trace.expenditure_kcal_per_day)),
            "min_gain_kcal_kg_day": float(np.min(trace.gain_kcal_per_kg_day)),
            "max_concentration_nmol_L": float(np.max(trace.concentration_nmol_per_l)),
        }
    row["physical_by_arm"] = margins
    row["min_intake_kcal_day"] = margins["semaglutide"]["min_intake_kcal_day"]
    row["min_gain_kcal_kg_day"] = margins["semaglutide"]["min_gain_kcal_kg_day"]


def analyze_identifiability(*, max_nfev: int = 35) -> dict:
    """Compute all preregistered profiles and PD0 bound studies using only STEP 1."""
    refs = load_references()
    archive = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    targets = load_step_one()
    scores = {key: StepObjective(targets, key) for key in ("original", "modified")}
    base = ProfileParameters(**asdict(refs["M09"].parameters))
    pd1 = ProfileParameters(**asdict(refs["PD1_original"].parameters))
    model = refs["M09"].model(targets[0].baseline_kg)
    peak = peak_periodic_concentration(model)
    ratio = float(model.pd.effect.evaluate(peak) / model.pd.effect.evaluate(REFERENCE))
    safety_ceiling = (model.metabolism.baseline_diet.energy_kcal_per_day - 500) / ratio
    if max(SUPPRESSION_CEILINGS) >= safety_ceiling:
        raise ValueError("A prospective PD0 bound breaches the nominal intake screen.")
    expanded = tuple(replace(s, upper=2000.0) if s.name == "suppression" else s for s in PD0_SPECS)
    definitions = (
        ("deficit", (300, 375, 425, 500), expanded, base),
        ("suppression", (1200, 1400, 1600, 1800, 2000), expanded, base),
        ("gain_fraction", (0, 0.2, 0.5, 0.8, GAIN_FRACTION.upper), (*expanded, GAIN_FRACTION), pd1),
        ("ec50_nmol_per_l", tuple(x * REFERENCE for x in (0.4, 0.6, 0.75, 1.0, 1.4)),
         (*expanded, GAIN_FRACTION, EC50_SPEC), pd1),
    )
    result = {"source": "STEP 1 observed on-treatment", "max_nfev": max_nfev,
              "peak_nominal_concentration_nmol_L": peak, "worst_case_intake_ceiling_kcal_day": safety_ceiling,
              "profiles": {}, "bound_scenarios": [], "jacobians": {}}
    for coordinate, grid, specs, start in definitions:
        rows = []
        for value in grid:
            row = profiled_fit(scores["original"].residuals, specs, start, fixed={coordinate: value},
                               max_nfev=max_nfev)
            check_candidate(row, scores["original"])
            rows.append(row)
        result["profiles"][coordinate] = rows
        print(f"M10 profile {coordinate} complete", flush=True)

    for partition, gain_scale in (("original", 1.0), ("modified", 1.0), ("original", 0.9), ("original", 1.1)):
        for ceiling in SUPPRESSION_CEILINGS:
            specs = (PD0_SPECS[0], replace(PD0_SPECS[1], upper=ceiling))
            row = profiled_fit(scores[partition].residuals, specs, replace(base, gain_scale=gain_scale),
                               max_nfev=max_nfev)
            check_candidate(row, scores[partition])
            result["bound_scenarios"].append({"partition": partition, "gain_scale": gain_scale,
                                              "suppression_ceiling": ceiling, **row})
        print(f"M10 bounds {partition} gain {gain_scale} complete", flush=True)

    for partition, candidates in archive["candidates"].items():
        result["jacobians"][partition] = {
            name: {"coordinates": fit["jacobian"]["coordinates"], "cosines": fit["jacobian"]["column_cosines"],
                   **weak_directions(np.array(fit["scaled_jacobian"]))}
            for name, fit in candidates.items() if "scaled_jacobian" in fit
        }
        result["jacobians"][partition]["shape_diagnostics"] = archive["selection_by_partition"][partition]["shape_diagnostics"]
    if set(result["profiles"]) != {spec.name for spec in (*PD1_SPECS, EC50_SPEC)}:
        raise RuntimeError("Incomplete profile configuration.")
    return result


def extended_directions() -> dict:
    """Resolve the weakest direction including locally perturbed Hill and EC50 columns."""
    archive = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    targets = load_step_one()
    outputs = {}
    for partition in ("original", "modified"):
        fit = archive["candidates"][partition]["PD1_Emax"]
        parameters = Parameters(**fit["coordinates"])
        residuals = StepObjective(targets, partition).residuals
        h = 1e-4
        shape_columns = []
        for name, scale in (("hill", 1.0), ("ec50_nmol_per_l", parameters.ec50_nmol_per_l)):
            value = getattr(parameters, name)
            shape_columns.append(
                (residuals(replace(parameters, **{name: value + h * scale}))
                 - residuals(replace(parameters, **{name: value - h * scale}))) / (2 * h),
            )
        jac = np.column_stack((np.array(fit["scaled_jacobian"]), *shape_columns))
        outputs[partition] = {
            "coordinates": [*fit["jacobian"]["coordinates"], "hill", "relative_ec50"],
            **weak_directions(jac),
        }
    return outputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-nfev", type=int, default=35)
    args = parser.parse_args()
    write_json(args.output, analyze_identifiability(max_nfev=args.max_nfev))
