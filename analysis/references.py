"""Read immutable M07 and M09 configurations for the system analysis."""

from dataclasses import dataclass
import json
from pathlib import Path

from cibernetica.model import IntegratedModel
from cibernetica.pd import AppetitePD, NormalizedEffect
from cibernetica.pk import PKParameters
from identification.config import Parameters, Partition
from simulations.weight_regain import FROZEN, treatment_model
from validation.clinical_validation import CALIBRATION, M07_HASHES
from validation.withdrawal_benchmark import JSON_NAME, content_sha256

ARCHIVES = {**{FROZEN / key: value for key, value in M07_HASHES.items()},
            CALIBRATION: "2988c21be7f81ef54006c005c0b1cb691d37e8e72db6b99e7c3982cc880b42aa"}


@dataclass(frozen=True)
class Reference:
    """Frozen PK, PD and lifestyle settings with a named Hall partition."""

    name: str
    partition: Partition
    pk: PKParameters
    pd: AppetitePD
    deficit: float

    def model(self, baseline_kg: float) -> IntegratedModel:
        """Use the historical Hall baseline construction for each group weight."""
        template = treatment_model(baseline_kg, partition=self.partition)
        return IntegratedModel(self.pk, self.pd, template.metabolism, lifestyle_deficit_kcal_per_day=self.deficit)

    @property
    def parameters(self) -> Parameters:
        """Return the PD coordinates used by the calibration objective."""
        return Parameters(self.deficit, self.pd.suppression_at_reference_kcal_per_day,
                          eta(self.pd), self.pd.effect.hill_coefficient, self.pd.effect.ec50_nmol_per_l)


def eta(pd: AppetitePD) -> float:
    """Compute the fractional reduction of gain at saturation."""
    return pd.gain_reduction_asymptote_kcal_per_kg_day / pd.baseline_gain_kcal_per_kg_day


def verify_archives(archives: dict[Path, str] = ARCHIVES) -> dict[str, str]:
    """Compare SHA-256 for line-ending-normalized tracked content."""
    actual = {}
    for path, expected in archives.items():
        actual[path.name] = content_sha256(path)
        if actual[path.name] != expected:
            raise ValueError(f"Frozen archive hash mismatch: {path.name}")
    return actual


def load_references() -> dict[str, Reference]:
    """Read the requested five exact configurations after checking their archives."""
    verify_archives()
    m07 = json.loads((FROZEN / JSON_NAME).read_text(encoding="utf-8"))["protocol"]["models"]["S07-B"]
    calibration = json.loads(CALIBRATION.read_text(encoding="utf-8"))
    pk = PKParameters(**m07["pk"])
    frozen_pd = m07["pd"]
    pd = AppetitePD(NormalizedEffect(**frozen_pd["effect"]),
                    frozen_pd["reference_concentration_nmol_per_l"],
                    frozen_pd["suppression_at_reference_kcal_per_day"],
                    frozen_pd["baseline_gain_kcal_per_kg_day"],
                    frozen_pd["gain_reduction_at_reference_kcal_per_kg_day"])
    results = {"M07": Reference("M07", "original", pk, pd, m07["lifestyle_deficit_kcal_per_day"])}
    selected = calibration["selected"]
    for name, partition, coordinates in (
        ("M09", selected["partition"], selected["parameters"]),
        ("PD1_original", "original", calibration["candidates"]["original"]["PD1_Emax"]["coordinates"]),
        ("PD1_modified", "modified", calibration["candidates"]["modified"]["PD1_Emax"]["coordinates"]),
        ("Hill_modified", "modified", calibration["candidates"]["modified"]["PD1_Hill"]["coordinates"]),
    ):
        parameters = Parameters(**coordinates)
        source = parameters.apply(treatment_model(105.4, partition=partition))
        results[name] = Reference(name, partition, pk, source.pd, parameters.deficit)
    return results
