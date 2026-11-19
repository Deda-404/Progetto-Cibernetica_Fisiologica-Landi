"""Generate the M10 analyses without changing frozen model results."""

import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path

import numpy as np

from analysis.identifiability import analyze_identifiability, extended_directions
from analysis.linearization import METABOLIC_SCALES, PK_SCALES
from analysis.periodic_stability import linear_periodic, nonlinear_periodic, one_week
from analysis.references import Reference, load_references, verify_archives
from analysis.sensitivity import PROTOCOLS, lifestyle_paths, local_sensitivity, sample_trace, summarize_withdrawal, withdrawal
from analysis.stability import analyze_equilibrium
from analysis.uncertainty import simulate_ensemble
from identification.objective import ROOT, write_json
from simulations.weight_regain import STEP_4_BASELINE_KG, STEP_TREATMENT_WEEKS, run_in


def dynamics(references: dict[str, Reference]) -> dict:
    """Analyze each frozen configuration at equilibria, periodic dosing and withdrawal."""
    evaluated = {}
    for name, reference in references.items():
        model = reference.model(STEP_4_BASELINE_KG)
        off = replace(model, lifestyle_deficit_kcal_per_day=0)
        equilibrium = {
            "drug_free": analyze_equilibrium(off, 0),
            "deficit_only": analyze_equilibrium(model, 0),
            "clamped_exposure": analyze_equilibrium(model, model.pd.reference_concentration_nmol_per_l),
        }
        periodic = nonlinear_periodic(model)
        last_pre_dose = run_in(model, STEP_TREATMENT_WEEKS).states[:, -1]
        periodic["week_68_distances"] = {
            "pk_inf_scaled": float(np.max(np.abs((last_pre_dose[:2] - periodic["pre_dose_state"][:2]) / PK_SCALES))),
            "metabolic_inf_scaled": float(np.max(np.abs(
                (last_pre_dose[2:] - periodic["pre_dose_state"][2:]) / METABOLIC_SCALES,
            ))),
            "week_68_map_residual_inf_scaled": float(np.max(np.abs(
                (one_week(model, last_pre_dose) - last_pre_dose) / np.r_[PK_SCALES, METABOLIC_SCALES],
            ))),
        }
        recoveries = {}
        for protocol, (baseline, _, _) in PROTOCOLS.items():
            trace, terminal = withdrawal(reference.model(baseline), protocol)
            recoveries[protocol] = {"summary": summarize_withdrawal(trace, terminal),
                                    "weekly": {column: a.tolist() for column, a in sample_trace(trace).items()}}
        evaluated[name] = {"configuration": asdict(reference), "equilibria": equilibrium,
                           "periodic": periodic, "linear_periodic": linear_periodic(model),
                           "withdrawal": recoveries}
    return evaluated


def local(references: dict[str, Reference]) -> dict:
    """Evaluate the local design for the three preregistered configurations."""
    result = {}
    for name in ("M07", "M09", "PD1_original"):
        result[name] = {}
        for protocol, (baseline, _, _) in PROTOCOLS.items():
            result[name][protocol] = local_sensitivity(references[name].model(baseline), protocol)
            print(f"M10 local sensitivity {name}/{protocol} complete", flush=True)
    return result


def main() -> None:
    """Run selected calculations and write independent M10 metrics and plots."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    parser.add_argument("--component", choices=("all", "local", "identifiability", "uncertainty"), default="all")
    parser.add_argument("--components-dir", type=Path)
    parser.add_argument("--reuse-components", action="store_true")
    parser.add_argument("--ensemble-power", type=int, default=6)
    parser.add_argument("--profile-max-nfev", type=int, default=35)
    args = parser.parse_args()
    if (args.component != "all" or args.reuse_components) and not args.components_dir:
        parser.error("Component mode and explicit reuse require --components-dir.")
    if args.components_dir:
        args.components_dir.mkdir(parents=True, exist_ok=True)

    references = load_references()
    factories = {
        "local": lambda: local(references),
        "identifiability": lambda: analyze_identifiability(max_nfev=args.profile_max_nfev),
        "uncertainty": lambda: {
            key: simulate_ensemble(references[key], power=args.ensemble_power) for key in ("M09", "PD1_original")
        },
    }

    def component(name: str) -> dict:
        path = args.components_dir / f"cibernetica-m10-{name}.json" if args.components_dir else None
        if args.reuse_components and path is not None and path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
        result = factories[name]()
        if path is not None:
            write_json(path, result)
        return result

    if args.component != "all":
        component(args.component)
        return
    payload = {
        "frozen_sha256_lf": verify_archives(),
        "protocol": "docs/system_analysis_protocol.md",
        "dynamics": dynamics(references),
        "lifestyle_and_bmi": lifestyle_paths(references["M09"]),
        **{name: component(name) for name in factories},
    }
    payload["identifiability"]["extended_directions"] = extended_directions()
    output = args.output_dir
    (output / "metrics").mkdir(parents=True, exist_ok=True)
    (output / "figures").mkdir(parents=True, exist_ok=True)
    write_json(output / "metrics" / "system_analysis.json", payload)
    from simulations.system_analysis_plots import plot_all

    plot_all(payload, output / "figures")


if __name__ == "__main__":
    main()
