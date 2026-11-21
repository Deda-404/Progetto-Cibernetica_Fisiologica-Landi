"""Summarize M12 event counts without pooling studies or imputing follow-up."""

import argparse
import csv
import json
from math import hypot, sqrt
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
OUTPUT = ROOT / "results/m12"
COMMON = ("nausea", "diarrhea", "vomiting", "constipation")
EVENT_LABELS = {
    "nausea": "Nausea", "diarrhea": "Diarrea", "vomiting": "Vomito", "constipation": "Stipsi",
    "dyspepsia": "Dispepsia", "abdominal_pain": "Dolore addominale", "all_gi": "Qualsiasi evento GI",
    "serious_ae": "Eventi seri", "gallbladder": "Disturbi della colecisti", "pancreatitis": "Pancreatite acuta",
    "discontinuation_any": "Interruzione per EA", "discontinuation_gi": "Interruzione per EA GI",
}
DESIGNS = {
    "STEP 1": (1306, 655, "10.1056/NEJMoa2032183"),
    "STEP 4": (535, 268, "10.1001/jama.2021.3224"),
}
Z95 = NormalDist().inv_cdf(0.975)


def csv_rows(path: Path) -> list[dict[str, str]]:
    """Read a table of transcribed published aggregate data."""
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def wilson(count: int, total: int) -> tuple[float, float]:
    """Return a two-sided 95% score interval for an observed proportion."""
    if total <= 0 or not 0 <= count <= total:
        raise ValueError("The participant count must be within a positive denominator.")
    p = count / total
    correction = Z95**2 / total
    center = (p + correction / 2) / (1 + correction)
    half_width = Z95 * sqrt(p * (1 - p) / total + correction / (4 * total)) / (1 + correction)
    return max(0.0, center - half_width), min(1.0, center + half_width)


def risk_difference(active: int, n_active: int, control: int, n_control: int) -> dict:
    """Compute the raw participant risk difference with Newcombe's interval."""
    la, ua = wilson(active, n_active)
    lc, uc = wilson(control, n_control)
    a, c = active / n_active, control / n_control
    difference = a - c
    return {
        "active_percent": 100 * a,
        "control_percent": 100 * c,
        "difference_pp": 100 * difference,
        "ci95_pp": [100 * (difference - hypot(a - la, uc - c)), 100 * (difference + hypot(ua - a, c - lc))],
    }


def summarize_events(path: Path = DATA / "m12_adverse_events.csv") -> dict:
    """Keep denominators, observation windows and all rows available for audit."""
    results: dict[str, dict] = {study: {} for study in DESIGNS}
    for row in csv_rows(path):
        study, event = row["study"], row["event"]
        totals = DESIGNS[study]
        active, n_active, control, n_control = (int(row[key]) for key in
                                                ("active_n", "active_total", "control_n", "control_total"))
        if (n_active, n_control, row["doi"]) != totals or event in results[study] or not row["locator"]:
            raise ValueError(f"Inconsistent or repeated source row for {study}/{event}.")
        expected_window = (
            "on_treatment_49d" if study == "STEP 1" else
            "randomized_end_of_treatment_form" if event == "discontinuation_any" else "randomized_on_treatment_49d"
        )
        if row["window"] != expected_window:
            raise ValueError(f"Unexpected observation window for {study}/{event}.")
        episode_data = {}
        for arm, people in (("active", active), ("control", control)):
            episodes = row[f"{arm}_episodes"]
            rate = row[f"{arm}_rate_100py"]
            duration = row[f"{arm}_median_days"]
            if episodes and int(episodes) < people:
                raise ValueError(f"Fewer episodes than participants for {study}/{event}/{arm}.")
            episode_data.update({
                f"{arm}_episodes": int(episodes) if episodes else None,
                f"{arm}_rate_100py": float(rate) if rate else None,
                f"{arm}_median_days": int(duration) if duration else None,
            })
        results[study][event] = {
            **row, "active_n": active, "active_total": n_active, "control_n": control, "control_total": n_control,
            **episode_data,
            **risk_difference(active, n_active, control, n_control),
        }
    return results


def main() -> None:
    """Write derived metrics and regenerate the research figures."""
    from scripts.m12_figures import make_figures

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT)
    args = parser.parse_args()
    events = summarize_events()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "adverse_events.json").write_text(
        json.dumps({
            "method": "Raw risk difference in percentage points with Newcombe hybrid Wilson pointwise 95% CI.",
            "sign": "STEP 1 active minus placebo. STEP 4 continuation minus switch to placebo.",
            "studies": events,
        }, indent=2, allow_nan=False) + "\n", encoding="utf-8",
    )
    make_figures(events, args.output_dir / "figures")


if __name__ == "__main__":
    main()
