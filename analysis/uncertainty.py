"""Reproducible Sobol scenario ensembles with explicit parameter dependencies."""

import argparse
from pathlib import Path

import numpy as np
from scipy.stats import qmc, spearmanr

from analysis.references import Reference, eta, load_references
from analysis.sensitivity import PROTOCOLS, sample_trace, summarize_withdrawal, withdrawal, with_parameters
from cibernetica.model import IntegratedModel
from identification.objective import FloatArray, write_json

SEED = 26110
DRIVERS = ("deficit", "suppression_residual", "gain_compensation", "absorption", "clearance_volume",
           "baseline_gain", "forbes", "activity")
OUTPUTS = ("weight_kg", "regain_kg", "concentration_nmol_per_l", "intake_kcal_per_day", "fat_kg", "fat_free_kg")


def sobol_design(power: int, seed: int = SEED) -> FloatArray:
    """Draw nested reproducible prefixes in the preregistered latent coordinates."""
    if power < 1:
        raise ValueError("The Sobol power must be positive.")
    return qmc.Sobol(d=len(DRIVERS), scramble=True, seed=seed).random_base2(m=power)


def map_scenario(model: IntegratedModel, unit: FloatArray, *, modulate: bool) -> dict[str, float]:
    """Map the shared and independent scenario drivers into physiological parameters."""
    d, p, g, ka, clv, k, f, a = 2 * unit - 1
    eta_step = 0.12 * g if modulate else 0.0
    pd = model.pd
    return {
        "deficit": model.lifestyle_deficit_kcal_per_day + 60 * d,
        "suppression": pd.suppression_at_reference_kcal_per_day - 70 * d + 60 * p - 850 * eta_step,
        "eta": eta(pd) + eta_step,
        "absorption_per_day": 24 * (0.0330 + 0.0100 * ka),
        "apparent_clearance_l_per_day": 24 * (0.046 + 0.001 * clv),
        "apparent_volume_l": 10.6 + 0.6 * clv,
        "baseline_gain": pd.baseline_gain_kcal_per_kg_day * (1 + 0.10 * k),
        "forbes_kg": model.metabolism.forbes_kg * (1 + 0.15 * f),
        "activity_kcal_per_kg_day": model.metabolism.activity_kcal_per_kg_day * (1 + 0.10 * a),
    }


def envelope(traces: list[FloatArray]) -> dict[str, list[float]]:
    """Compute the five descriptive statistics for a simulated series."""
    stats = np.quantile(np.stack(traces), [0, 0.05, 0.5, 0.95, 1], axis=0)
    return dict(zip(("min", "q05", "median", "q95", "max"), stats.tolist(), strict=True))


def global_ranks(rows: list[dict], drivers: FloatArray) -> dict:
    """Measure monotonic associations with latent drivers, conditional on this design."""
    metrics = ("end_weight_kg", "signed_weight_change_kg", "days_to_half_regain",
               "final_fat_kg", "final_fat_free_kg", "terminal_reduced_tau_days")
    coefficients = {}
    for metric in metrics:
        available = [row for row in rows if row["metrics"].get(metric) is not None]
        values = np.array([row["metrics"][metric] for row in available])
        if len(values) < 3 or np.ptp(values) < 1e-10:
            coefficients[metric] = {"n": len(values), "spearman": None}
            continue
        inputs = drivers[[row["index"] for row in available]]
        coefficients[metric] = {"n": len(values), "spearman": {
            name: float(spearmanr(inputs[:, i], values).statistic) for i, name in enumerate(DRIVERS)
        }}
    return coefficients


def simulate_ensemble(reference: Reference, *, power: int = 6, seed: int = SEED) -> dict:
    """Propagate a finite design separately through STEP 4 and the Extension."""
    draws = sobol_design(power, seed)
    n = len(draws)
    prefixes = sorted({n, max(2, n // 2), max(2, n // 4)})
    result = {"seed": seed, "n_requested": n, "drivers": list(DRIVERS), "parameter_draws": [],
              "protocols": {}, "reference": reference.name}
    for key, (baseline, _, _) in PROTOCOLS.items():
        model = reference.model(baseline)
        successful, excluded, paths = [], [], []
        time = None
        for index, unit in enumerate(draws):
            parameters = map_scenario(model, unit, modulate=eta(model.pd) > 0)
            if key == next(iter(PROTOCOLS)):
                result["parameter_draws"].append({"index": index, "latent": unit.tolist(), **parameters})
            try:
                trace, after = withdrawal(with_parameters(model, parameters), key)
                summary = summarize_withdrawal(trace, after)
            except (ValueError, RuntimeError, FloatingPointError) as exc:
                excluded.append({"index": index, "reason": str(exc)})
                continue
            paths.append(sample_trace(trace))
            time = paths[-1]["days"].tolist()
            successful.append({"index": index, "metrics": summary})
        if not successful:
            raise RuntimeError(f"No admissible scenario in {reference.name}/{key}.")
        convergence = {}
        for prefix in prefixes:
            subset = [row for row in successful if row["index"] < prefix]
            endpoints = np.array([row["metrics"]["signed_weight_change_kg"] for row in subset])
            stats = np.quantile(endpoints, [0.05, 0.5, 0.95]).tolist() if subset else None
            convergence[str(prefix)] = {"n_admissible": len(subset), "regain_kg_q05_median_q95": stats}
        result["protocols"][key] = {
            "days": time, "successful": successful, "excluded": excluded, "prefix_statistics": convergence,
            "envelopes": {signal: envelope([path[signal] for path in paths]) for signal in OUTPUTS},
            "rank_sensitivity": global_ranks(successful, draws),
        }
        print(f"M10 ensemble {reference.name}/{key}: {len(successful)}/{n}", flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--power", type=int, default=6)
    args = parser.parse_args()
    references = load_references()
    write_json(args.output, {name: simulate_ensemble(references[name], power=args.power)
                            for name in ("M09", "PD1_original")})
