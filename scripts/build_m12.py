"""Build the M12 clinical figures, report and Beamer presentation."""

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess

from scripts.m12_analysis import DATA, EVENT_LABELS, ROOT, csv_rows, summarize_events
from scripts.m12_figures import make_figures

BUILD = ROOT / "build/m12"
SOURCES = (Path("report/relazione_finale.tex"), Path("presentation/esame_finale.tex"))


def risk_table(events: dict, study: str, destination: Path) -> None:
    """Create a compact LaTeX table with participant counts and raw contrasts."""
    rows = []
    for event, row in events[study].items():
        left = f"{row['active_n']}/{row['active_total']} ({row['active_percent']:.1f})".replace(".", ",")
        right = f"{row['control_n']}/{row['control_total']} ({row['control_percent']:.1f})".replace(".", ",")
        delta = f"{row['difference_pp']:+.2f}".replace(".", "{,}")
        lower, upper = (f"{bound:.2f}".replace(".", "{,}") for bound in row["ci95_pp"])
        rows.append(rf"{EVENT_LABELS[event]} & {left} & {right} & ${delta}$ & $[{lower};\,{upper}]$\\")
    destination.write_text("\n".join(rows) + "\n" + r"\bottomrule" + "\n", encoding="utf-8")


def marker_table(destination: Path) -> None:
    """Render the marker-specific ExAS means and observed sample sizes."""
    markers = {(row["marker"], int(row["week"])): row
               for row in csv_rows(DATA / "m12_extension_markers.csv") if row["arm"] == "former_semaglutide"}
    rows = []
    for key, label in (("systolic_bp", "Pressione sistolica (mmHg)"),
                       ("hba1c", r"HbA1c (\%)"), ("triglycerides", "Trigliceridi (mg/dL)")):
        visits = [markers[key, week] for week in (0, 68, 120)]
        cells = [f"{row['mean'].replace('.', ',')} ({row['n']})" for row in visits]
        rows.append(" & ".join([label, *cells]) + r"\\")
    destination.write_text("\n".join(rows) + "\n" + r"\bottomrule" + "\n", encoding="utf-8")


def build(destination: Path) -> None:
    """Compile in an ignored directory and copy only the final two PDFs."""
    BUILD.mkdir(parents=True, exist_ok=True)
    events = summarize_events()
    for study, name in (("STEP 1", "step1"), ("STEP 4", "step4")):
        risk_table(events, study, BUILD / f"{name}_events.tex")
    marker_table(BUILD / "extension_markers.tex")
    make_figures(events, BUILD / "figures")
    # Reuse M11's archived benchmark macros without changing its tracked artifacts.
    from scripts import build_delivery

    build_delivery.BUILD.mkdir(parents=True, exist_ok=True)
    build_delivery.write_values()
    epoch = datetime(2026, 11, 21, tzinfo=timezone.utc).timestamp()
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(int(epoch)), FORCE_SOURCE_DATE="1")
    for source in SOURCES:
        command = ["pdflatex", "-halt-on-error", "-interaction=nonstopmode", "-file-line-error",
                   "-output-directory=build/m12", source.as_posix()]
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        if source.parent.name == "report":
            subprocess.run(["bibtex", f"build/m12/{source.stem}"], cwd=ROOT, env=env, check=True)
            subprocess.run(command, cwd=ROOT, env=env, check=True)
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        target = destination / source.with_suffix(".pdf")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(BUILD / target.name, target)
        print(target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    build(parser.parse_args().output_dir.resolve())
