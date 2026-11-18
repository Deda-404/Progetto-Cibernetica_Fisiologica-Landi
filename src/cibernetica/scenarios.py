"""Nominal STEP inputs and explicitly exploratory integrated-model scenarios."""

from dataclasses import dataclass, replace
from typing import Literal

from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.metabolism import LinearParameters, alpha_from_density
from cibernetica.pd import AppetitePD, NormalizedEffect
from cibernetica.pk import Dose, PKParameters, SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL

DAYS_PER_WEEK = 7
STEP_4_RUN_IN_WEEKS = 20
STEP_TREATMENT_WEEKS = 68
EXTENDED_WEEKS = 104
MAINTENANCE_DOSE_MG = 2.4
STEP_1_BASELINE_WEIGHT_KG = 105.4  # STEP 1, Table 1.
HALL_2024_PAL = 1.65  # Hall (2024), Methods.
HALL_BASELINE_GAIN = 95.0  # Hall (2024), Methods.
HALL_SEMAGLUTIDE_GAIN = 49.0  # Hall (2024), Table 1, original partition.
HALL_REFERENCE_SUPPRESSION = 1300.0  # Hall (2024), Table 1, original partition.
HALL_ORIGINAL_LINEAR = LinearParameters(10800.0, 19.0)
HALL_ADJUSTED_DENSITY = 8800.0
STEP_LIFESTYLE_TARGET = 500.0  # Prescribed goal, STEP 1/4 Methods; scenario only.
EXPLORATORY_EC50_REFERENCE_RATIO = 0.75


def nominal_step_doses(weeks: int) -> list[Dose]:
    """Generate the nominal STEP schedule from day zero, excluding the end week."""
    if weeks < 0:
        raise ValueError("The number of treatment weeks cannot be negative.")
    escalation_mg = (0.25, 0.5, 1.0, 1.7, MAINTENANCE_DOSE_MG)
    return [
        Dose(week * DAYS_PER_WEEK, escalation_mg[min(week // 4, 4)])
        for week in range(weeks)
    ]


@dataclass(frozen=True)
class Scenario:
    """A time window and a nominal number of weekly administration events."""

    label: str
    horizon_weeks: int
    treatment_weeks: int

    @property
    def doses(self) -> list[Dose]:
        """Return injections prior to the nominal endpoint."""
        return nominal_step_doses(self.treatment_weeks)


SCENARIOS = {
    "S01": Scenario("Assenza di trattamento", STEP_TREATMENT_WEEKS, 0),
    "S02": Scenario("Schema nominale STEP 1", STEP_TREATMENT_WEEKS, STEP_TREATMENT_WEEKS),
    "S03": Scenario("Prosecuzione esplorativa", EXTENDED_WEEKS, EXTENDED_WEEKS),
    "S04": Scenario("Sospensione dopo run-in STEP 4", STEP_TREATMENT_WEEKS, STEP_4_RUN_IN_WEEKS),
    "S05": Scenario("Confronto con Hall fenomenologico", EXTENDED_WEEKS, EXTENDED_WEEKS),
    "S06": Scenario("Confronto delle ipotesi PD", EXTENDED_WEEKS, EXTENDED_WEEKS),
}


def reference_exposure_nmol_per_l(pk: PKParameters) -> float:
    """Compute mean exposure at the nominal weekly PK steady state."""
    mean_mg_per_l = MAINTENANCE_DOSE_MG / (DAYS_PER_WEEK * pk.apparent_clearance_l_per_day)
    return mean_mg_per_l * (1e6 / SEMAGLUTIDE_MOLAR_MASS_G_PER_MOL)


def exploratory_pd(
    pk: PKParameters, hypothesis: Literal["PD0", "PD1"], *,
    hill_coefficient: float = 1.0, lifestyle_deficit_kcal_per_day: float = 0.0,
) -> AppetitePD:
    """Use Hall's scale at a reference exposure without assigning a clinical EC50."""
    if hypothesis not in ("PD0", "PD1"):
        raise ValueError("Implemented hypotheses are PD0 and PD1.")
    if not 0 <= lifestyle_deficit_kcal_per_day <= HALL_REFERENCE_SUPPRESSION:
        raise ValueError("Lifestyle allocation must lie within the reference intervention.")
    reference = reference_exposure_nmol_per_l(pk)
    reduction = HALL_BASELINE_GAIN - HALL_SEMAGLUTIDE_GAIN if hypothesis == "PD1" else 0.0
    return AppetitePD(
        NormalizedEffect(EXPLORATORY_EC50_REFERENCE_RATIO * reference, hill_coefficient),
        reference,
        HALL_REFERENCE_SUPPRESSION - lifestyle_deficit_kcal_per_day,
        HALL_BASELINE_GAIN,
        reduction,
    )


def hall_reference_models() -> tuple[HallMetabolism, HallMetabolism]:
    """Return the same physiological baseline with the two Forbes coefficients."""
    baseline = HallMetabolism.from_linear_coefficients(
        HALL_ORIGINAL_LINEAR, STEP_1_BASELINE_WEIGHT_KG, HALL_2024_PAL,
    )
    factor = alpha_from_density(HALL_ADJUSTED_DENSITY) / alpha_from_density(
        HALL_ORIGINAL_LINEAR.rho_kcal_per_kg
    )
    return baseline, replace(baseline, forbes_kg=baseline.forbes_kg * factor)
