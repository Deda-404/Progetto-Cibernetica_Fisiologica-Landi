"""Check exact protocol replays and the boundary between group data and scenarios."""

from dataclasses import replace
import json

import numpy as np
import pytest

from delivery.simulator import preset, simulate
from identification.objective import ROOT


@pytest.mark.parametrize(("model", "benchmark", "protocol"), [
    ("M09", "original/PD0_Emax", "S07-A"),
    ("M09", "original/PD0_Emax", "S07-B"),
    ("M09", "original/PD0_Emax", "S07-C"),
    ("M07", "M07", "S07-B"),
    ("PD1_original", "original/PD1_Emax", "S07-C"),
])
def test_reference_replay_matches_archived_benchmark(model: str, benchmark: str, protocol: str) -> None:
    data = json.loads((ROOT / "results/metrics/clinical_validation.json").read_text(encoding="utf-8"))
    expected = data["benchmark"][benchmark][protocol]["model_recovery"]
    result = simulate(preset(model, protocol))
    for key in ("phase_start_weight_kg", "end_weight_kg", "signed_weight_change_kg"):
        assert result.recovery[key] == pytest.approx(expected[key], abs=1e-8)
    assert len(result.clinical) >= 5
    np.testing.assert_allclose(result.series["weight_kg"],
                               result.series["fat_kg"] + result.series["fat_free_kg"])


def test_custom_lifestyle_has_no_clinical_overlay() -> None:
    default = preset("M09", "S07-C")
    reference = simulate(default)
    custom = simulate(replace(default, lifestyle="ramp12"))
    assert not custom.clinical
    cut = default.phase_week * 7
    assert custom.series["weight_kg"][cut] == pytest.approx(reference.series["weight_kg"][cut])
    assert custom.series["deficit_kcal_per_day"][cut] == pytest.approx(default.deficit)
    assert custom.series["deficit_kcal_per_day"][cut + 84] == 0
    assert custom.series["weight_kg"][cut + 49] < reference.series["weight_kg"][cut + 49]


def test_invalid_timing_and_bmi_are_rejected() -> None:
    default = preset("M07", "S07-B")
    with pytest.raises(ValueError, match="cambio di fase"):
        simulate(replace(default, phase_week=68))
    with pytest.raises(ValueError, match="BMI"):
        simulate(replace(default, baseline_kg=90, height_m=2.0))
