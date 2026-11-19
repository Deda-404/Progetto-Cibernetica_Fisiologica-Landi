"""M09 parameter constraints and pre-fit screening thresholds."""

from dataclasses import dataclass, replace
from typing import Literal

from cibernetica.model import IntegratedModel
from cibernetica.pd import AppetitePD, NormalizedEffect
from cibernetica.pk import PKParameters
from cibernetica.scenarios import (
    EXPLORATORY_EC50_REFERENCE_RATIO, HALL_BASELINE_GAIN, HALL_SEMAGLUTIDE_GAIN,
    STEP_LIFESTYLE_TARGET, reference_exposure_nmol_per_l,
)

Partition = Literal["original", "modified"]
PARTITIONS: tuple[Partition, ...] = ("original", "modified")
SEED = 26009
STARTS = 4
MAX_NFEV = 70
TOL = 1e-8
BOUND_FRACTION = 0.01
MAX_CONDITION = 100.0
MAX_COSINE = 0.98
MIN_GAIN_PP = 0.20
MIN_RELATIVE_GAIN = 0.10
REFERENCE = reference_exposure_nmol_per_l(PKParameters.from_fda_reference())
EC50 = EXPLORATORY_EC50_REFERENCE_RATIO * REFERENCE
M07_ETA = (HALL_BASELINE_GAIN - HALL_SEMAGLUTIDE_GAIN) / HALL_BASELINE_GAIN * (1 + EC50 / REFERENCE)


@dataclass(frozen=True)
class ParameterSpec:
    """Describe one fitted coordinate in physical units and its optimizer scale."""

    name: str
    nominal: float
    lower: float
    upper: float
    scale: float


DEFICIT = ParameterSpec("deficit", 250.0, 0.0, STEP_LIFESTYLE_TARGET, 500.0)
SUPPRESSION = ParameterSpec("suppression", 800.0, 0.0, 1600.0, 1600.0)
GAIN_FRACTION = ParameterSpec("gain_fraction", M07_ETA, 0.0, 0.95, 1.0)
HILL = ParameterSpec("hill", 1.0, 0.5, 3.0, 1.0)
PD0_SPECS = (DEFICIT, SUPPRESSION)
PD1_SPECS = (*PD0_SPECS, GAIN_FRACTION)
HILL_SPECS = (*PD1_SPECS, HILL)


@dataclass(frozen=True)
class Parameters:
    """Store effective lifestyle and PD quantities, with eta scaling the gain asymptote."""

    deficit: float
    suppression: float
    gain_fraction: float = 0.0
    hill: float = 1.0
    ec50_nmol_per_l: float = EC50

    @property
    def gain_reduction_at_reference(self) -> float:
        """Return the gain reduction in kcal/(kg day) at reference concentration."""
        fraction = float(NormalizedEffect(self.ec50_nmol_per_l, self.hill).evaluate(REFERENCE))
        return self.gain_fraction * HALL_BASELINE_GAIN * fraction

    def apply(self, template: IntegratedModel) -> IntegratedModel:
        """Preserve the PK and metabolic parameters while configuring lifestyle and PD."""
        pd = AppetitePD(
            NormalizedEffect(self.ec50_nmol_per_l, self.hill), REFERENCE, self.suppression,
            HALL_BASELINE_GAIN, self.gain_reduction_at_reference,
        )
        return replace(template, pd=pd, lifestyle_deficit_kcal_per_day=self.deficit)


M07 = Parameters(STEP_LIFESTYLE_TARGET, 800.0, M07_ETA)
