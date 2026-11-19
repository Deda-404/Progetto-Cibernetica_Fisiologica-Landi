"""Verify the M09 objective, parameter domain and bounded estimation."""

from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np
import pytest

from identification.config import HILL_SPECS, PD0_SPECS, PD1_SPECS, Parameters
from identification.fit import fit_multistart
from identification.objective import STEP_ONE, StepObjective, Target, load_step_one
from simulations import calibration
from simulations.weight_regain import treatment_model


def test_step_one_targets_keep_only_the_registered_estimand_proxy() -> None:
    sema, placebo = load_step_one()
    assert (sema.arm, placebo.arm) == ("semaglutide", "placebo")
    assert sema.baseline_kg == pytest.approx(105.4)
    assert sema.weeks[0] == 4
    assert sema.weeks[-1] == 68
    assert sema.counts[-1] == 1059
    assert placebo.counts[-1] == 499
    assert sema.percent_from_baseline[-1] == pytest.approx(-16.9)


def test_step_one_loader_rejects_a_different_denominator(tmp_path: Path) -> None:
    path = tmp_path / STEP_ONE.name
    data = STEP_ONE.read_text(encoding="utf-8").replace(
        "observed_on_treatment,semaglutide,4,0,", "observed_on_treatment,semaglutide,4,20,", 1,
    )
    path.write_text(data, encoding="utf-8")
    with pytest.raises(ValueError, match="Incompatible STEP 1 datum"):
        load_step_one(path)


def test_objective_residuals_use_equal_weights_and_observations_keep_sign() -> None:
    sema, placebo = load_step_one()
    objective = StepObjective((sema, placebo), "original")
    parameters = Parameters(220, 750, 0.6)
    predicted = objective.predict(parameters)
    residuals = objective.residuals(parameters)
    np.testing.assert_allclose(residuals[:11], predicted[0] - sema.percent_from_baseline)
    np.testing.assert_allclose(residuals[11:], predicted[1] - placebo.percent_from_baseline)
    assert np.dot(residuals, residuals) == pytest.approx(sum(np.sum((p - t.percent_from_baseline)**2)
                                                           for p, t in zip(predicted, (sema, placebo))))


def test_recovers_known_parameters_from_the_integrated_model() -> None:
    weeks = (4, 12, 20, 32, 52, 68)
    treatment = Target("semaglutide", 105.4, weeks, np.zeros(len(weeks)))
    placebo = Target("placebo", 105.2, weeks, np.zeros(len(weeks)))
    parameters = Parameters(230.0, 700.0, 0.50)
    treatment_y, placebo_y = StepObjective((treatment, placebo), "original").predict(parameters)
    objective = StepObjective((replace(treatment, percent_from_baseline=treatment_y),
                               replace(placebo, percent_from_baseline=placebo_y)), "original")
    fit = fit_multistart(objective.residuals, PD1_SPECS, starts=2)
    assert fit["minimum_reproduced"]
    recovered = Parameters(**fit["best"]["parameters"])
    assert recovered.deficit == pytest.approx(parameters.deficit, abs=1e-4)
    assert recovered.suppression == pytest.approx(parameters.suppression, abs=1e-4)
    assert recovered.gain_fraction == pytest.approx(parameters.gain_fraction, abs=1e-5)


def test_bounds_cover_nonnegative_suppression_and_feedback_for_all_exposures() -> None:
    concentrations = np.concatenate(([0.0], np.geomspace(1e-9, 1e12, 60)))
    for values in product(*((spec.lower, spec.upper) for spec in HILL_SPECS)):
        parameters = Parameters(*values)
        model = parameters.apply(treatment_model(105.4))
        _, suppression, gain = model.pd.response(concentrations)
        assert np.min(suppression) >= 0
        assert np.min(gain) >= 0.05 * model.pd.baseline_gain_kcal_per_kg_day - 1e-10


def test_starts_are_reproducible_and_limit_is_reported() -> None:
    def residuals(parameters: Parameters) -> np.ndarray:
        return np.array([(parameters.deficit - 600) / 500, (parameters.suppression - 400) / 1600])

    report = fit_multistart(residuals, PD0_SPECS, seed=99)
    assert report == fit_multistart(residuals, PD0_SPECS, seed=99)
    assert report["best"]["parameters"]["deficit"] == pytest.approx(500)
    assert report["best"]["near_bounds"] == ["deficit"]
    assert report["minimum_reproduced"]


def test_failed_convergence_keeps_all_attempts_and_has_no_best() -> None:
    report = fit_multistart(lambda p: np.array([p.deficit, p.suppression]), PD0_SPECS, starts=2, max_nfev=1)
    assert report["best"] is None
    assert not report["minimum_reproduced"]
    assert [row["status"] for row in report["starts"]] == [0, 0]
    assert all("sse_pp2" in row for row in report["starts"])


def test_calibration_reads_only_step_1_csv(monkeypatch: pytest.MonkeyPatch) -> None:
    original_open = Path.open
    reads = []

    def tracked_open(self: Path, *args, **kwargs):
        if self.suffix == ".csv":
            reads.append(self.name)
            assert self == STEP_ONE
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", tracked_open)
    monkeypatch.setattr(calibration, "fit_multistart", lambda *args: {"best": None})
    monkeypatch.setattr(calibration, "predictions", lambda *args: {})
    payload = calibration.calibrate()
    assert reads and set(reads) == {"step_1.csv"}
    assert payload["selected"] is None
