"""Freeze and compare withdrawal predictions for the STEP protocols."""

import argparse
import csv
from dataclasses import asdict, replace
from itertools import product
import json
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.metabolism import alpha_from_density
from cibernetica.model import IntegratedModel, IntegratedTrajectory, simulate_integrated
from cibernetica.pk import Dose, PKParameters
from cibernetica.scenarios import (
    DAYS_PER_WEEK, HALL_2024_PAL, HALL_ADJUSTED_DENSITY, HALL_ORIGINAL_LINEAR,
    MAINTENANCE_DOSE_MG, STEP_4_RUN_IN_WEEKS, STEP_LIFESTYLE_TARGET,
    STEP_TREATMENT_WEEKS, exploratory_pd, nominal_step_doses,
)

STEP_4_BASELINE_KG = 107.2  # Rubino et al., Table 1, randomized FAS pooled at week 0.
EXTENSION_BASELINE_KG = 105.6  # Wilding et al., Table 1, semaglutide ExAS.
EXTENSION_FOLLOW_UP_WEEKS = 52
COLUMNS = (
    "day", "weight_kg", "concentration_nmol_per_l", "normalized_effect",
    "gain_kcal_per_kg_day", "suppression_kcal_per_day", "intake_kcal_per_day",
    "expenditure_kcal_per_day", "fat_kg", "fat_free_kg", "thermogenesis_kcal_per_day",
    "lifestyle_deficit_kcal_per_day",
)
ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "results" / "predictions"
FloatArray = NDArray[np.float64]


def treatment_model(
    baseline_kg: float, hypothesis: str = "PD1", hill: float = 1, partition: str = "original",
) -> IntegratedModel:
    """Create the locked M06 parameterization with a trial-specific baseline weight."""
    pk = PKParameters.from_fda_reference()
    metabolism = HallMetabolism.from_linear_coefficients(
        HALL_ORIGINAL_LINEAR, baseline_kg, HALL_2024_PAL,
    )
    if partition == "modified":
        factor = alpha_from_density(HALL_ADJUSTED_DENSITY) / alpha_from_density(
            HALL_ORIGINAL_LINEAR.rho_kcal_per_kg,
        )
        metabolism = replace(metabolism, forbes_kg=metabolism.forbes_kg * factor)
    return IntegratedModel(
        pk, exploratory_pd(pk, hypothesis, hill_coefficient=hill,
                           lifestyle_deficit_kcal_per_day=STEP_LIFESTYLE_TARGET),
        metabolism, lifestyle_deficit_kcal_per_day=STEP_LIFESTYLE_TARGET,
    )


def run_in(model: IntegratedModel, weeks: int, *, rtol: float = 1e-9, atol: float = 1e-11) -> IntegratedTrajectory:
    """Integrate the nominal treatment period up to its phase boundary."""
    return simulate_integrated(model, np.arange(weeks * DAYS_PER_WEEK + 1), nominal_step_doses(weeks),
                               rtol=rtol, atol=atol)


def follow_up(
    model: IntegratedModel, before: IntegratedTrajectory, weeks: int, *, continue_drug: bool = False,
    rtol: float = 1e-9, atol: float = 1e-11,
) -> IntegratedTrajectory:
    """Switch phase inputs while retaining every PK and metabolic state."""
    doses = [
        Dose(week * DAYS_PER_WEEK, MAINTENANCE_DOSE_MG) for week in range(weeks)
    ] if continue_drug else []
    return simulate_integrated(
        model, np.arange(weeks * DAYS_PER_WEEK + 1), doses, initial_state=before.states[:, -1],
        rtol=rtol, atol=atol,
    )


def recovery_metrics(
    days: FloatArray, weights: FloatArray, baseline_kg: float,
) -> dict[str, float | None]:
    """Summarize signed change and the first crossing of half the initial loss."""
    start, end = float(weights[0]), float(weights[-1])
    loss, change = baseline_kg - start, end - start
    half_time = None
    if loss > 0:
        crossing = np.flatnonzero(weights >= start + loss / 2)
        if crossing.size:
            j = int(crossing[0])
            fraction = (start + loss / 2 - weights[j - 1]) / (weights[j] - weights[j - 1])
            half_time = float((days[j - 1] - days[0]) + fraction * (days[j] - days[j - 1]))
    return {
        "baseline_weight_kg": baseline_kg,
        "phase_start_weight_kg": start,
        "end_weight_kg": end,
        "prior_weight_loss_kg": loss,
        "signed_weight_change_kg": change,
        "change_pct_of_baseline": 100 * change / baseline_kg,
        "change_pct_of_phase_start": 100 * change / start,
        "pct_of_weight_loss_recovered": 100 * change / loss if loss > 0 else None,
        "mean_weight_change_kg_per_week": DAYS_PER_WEEK * change / (days[-1] - days[0]),
        "days_to_half_regain": half_time,
    }


def phase_summary(
    trajectory: IntegratedTrajectory, model: IntegratedModel,
) -> dict[str, float | None]:
    """Add compartment and driver changes to the recovery metrics."""
    assert trajectory.fat_kg is not None and trajectory.fat_free_kg is not None
    assert trajectory.intake_kcal_per_day is not None
    return {
        **recovery_metrics(trajectory.days, trajectory.weight_kg, model.baseline_weight_kg),
        "fat_change_kg": float(trajectory.fat_kg[-1] - trajectory.fat_kg[0]),
        "fat_free_change_kg": float(trajectory.fat_free_kg[-1] - trajectory.fat_free_kg[0]),
        "week_7_weight_change_kg": float(trajectory.weight_kg[49] - trajectory.weight_kg[0]),
        "start_concentration_nmol_per_l": float(trajectory.concentration_nmol_per_l[0]),
        "week_7_concentration_nmol_per_l": float(trajectory.concentration_nmol_per_l[49]),
        "start_gain_kcal_per_kg_day": float(trajectory.gain_kcal_per_kg_day[0]),
        "week_7_gain_kcal_per_kg_day": float(trajectory.gain_kcal_per_kg_day[49]),
        "start_suppression_kcal_per_day": float(trajectory.suppression_kcal_per_day[0]),
        "week_7_suppression_kcal_per_day": float(trajectory.suppression_kcal_per_day[49]),
        "start_intake_kcal_per_day": float(trajectory.intake_kcal_per_day[0]),
        "peak_first_8_weeks_intake_kcal_per_day": float(np.max(trajectory.intake_kcal_per_day[:57])),
        "start_thermogenesis_kcal_per_day": float(trajectory.states[-1, 0]),
        "week_7_thermogenesis_kcal_per_day": float(trajectory.states[-1, 49]),
    }


def trace_matrix(
    trace: IntegratedTrajectory, day_offset: float, lifestyle_deficit: float,
) -> FloatArray:
    """Export the daily trajectories in the frozen file schema."""
    return np.column_stack((
        trace.days + day_offset, trace.weight_kg, trace.concentration_nmol_per_l,
        trace.normalized_effect, trace.gain_kcal_per_kg_day, trace.suppression_kcal_per_day,
        trace.intake_kcal_per_day, trace.expenditure_kcal_per_day, trace.fat_kg,
        trace.fat_free_kg, trace.states[-1], np.full(trace.days.size, lifestyle_deficit),
    ))


def freeze(directory: Path) -> None:
    """Write predictions without loading any clinical outcomes."""
    curves_file = directory / "weight_regain_frozen.csv"
    summary_file = directory / "weight_regain_frozen.json"
    if curves_file.exists() or summary_file.exists():
        raise FileExistsError("Frozen predictions already exist. Use a separate output directory.")

    study_4_follow = STEP_TREATMENT_WEEKS - STEP_4_RUN_IN_WEEKS
    protocol = {
        "configuration": "PD1/Emax, original partition, no outcome-based fitting",
        "baseline_weights_kg": {"STEP 4": STEP_4_BASELINE_KG, "STEP 1 Extension": EXTENSION_BASELINE_KG},
        "anchor_weeks": {"S07-A": 20, "S07-B": 20, "S07-C": 68},
        "horizon_weeks": {"S07-A": 68, "S07-B": 68, "S07-C": 120},
        "lifestyle_kcal_per_day": {
            "pre_anchor": STEP_LIFESTYLE_TARGET, "S07-A": STEP_LIFESTYLE_TARGET,
            "S07-B": STEP_LIFESTYLE_TARGET, "S07-C": 0,
        },
    }
    primary, variants, counterfactuals = {}, {}, {}
    rows = {}
    for hypothesis, hill, partition in product(("PD0", "PD1"), (1, 2), ("original", "modified")):
        name = f"{hypothesis}_{'Emax' if hill == 1 else 'Hill'}_{partition}"
        is_primary = (hypothesis, hill, partition) == ("PD1", 1, "original")
        branches = {}
        for baseline_kg, treatment_weeks, follow_weeks, labels in (
            (STEP_4_BASELINE_KG, STEP_4_RUN_IN_WEEKS, study_4_follow, ("S07-A", "S07-B")),
            (EXTENSION_BASELINE_KG, STEP_TREATMENT_WEEKS, EXTENSION_FOLLOW_UP_WEEKS, ("S07-C",)),
        ):
            model = treatment_model(baseline_kg, hypothesis, hill, partition)
            before = run_in(model, treatment_weeks)
            for label in labels:
                lifestyle = 0.0 if label == "S07-C" else STEP_LIFESTYLE_TARGET
                after_model = replace(model, lifestyle_deficit_kcal_per_day=lifestyle)
                after = follow_up(after_model, before, follow_weeks, continue_drug=label == "S07-A")
                branches[label] = phase_summary(after, after_model)
                if is_primary:
                    primary[label] = branches[label]
                    offset = before.days[-1]
                    rows[label] = np.vstack((
                        trace_matrix(before, 0.0, STEP_LIFESTYLE_TARGET)[:-1],
                        trace_matrix(after, offset, lifestyle),
                    ))
                    primary[label]["lifestyle_switch_intake_jump_kcal_per_day"] = float(
                        after.intake_kcal_per_day[0] - before.intake_kcal_per_day[-1]
                    )
                if is_primary and label in ("S07-B", "S07-C"):
                    fixed_gain = replace(
                        model.pd, baseline_gain_kcal_per_kg_day=float(before.gain_kcal_per_kg_day[-1]),
                        gain_reduction_at_reference_kcal_per_kg_day=0.0,
                    )
                    no_pd = replace(
                        model.pd, suppression_at_reference_kcal_per_day=0.0,
                        gain_reduction_at_reference_kcal_per_kg_day=0.0,
                    )
                    alternatives = {
                        "hold_gain_at_withdrawal": replace(after_model, pd=fixed_gain),
                        "remove_pd_immediately": replace(after_model, pd=no_pd),
                        "reverse_lifestyle_policy": replace(
                            after_model, lifestyle_deficit_kcal_per_day=STEP_LIFESTYLE_TARGET - lifestyle,
                        ),
                    }
                    counterfactuals[label] = {
                        key: phase_summary(follow_up(candidate, before, follow_weeks), candidate)
                        for key, candidate in alternatives.items()
                    }
                if is_primary:
                    protocol.setdefault("models", {})[label] = asdict(after_model)
        variants[name] = branches

    directory.mkdir(parents=True, exist_ok=True)
    with curves_file.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("scenario", *COLUMNS))
        for label, values in rows.items():
            writer.writerows((label, *row) for row in values)
    with summary_file.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(
            {"protocol": protocol, "primary": primary, "S07-D": variants, "counterfactuals": counterfactuals},
            handle, indent=2, allow_nan=False,
        )
        handle.write("\n")


def main() -> None:
    """Freeze a forecast or compare the existing forecast to clinical observations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--prediction-dir", type=Path, default=FROZEN)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    if args.freeze:
        freeze(args.prediction_dir)
    else:
        from validation.withdrawal_benchmark import run_benchmark

        run_benchmark(args.prediction_dir, args.output_dir)


if __name__ == "__main__":
    main()
