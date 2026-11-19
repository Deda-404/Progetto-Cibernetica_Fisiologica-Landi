"""Verify the separation of calibration, external scoring and the M07 archive."""

import json
from pathlib import Path

import numpy as np
import pytest

from identification.config import M07
from simulations.weight_regain import FROZEN, ROOT
from validation.clinical_validation import (
    ANCHORED, CALIBRATION, M07_HASHES, NATIVE, content_sha256, forecast_protocols, run_validation,
)
from validation.withdrawal_benchmark import CSV_NAME, load_rows


def test_frozen_m07_content_and_benchmark_are_preserved() -> None:
    assert {name: content_sha256(FROZEN / name) for name in M07_HASHES} == M07_HASHES
    legacy = json.loads((ROOT / "results/metrics/weight_regain.json").read_text(encoding="utf-8"))
    assert legacy["frozen_sha256_lf"] == M07_HASHES
    traces, summaries, _ = forecast_protocols(M07, "original")
    archived = load_rows(FROZEN / CSV_NAME)
    for label, (days, weights) in traces.items():
        rows = [row for row in archived if row["scenario"] == label]
        np.testing.assert_array_equal(days, [float(row["day"]) for row in rows])
        np.testing.assert_allclose(weights, [float(row["weight_kg"]) for row in rows], atol=1e-8, rtol=0)
        assert summaries[label]["signed_weight_change_kg"] == pytest.approx(legacy["primary"][label]["signed_weight_change_kg"])


def test_external_scoring_uses_saved_choice_and_separate_axes(tmp_path: Path) -> None:
    run_validation(CALIBRATION, tmp_path)
    output = json.loads((tmp_path / "metrics/clinical_validation.json").read_text(encoding="utf-8"))
    archive = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    assert output["selected_configuration"] == archive["selected"]
    assert output["calibration_sha256_lf"] == content_sha256(CALIBRATION)
    assert {"M07", "original/PD0_Emax", "original/PD1_Emax"} <= output["benchmark"].keys()
    selected = output["benchmark"][output["selected_key"]]
    for label, scenario in selected.items():
        comparison = scenario["comparison"]
        assert comparison["n_scored_visits"] == (4 if label == "S07-C" else 7)
        assert {"bias_pp", "max_abs_error_pp", "end_residual_pp"} <= comparison[NATIVE].keys()
        assert comparison[NATIVE]["end_residual_pp"] == pytest.approx(
            comparison[ANCHORED]["end_residual_pp"] + comparison["anchor_residual_pp"],
        )
        archived = output["benchmark"]["M07"][label]["comparison"][ANCHORED]["rmse_pp"]
        assert scenario["delta_vs_m07"][ANCHORED]["rmse_pp"] == pytest.approx(comparison[ANCHORED]["rmse_pp"] - archived)
    assert (tmp_path / "figures/clinical_validation.png").is_file()
