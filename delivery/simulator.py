"""Teaching scenarios using the frozen PK/PD–Hall implementation."""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from math import isfinite

import numpy as np
from scipy.integrate import solve_ivp

from analysis.linearization import check_hall_trajectory
from analysis.references import load_references
from analysis.sensitivity import SIGNALS, with_parameters
from cibernetica.hall_nonlinear import HallMetabolism
from cibernetica.model import IntegratedModel, IntegratedTrajectory, simulate_integrated
from cibernetica.pk import Dose
from cibernetica.scenarios import DAYS_PER_WEEK, nominal_step_doses
from identification.objective import FloatArray
from simulations.weight_regain import EXTENSION_BASELINE_KG, STEP_4_BASELINE_KG, recovery_metrics
from validation.withdrawal_benchmark import COMPARISONS, PROCESSED, curve_for, load_rows

MODEL_NAMES = {"M09": "M09 · PD0/Emax originale", "M07": "M07 · PD1/Emax storico",
               "PD1_original": "M09 · PD1/Emax originale"}
PROTOCOL_NAMES = {"S07-B": "STEP 4 · sospensione", "S07-A": "STEP 4 · prosecuzione",
                  "S07-C": "STEP 1 Extension · sospensione"}
LIFESTYLE_NAMES = {"maintain": "Mantenimento", "stop": "Interruzione", "half": "Metà costante",
                   "ramp4": "Rampa a zero in 4 settimane", "ramp12": "Rampa a zero in 12 settimane"}
RAMP_DAYS = {"ramp4": 28, "ramp12": 84}


@dataclass(frozen=True)
class Settings:
    """Protocol, group baseline and optional scenario parameters."""

    model: str
    protocol: str
    phase_week: int
    end_week: int
    lifestyle: str
    baseline_kg: float
    height_m: float
    baseline_fat_kg: float
    deficit: float
    suppression: float
    eta: float
    ec50: float
    hill: float
    baseline_gain: float


@dataclass(frozen=True)
class Simulation:
    """Daily physiology with observed visits available only for an exact preset."""

    series: dict[str, FloatArray]
    recovery: dict[str, float | None]
    clinical: tuple[dict[str, str], ...] = ()


def preset(model: str, protocol: str) -> Settings:
    """Return a reference configuration using full precision from the archives."""
    definition = COMPARISONS[protocol]
    baseline = EXTENSION_BASELINE_KG if protocol == "S07-C" else STEP_4_BASELINE_KG
    ref = load_references()[model]
    parameters = ref.parameters
    hall = ref.model(baseline).metabolism
    assert isinstance(hall, HallMetabolism)
    return Settings(model, protocol, definition.anchor, definition.end, "stop" if protocol == "S07-C" else "maintain",
                    baseline, 1.70, hall.baseline_fat_kg, parameters.deficit, parameters.suppression,
                    parameters.gain_fraction, parameters.ec50_nmol_per_l, parameters.hill,
                    ref.pd.baseline_gain_kcal_per_kg_day)


def validate(settings: Settings) -> None:
    """Reject unsupported or nonphysical teaching scenarios."""
    if settings.model not in MODEL_NAMES or settings.protocol not in PROTOCOL_NAMES:
        raise ValueError("Configurazione o protocollo sconosciuto.")
    if not 4 <= settings.phase_week < settings.end_week <= 156:
        raise ValueError("Imposta il cambio di fase prima della settimana finale, tra 4 e 156 settimane.")
    if (settings.lifestyle not in LIFESTYLE_NAMES
            or (settings.protocol == "S07-A" and settings.lifestyle != "maintain")):
        raise ValueError("Il protocollo di prosecuzione usa un deficit costante.")
    values = (
        (settings.baseline_kg, 70, 145), (settings.height_m, 1.45, 2.0),
        (settings.baseline_fat_kg, 0.2 * settings.baseline_kg, 0.65 * settings.baseline_kg),
        (settings.deficit, 0, 500), (settings.suppression, 0, 2000),
        (settings.eta, 0, 0.95), (settings.ec50, 25, 110),
        (settings.hill, 0.5, 3), (settings.baseline_gain, 70, 120),
    )
    if not all(isfinite(x) and low <= x <= high for x, low, high in values):
        raise ValueError("Uno dei parametri è fuori dall’intervallo didattico.")
    if not 27 <= settings.baseline_kg / settings.height_m**2 <= 50:
        raise ValueError("Il BMI iniziale deve essere compreso fra 27 e 50 kg/m².")


def sampled_signals(trace: IntegratedTrajectory) -> dict[str, FloatArray]:
    """Expose the daily signals provided by the integrated simulator."""
    return {key: getattr(trace, key) for key in SIGNALS}


def ramp_follow_up(
    model: IntegratedModel, days: FloatArray, start: FloatArray, ramp_days: int,
) -> tuple[dict[str, FloatArray], FloatArray]:
    """Drive the existing Hall RHS with a prescribed linear lifestyle decay."""
    deficit = model.lifestyle_deficit_kcal_per_day * np.clip(1 - days / ramp_days, 0, 1)

    def rhs(day: float, state: FloatArray) -> FloatArray:
        current = model.lifestyle_deficit_kcal_per_day * max(0, 1 - day / ramp_days)
        return replace(model, lifestyle_deficit_kcal_per_day=current).rates(state)

    solution = solve_ivp(rhs, (days[0], days[-1]), start, t_eval=days, method="DOP853",
                         rtol=1e-10, atol=1e-12, max_step=1 / model.pk.absorption_per_day)
    if not solution.success:
        raise RuntimeError(solution.message)
    check_hall_trajectory(model, solution.y)
    hall = model.metabolism
    assert isinstance(hall, HallMetabolism)
    concentration = model.concentration_per_central_mg * solution.y[1]
    _, suppression, gain = model.pd.response(concentration)
    weight = hall.weight_kg(solution.y[2:])
    intake_change = -deficit - suppression - gain * (weight - model.baseline_weight_kg)
    diets = [model._diet(value) for value in intake_change]
    expenditure = np.array([hall.rates(state, diet)[1] for state, diet in zip(solution.y[2:].T, diets, strict=True)])
    if not np.isfinite(expenditure).all() or np.any(expenditure <= 0):
        raise ValueError("Dispendio energetico fuori dominio.")
    fat = solution.y[2]
    return {
        "weight_kg": weight, "concentration_nmol_per_l": concentration, "suppression_kcal_per_day": suppression,
        "gain_kcal_per_kg_day": gain, "intake_kcal_per_day": hall.baseline_diet.energy_kcal_per_day + intake_change,
        "expenditure_kcal_per_day": expenditure, "fat_kg": fat, "fat_free_kg": weight - fat,
    }, deficit


def simulate(settings: Settings) -> Simulation:
    """Replay the scenario without changing any archived model or output file."""
    validate(settings)
    reference = load_references()[settings.model]
    model = reference.model(settings.baseline_kg)
    model = with_parameters(model, {key: getattr(settings, key) for key in
                                    ("deficit", "suppression", "eta", "ec50", "hill", "baseline_gain")})
    model = replace(model, metabolism=replace(model.metabolism, baseline_fat_kg=settings.baseline_fat_kg))
    phase_day = settings.phase_week * DAYS_PER_WEEK
    before = simulate_integrated(model, np.arange(phase_day + 1), nominal_step_doses(settings.phase_week))
    check_hall_trajectory(model, before.states)
    days = np.arange((settings.end_week - settings.phase_week) * DAYS_PER_WEEK + 1, dtype=float)
    doses: Sequence[Dose] = ()
    if settings.protocol == "S07-A":
        doses = [Dose(d.day - phase_day, d.amount_mg) for d in nominal_step_doses(settings.end_week) if d.day >= phase_day]
    if settings.lifestyle in RAMP_DAYS:
        post, deficit = ramp_follow_up(model, days, before.states[:, -1], RAMP_DAYS[settings.lifestyle])
    else:
        effective = settings.deficit * {"maintain": 1, "stop": 0, "half": 0.5}[settings.lifestyle]
        after = simulate_integrated(replace(model, lifestyle_deficit_kcal_per_day=effective), days, doses,
                                    initial_state=before.states[:, -1])
        check_hall_trajectory(model, after.states)
        post, deficit = sampled_signals(after), np.full(days.shape, effective)
    signals = {key: np.r_[value[:-1], post[key]] for key, value in sampled_signals(before).items()}
    signals["week"] = np.arange(len(signals["weight_kg"])) / DAYS_PER_WEEK
    signals["bmi"] = signals["weight_kg"] / settings.height_m**2
    signals["deficit_kcal_per_day"] = np.r_[np.full(phase_day, settings.deficit), deficit]
    signals["weight_change_pct"] = 100 * (signals["weight_kg"] / settings.baseline_kg - 1)
    signals["recovery_kg"] = np.r_[np.full(phase_day, np.nan), post["weight_kg"] - post["weight_kg"][0]]
    summary = recovery_metrics(days, post["weight_kg"], settings.baseline_kg)
    comparison = COMPARISONS[settings.protocol]
    observations = ()
    if settings == preset(settings.model, settings.protocol):
        observations = tuple(curve_for(load_rows(PROCESSED / f"{comparison.file}.csv"), comparison.arm))
    return Simulation(signals, summary, observations)
