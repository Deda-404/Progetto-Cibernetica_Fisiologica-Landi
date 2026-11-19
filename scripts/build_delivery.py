"""Compile the delivery PDFs using the archived numerical benchmarks."""

import argparse
import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from scripts.delivery_figures import make_figures

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "build/m11"
SOURCES = (
    Path("docs/block_diagrams/schema_m11.tex"),
    Path("report/relazione.tex"),
    Path("report/one-page.tex"),
    Path("presentation/esame.tex"),
    Path("presentation/esame-breve.tex"),
)


def write_values() -> None:
    """Write LaTeX macros for the headline values in the frozen results."""
    metrics = ROOT / "results/metrics"
    pk, calibration, validation, system = (
        json.loads((metrics / (name + ".json")).read_text(encoding="utf-8"))
        for name in ("semaglutide_pk", "calibration", "clinical_validation", "system_analysis")
    )
    selected = calibration["selected"]["parameters"]
    candidates = calibration["candidates"]["original"]
    dynamics = system["dynamics"]["M09"]
    radius = dynamics["periodic"]["reduced_monodromy"]["spectral_radius"]
    tau = dynamics["withdrawal"]["Extension"]["summary"]["terminal_reduced_tau_days"]
    benchmark = validation["benchmark"][validation["selected_key"]]
    values = {
        "PKHalf": (pk["single_dose_theory"]["elimination_half_life_days"], 2),
        "MZeroNineRMSE": (candidates["PD0_Emax"]["metrics"]["rmse_pp"], 3),
        "MZeroSevenRMSE": (candidates["M07"]["metrics"]["rmse_pp"], 3),
        "ComparatorRMSE": (candidates["PD1_Emax"]["metrics"]["rmse_pp"], 3),
        "MZeroNineDeficit": (selected["deficit"], 2),
        "MZeroNineSuppression": (selected["suppression"], 0),
        "MetabolicTau": (tau, 1),
        "WeeklyRadius": (radius, 5),
    }
    for scenario, suffix in (("S07-A", "FourA"), ("S07-B", "FourB"), ("S07-C", "Extension")):
        series = benchmark[scenario]
        endpoints = series["comparison"]["published_endpoints"]
        endpoint = next(
            item for item in endpoints
            if item["unit"] == "kg" and item["week"] == series["comparison"]["end_week"]
            and item["reference_week"] == series["comparison"]["anchor_week"]
            and item["series"] != "trial_product"
        )
        values[f"Regain{suffix}"] = (series["model_recovery"]["signed_weight_change_kg"], 2)
        values[f"Observed{suffix}"] = (endpoint["observed"], 2)
    macros = []
    for key, (value, digits) in values.items():
        number = f"{value:.{digits}f}".replace(".", "{,}")
        macros.append(f"\\newcommand{{\\{key}}}{{{number}}}")
    (BUILD / "values.tex").write_text("\n".join(macros) + "\n", encoding="ascii")


def compile_pdfs(destination: Path) -> None:
    """Render every PDF and copy it into its repository-relative location."""
    BUILD.mkdir(parents=True, exist_ok=True)
    write_values()
    make_figures(ROOT / "results/metrics", BUILD)
    epoch = datetime(2026, 11, 19, tzinfo=timezone.utc).timestamp()
    env = dict(os.environ, SOURCE_DATE_EPOCH=str(int(epoch)), FORCE_SOURCE_DATE="1")
    for source in SOURCES:
        target = destination / source.with_suffix(".pdf")
        target.parent.mkdir(parents=True, exist_ok=True)
        command = [
            "pdflatex", "-halt-on-error", "-interaction=nonstopmode", "-file-line-error",
            "-output-directory=build/m11", source.as_posix(),
        ]
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        if source.stem == "relazione":
            subprocess.run(["bibtex", "build/m11/relazione"], cwd=ROOT, env=env, check=True)
            subprocess.run(command, cwd=ROOT, env=env, check=True)
        subprocess.run(command, cwd=ROOT, env=env, check=True)
        shutil.copyfile(BUILD / target.name, target)
        print(target, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT)
    compile_pdfs(parser.parse_args().output_dir.resolve())
