"""STEP 1 observed on-treatment target and equal-weight residual function."""

import csv
from dataclasses import dataclass, field, replace
import json
from pathlib import Path
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from cibernetica.model import IntegratedModel, simulate_integrated
from cibernetica.scenarios import DAYS_PER_WEEK, nominal_step_doses
from identification.config import Parameters, Partition
from simulations.weight_regain import treatment_model

ROOT = Path(__file__).resolve().parents[1]
STEP_ONE = ROOT / "data" / "processed" / "step_1.csv"
DOI = "10.1056/NEJMoa2032183"
VISITS = (4, 8, 12, 16, 20, 28, 36, 44, 52, 60, 68)
FloatArray = NDArray[np.float64]
Arm = Literal["semaglutide", "placebo"]


@dataclass(frozen=True)
class Target:
    """A within-arm series in percentage units relative to observed baseline."""

    arm: Arm
    baseline_kg: float
    weeks: tuple[int, ...]
    percent_from_baseline: FloatArray
    counts: tuple[int, ...] = ()


def load_step_one(path: Path = STEP_ONE) -> tuple[Target, Target]:
    """Validate source, series, visit grid, denominator, units and digitization."""
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    def load_arm(arm: Arm, expected_kg: float, randomized_n: int) -> Target:
        own = [row for row in rows if row["arm"] == arm]
        baseline, = (row for row in own if row["series"] == "observed_weight")
        if (baseline["doi"] != DOI or baseline["source"] != "Table 1 p. 992"
                or baseline["unit"] != "kg" or baseline["week"] != "0"
                or int(baseline["n"]) != randomized_n or float(baseline["value"]) != expected_kg):
            raise ValueError(f"Unexpected STEP 1 baseline for {arm}.")
        visits = sorted(
            (row for row in own if row["series"] == "observed_on_treatment"), key=lambda r: int(r["week"]),
        )
        if tuple(int(row["week"]) for row in visits) != (0, *VISITS):
            raise ValueError(f"Unexpected STEP 1 visit grid for {arm}.")
        for row in visits:
            percent = float(row["value"])
            y_coordinate = float(row["y_px"])
            graphical = -18 * (y_coordinate - 743) / (1050 - 743)
            if (row["doi"] != DOI or row["source"] != "Fig. 1B p. 994" or row["unit"] != "percent"
                    or row["reference_week"] != "0" or not 0 < int(row["n"]) <= randomized_n
                    or float(row["reading_uncertainty_pp"]) != 0.2 or not np.isfinite(graphical)
                    or not np.isfinite(percent) or abs(percent - graphical) > 0.05001):
                raise ValueError(f"Incompatible STEP 1 datum at week {row['week']} for {arm}.")
        if float(visits[0]["value"]) != 0 or int(visits[0]["n"]) != randomized_n:
            raise ValueError(f"Unexpected STEP 1 origin for {arm}.")
        return Target(arm, expected_kg, VISITS, np.array([float(row["value"]) for row in visits[1:]]),
                      tuple(int(row["n"]) for row in visits[1:]))

    return load_arm("semaglutide", 105.4, 1306), load_arm("placebo", 105.2, 655)


@dataclass
class StepObjective:
    """Compute joint semaglutide/placebo residuals with the same effective deficit."""

    targets: tuple[Target, Target]
    partition: Partition
    _templates: tuple[IntegratedModel, IntegratedModel] = field(init=False, repr=False)
    _last_placebo: tuple[tuple[float, float], FloatArray] | None = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        if tuple(target.arm for target in self.targets) != ("semaglutide", "placebo"):
            raise ValueError("Provide the semaglutide and placebo targets in that order.")
        semaglutide, placebo = self.targets
        self._templates = (treatment_model(semaglutide.baseline_kg, partition=self.partition),
                           treatment_model(placebo.baseline_kg, partition=self.partition))

    def arm_models(self, parameters: Parameters) -> tuple[IntegratedModel, IntegratedModel]:
        """Apply the shared physiology to both arms and remove the placebo drug effects."""
        active_model, control_model = self._templates
        placebo_parameters = replace(parameters, suppression=0.0, gain_fraction=0.0)
        return parameters.apply(active_model), placebo_parameters.apply(control_model)

    def predict(self, parameters: Parameters) -> tuple[FloatArray, FloatArray]:
        """Predict the two visit trajectories without interpolation or implicit reweighting."""
        active, control = self.targets
        active_model, control_model = self.arm_models(parameters)
        treatment = simulate_integrated(
            active_model, np.asarray(active.weeks) * DAYS_PER_WEEK,
            nominal_step_doses(active.weeks[-1]),
        )
        # With a fixed metabolic template and zero exposure, only these inputs affect placebo.
        placebo_key = (control_model.lifestyle_deficit_kcal_per_day, control_model.pd.baseline_gain_kcal_per_kg_day)
        if self._last_placebo is None or self._last_placebo[0] != placebo_key:
            placebo = simulate_integrated(
                control_model, np.asarray(control.weeks) * DAYS_PER_WEEK, [],
            )
            self._last_placebo = placebo_key, 100 * (placebo.weight_kg / control.baseline_kg - 1)
        return 100 * (treatment.weight_kg / active.baseline_kg - 1), self._last_placebo[1]

    def residuals(self, parameters: Parameters) -> FloatArray:
        """Return model minus observation in pp, stacking arms with unit weights."""
        return np.concatenate([
            predicted - target.percent_from_baseline
            for predicted, target in zip(self.predict(parameters), self.targets, strict=True)
        ])


def error_metrics(residuals: FloatArray) -> dict[str, float]:
    """Summarize signed residuals with equal weights."""
    return {
        "rmse_pp": float(np.sqrt(np.mean(residuals**2))),
        "mae_pp": float(np.mean(np.abs(residuals))),
        "bias_pp": float(np.mean(residuals)),
        "max_abs_error_pp": float(np.max(np.abs(residuals))),
        "end_residual_pp": float(residuals[-1]),
    }


def write_json(path: Path, payload: dict) -> None:
    """Save strict, UTF-8 JSON with consistent newlines."""
    path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
