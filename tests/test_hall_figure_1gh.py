"""Regression of the four Hall (2024) outputs and the partition perturbation."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

from cibernetica.hall_nonlinear import Diet, GLYCOGEN_ENERGY_KCAL_PER_KG
from cibernetica.metabolism import FAT_ENERGY_KCAL_PER_KG, LEAN_ENERGY_KCAL_PER_KG
from simulations.hall_figure_1gh import ORIGINAL, load_reference, reconstruct_baseline, run


def test_observations_are_separate_from_published_simulations() -> None:
    published, observed = load_reference()
    assert {name: len(points) for name, points in published.items()} == {
        "weight": 10, "fat_mass": 15, "intake": 16, "expenditure": 15,
    }
    assert {name: len(points) for name, points in observed.items()} == {"weight": 12, "fat_mass": 1}
    assert observed["fat_mass"][0, 1] == -22.8


def test_modified_forbes_coefficient_changes_partition_without_energy_creation() -> None:
    baseline = reconstruct_baseline(ORIGINAL)
    modified = replace(baseline, forbes_kg=baseline.forbes_kg * 3)
    diet = Diet(2000, 1000)
    derivatives, expenditure = modified.rates(modified.initial_state(), diet)
    assert derivatives[1] / derivatives[0] == pytest.approx(
        modified.forbes_kg / modified.baseline_fat_kg,
    )
    storage_rate = np.dot(
        [FAT_ENERGY_KCAL_PER_KG, LEAN_ENERGY_KCAL_PER_KG, GLYCOGEN_ENERGY_KCAL_PER_KG],
        derivatives[:3],
    )
    assert storage_rate == pytest.approx(diet.energy_kcal_per_day - expenditure)


def test_benchmark_reconstructs_four_outputs_and_reports_bias(tmp_path: Path) -> None:
    metrics = run(tmp_path)
    original = metrics["original"]
    adjusted = metrics["adjusted_reconstruction"]
    errors = original["errors_against_published_original_simulation"]
    assert errors["weight"]["rmse"] == pytest.approx(0.50, abs=0.02)
    assert errors["fat_mass"]["rmse"] == pytest.approx(0.28, abs=0.02)
    assert errors["intake"]["rmse"] == pytest.approx(17.19, abs=0.25)
    assert errors["expenditure"]["rmse"] == pytest.approx(11.56, abs=0.25)
    assert adjusted["derived_rho_kcal_per_kg"] == pytest.approx(8800)
    assert adjusted["derived_epsilon_kcal_per_kg_day"] == pytest.approx(24, abs=0.05)
    assert adjusted["week_68_change"]["fat_mass"] > original["week_68_change"]["fat_mass"] + 7
    assert metrics["diagnostics"]["cross_panel_intake_error_using_step_1_weight"]["mean_signed_error"] > 30
    assert (tmp_path / "figures/hall_figure_1gh.png").is_file()
    assert (tmp_path / "metrics/hall_figure_1gh_residuals.csv").is_file()
