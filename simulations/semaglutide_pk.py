"""Simulate a STEP 4 schedule with isolated semaglutide pharmacokinetics."""

import argparse
import csv
import json
from math import log
from pathlib import Path

import matplotlib
import numpy as np
from scipy.integrate import simpson

from cibernetica.pk import (
    Dose,
    PKParameters,
    SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL,
    analytic_pk,
    simulate_pk,
)

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DAYS_PER_WEEK = 7
RUN_IN_WEEKS = 20
TOTAL_WEEKS = 68
MAINTENANCE_DOSE_MG = 2.4
OBSERVED_FILE = (
    Path(__file__).resolve().parents[1] / "data/processed/semaglutide_pk_observed_summary.csv"
)


def study_doses(weeks: int) -> list[Dose]:
    """Generate the nominal weekly injections from the STEP 4 protocol."""
    escalation_mg = (0.25, 0.5, 1.0, 1.7, MAINTENANCE_DOSE_MG)
    return [
        Dose(week * DAYS_PER_WEEK, escalation_mg[min(week // 4, 4)])
        for week in range(weeks)
    ]


def run(output_dir: Path) -> dict[str, dict[str, float]]:
    """Compare continuation with withdrawal and verify the numerical trajectory."""
    parameters = PKParameters.from_fda_reference()
    first_omitted_day = RUN_IN_WEEKS * DAYS_PER_WEEK
    times = np.linspace(0, TOTAL_WEEKS * DAYS_PER_WEEK, TOTAL_WEEKS * DAYS_PER_WEEK * 8 + 1)
    continued_doses = study_doses(TOTAL_WEEKS)
    stopped_doses = study_doses(RUN_IN_WEEKS)
    continued = simulate_pk(parameters, times, continued_doses)
    stopped = simulate_pk(parameters, times, stopped_doses)
    exact = analytic_pk(parameters, times, stopped_doses)
    exact_continued = analytic_pk(parameters, times, continued_doses)
    withdrawal = stopped.concentration_nmol_per_l
    maintenance = continued.concentration_nmol_per_l
    final_week = times >= times[-1] - DAYS_PER_WEEK
    ka = parameters.absorption_per_day
    ke = parameters.elimination_per_day
    theoretical_mean = (
        MAINTENANCE_DOSE_MG / (DAYS_PER_WEEK * parameters.apparent_clearance_l_per_day)
        * 1e6 / SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL
    )
    with OBSERVED_FILE.open(encoding="utf-8", newline="") as handle:
        observed = {row["metric"]: float(row["value"]) for row in csv.DictReader(handle)}

    metrics = {
        "single_dose_theory": {
            "peak_time_days": log(ka / ke) / (ka - ke),
            "elimination_half_life_days": parameters.elimination_half_life_days,
            "auc_2_4_mg_dose_mg_day_per_l": (
                MAINTENANCE_DOSE_MG / parameters.apparent_clearance_l_per_day
            ),
        },
        "repeated_dose_theory": {
            "steady_state_mean_nmol_per_l": theoretical_mean,
        },
        "simulated_step_4_schedule": {
            "last_injection_day_withdrawal": stopped_doses[-1].day,
            "first_omitted_injection_day": first_omitted_day,
            "concentration_at_first_omission_nmol_per_l": float(
                withdrawal[np.searchsorted(times, first_omitted_day)]
            ),
            "concentration_seven_weeks_from_last_dose_nmol_per_l": float(
                withdrawal[np.searchsorted(times, stopped_doses[-1].day + 49)]
            ),
            "final_continuation_week_mean_nmol_per_l": float(
                simpson(maintenance[final_week], x=times[final_week]) / DAYS_PER_WEEK
            ),
            "final_continuation_week_peak_nmol_per_l": float(np.max(maintenance[final_week])),
            "final_continuation_week_trough_nmol_per_l": float(np.min(maintenance[final_week])),
        },
        "numerical_verification": {
            "max_abs_error_central_scaled_mg": max(
                float(np.max(np.abs(stopped.central_scaled_mg - exact.central_scaled_mg))),
                float(np.max(np.abs(continued.central_scaled_mg - exact_continued.central_scaled_mg))),
            ),
            "max_abs_error_depot_mg": max(
                float(np.max(np.abs(stopped.depot_mg - exact.depot_mg))),
                float(np.max(np.abs(continued.depot_mg - exact_continued.depot_mg))),
            ),
        },
        "external_observed_reference": {
            "half_life_hours": observed["terminal_half_life"],
            "steady_state_peak_nmol_per_l": observed["steady_state_peak"],
            "steady_state_auc_0_168h_nmol_hour_per_l": observed["steady_state_auc_0_168h"],
            "steady_state_mean_nmol_per_l_from_auc": observed["steady_state_auc_0_168h"] / 168,
        },
    }
    weeks = times / DAYS_PER_WEEK
    teal, amber = "#006273", "#a45216"
    fig, axes = plt.subplots(
        3, 1, figsize=(9.4, 8.3), layout="constrained",
        height_ratios=[2.0, 1.0, 1.55],
    )
    axes[0].plot(weeks, maintenance, color=teal, label="Prosecuzione")
    axes[0].plot(weeks, withdrawal, color=amber, linestyle="--", label="Sospensione")
    axes[0].set_ylabel("Concentrazione (nmol/L)")
    axes[0].legend(loc="upper left", frameon=False)
    axes[0].set(xlim=(-0.25, 32.25), xticks=np.arange(0, 33, 4))

    dose_weeks = [dose.day / DAYS_PER_WEEK for dose in continued_doses]
    dose_sizes = [dose.amount_mg for dose in continued_doses]
    axes[1].vlines(dose_weeks[:RUN_IN_WEEKS], 0, dose_sizes[:RUN_IN_WEEKS],
                   color="#46576a", linewidth=2, label="Fase comune")
    axes[1].vlines(dose_weeks[RUN_IN_WEEKS:], 0, dose_sizes[RUN_IN_WEEKS:],
                   color=teal, linewidth=2, label="Solo prosecuzione")
    axes[1].set(xlim=(-0.25, 32.25), ylim=(0, 2.8), xticks=np.arange(0, 33, 4))
    axes[1].set_ylabel("Dose (mg)")
    axes[1].set_xlabel("Tempo dall’inizio (settimane)")
    axes[1].legend(loc="upper left", frameon=False, ncols=2, fontsize=9)

    after_omission = times >= first_omitted_day
    elapsed = (times[after_omission] - first_omitted_day) / DAYS_PER_WEEK
    axes[2].semilogy(elapsed, withdrawal[after_omission], color=amber, linewidth=2)
    axes[2].set(xlim=(0, 12), ylim=(0.009, 110))
    axes[2].set_xlabel("Tempo dalla prima dose omessa (settimane)")
    axes[2].set_ylabel("Concentrazione (nmol/L)")
    axes[2].set_title("Eliminazione dopo l’interruzione", loc="left", fontsize=10)
    for axis in axes[:2]:
        axis.axvline(RUN_IN_WEEKS, color="#6f7a83", linestyle=":", linewidth=1)
    for axis in axes:
        axis.grid(axis="y", alpha=0.22)
    fig.suptitle("Farmacocinetica sottocutanea · schema nominale di STEP 4")
    figures = output_dir / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    fig.savefig(figures / "semaglutide_pk.png", dpi=170)
    plt.close(fig)
    metrics_dir = output_dir / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "semaglutide_pk.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    return metrics


def main() -> None:
    """Run the PK simulation and print its metrics."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("results"))
    args = parser.parse_args()
    print(json.dumps(run(args.output_dir), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
