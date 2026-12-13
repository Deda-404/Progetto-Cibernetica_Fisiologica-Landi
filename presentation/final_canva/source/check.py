"""Check Office packages, source links and page renders for the academic delivery."""

from __future__ import annotations

import argparse
import csv
import json
import math
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageDraw, ImageOps
from pypdf import PdfReader

from presentation.final_canva.source.oral import questions

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "presentation/final_canva"
WORK = ROOT / "build/exam"
DECK = "Presentazione_Cibernetica_Fisiologica"
SCRIPT = "Copione_Cibernetica_Fisiologica"
QUESTIONS = "Domande_e_Risposte_Esame"
NS = {
    "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
    "p":"http://schemas.openxmlformats.org/presentationml/2006/main",
    "r":"http://schemas.openxmlformats.org/package/2006/relationships",
}


def read_json(path: Path) -> dict:
    """Read build metadata, including the Windows PowerShell BOM."""
    return json.loads(path.read_text(encoding="utf-8-sig"))


def pptx(path: Path, slides: list[dict]) -> dict[str, int]:
    """Check package integrity, relationships, order, note content and native objects."""
    summary = dict(xml=0, relationships=0, slides=0, media=0, tables=0, pictures=0, notes=0, animated=0)
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = set(archive.namelist())
        summary["media"] = sum(name.startswith("ppt/media/") for name in names)
        for name in names:
            if not name.endswith((".xml",".rels")):
                continue
            part = ET.fromstring(archive.read(name))
            summary["xml"] += 1
            if name.endswith(".rels"):
                parent = name.split("_rels/",1)[0]
                for relation in part:
                    if relation.get("TargetMode") == "External":
                        continue
                    target = unquote(relation.attrib["Target"].split("#",1)[0])
                    joined = target.lstrip("/") if target.startswith("/") else posixpath.normpath(parent+target)
                    assert joined in names, (name, joined)
                    summary["relationships"] += 1
        main = ET.fromstring(archive.read("ppt/presentation.xml"))
        size = main.find("p:sldSz",NS)
        assert size is not None and int(size.attrib["cx"])*9 == int(size.attrib["cy"])*16
        summary["slides"] = len(main.findall("p:sldIdLst/p:sldId",NS))
        assert summary["slides"] == len(slides)
        for index, editorial in enumerate(slides,1):
            slide = ET.fromstring(archive.read(f"ppt/slides/slide{index}.xml"))
            notes = ET.fromstring(archive.read(f"ppt/notesSlides/notesSlide{index}.xml"))
            text = " ".join(n.text or "" for n in notes.findall(".//a:t",NS))
            assert editorial["talk"][:65] in text, (index,"missing speaker notes")
            assert editorial["sources"][0] in text, (index,"missing note provenance")
            visible = " ".join(n.text or "" for n in slide.findall(".//a:t",NS))
            assert f"{index:02d} / {len(slides)}" in visible
            if index != 1:
                assert editorial["title"] in visible, (index,"wrong slide title")
            summary["notes"] += 1
            summary["pictures"] += len(slide.findall(".//p:pic",NS))
            summary["tables"] += len(slide.findall(".//a:tbl",NS))
            summary["animated"] += int(slide.find("p:timing",NS) is not None)
            assert not re.search(r"\b(?:novembre|dicembre)\s+2026\b",visible,re.I), index
    return summary


def pdf(folder: Path, slides: list[dict], suffix: str = '') -> dict[str,int]:
    """Verify the delivered PDF page sequence and the study pagination."""
    deck = PdfReader(folder/f"{DECK}{suffix}.pdf")
    script = PdfReader(folder/f"{SCRIPT}.pdf")
    questions = PdfReader(folder/f"{QUESTIONS}.pdf")
    assert len(deck.pages) == len(slides)
    for index, (page, editorial) in enumerate(zip(deck.pages,slides,strict=True),1):
        width, height = float(page.mediabox.width),float(page.mediabox.height)
        assert abs(width/height-16/9) < 0.001
        text = " ".join(page.extract_text().split())
        assert f"{index:02d} / {len(slides)}" in text, (index,text[-90:])
        if index != 1:
            assert editorial["title"] in text, (index,text[:110])
    script_pages = [" ".join(page.extract_text().split()) for page in script.pages]
    assert all(len(page)>75 for page in script_pages)
    assert all(any(f"SLIDE {i:02d} DI 36" in page for page in script_pages) for i in range(1,37))
    answers = [" ".join(page.extract_text().split()) for page in questions.pages]
    assert all(len(page)>140 for page in answers)
    assert "Scheda di ripasso" in answers[-1]
    assert all(re.search(rf"\b{i:02d}\s", answers[(i-1)//3]) for i in range(1,52))
    return {"deck":len(deck.pages), "script":len(script.pages), "questions":len(questions.pages)}


def get_numbers() -> dict:
    """Check the key published and simulated values used in the deck."""
    metrics = ROOT/"results/metrics"
    fit = read_json(metrics/"calibration.json")
    clinical = read_json(metrics/"clinical_validation.json")
    pk = read_json(metrics/"semaglutide_pk.json")
    original = fit["candidates"]["original"]
    assert fit["selected"]["candidate"] == "PD0_Emax" and fit["selected"]["partition"] == "original"
    assert round(fit["selected"]["parameters"]["deficit"],2) == 412.17
    assert round(fit["selected"]["parameters"]["suppression"]) == 1600
    assert round(pk["single_dose_theory"]["elimination_half_life_days"],2) == 6.70
    assert round(pk["simulated_step_4_schedule"]["concentration_seven_weeks_from_last_dose_nmol_per_l"],3) == 0.758
    table: list[list[float]] = []
    for scenario, m09, m07 in zip(("S07-A","S07-B","S07-C"),(-6.65,6.69,16.74),(-8.87,4.21,17.15),strict=True):
        archives = clinical["benchmark"]
        a = round(archives[clinical["selected_key"]][scenario]["model_recovery"]["signed_weight_change_kg"],2)
        b = round(archives["M07"][scenario]["model_recovery"]["signed_weight_change_kg"],2)
        assert (a,b)==(m09,m07)
        table.append([a,b])
    assert round(table[-1][0]-12,2) == 4.74
    return {"clinical_m09_m07_kg":table, "pk_half_life_days":6.70,
            "calibration_selected":fit["selected"]["candidate"],
            "calibration_candidates":list(original)}


def contact(paths: list[Path], dest: Path, columns: int, cell: tuple[int,int]) -> None:
    """Prepare labeled review mosaics from independent application renders."""
    w, h = cell
    image = Image.new("RGB",(columns*w,math.ceil(len(paths)/columns)*h),"#EDF2F8")
    draw = ImageDraw.Draw(image)
    for i,path in enumerate(paths):
        with Image.open(path) as raw:
            thumb = ImageOps.contain(raw.convert("RGB"), (w-18,h-24))
        x,y = (i%columns)*w,(i//columns)*h
        image.paste(thumb,(x+(w-thumb.width)//2,y+17))
        draw.text((x+8,y+3),path.stem,fill="#123B70")
    image.save(dest,optimize=True)


def images(round_dir: Path, folder: Path) -> None:
    """Render each PDF independently and assemble visual review files."""
    src = sorted((round_dir/"slides").glob("slide-*.png"))
    assert len(src)==36
    contact(src,round_dir/"contact_all.png",5,(370,223))
    for start in range(0,len(src),6):
        contact(src[start:start+6],round_dir/f"slide_review_{start+1:02d}.png",2,(650,382))
    for name in (DECK,SCRIPT,QUESTIONS):
        page_dir = round_dir/name
        page_dir.mkdir(exist_ok=True)
        subprocess.run(["pdftoppm","-r","95","-png",str(folder/f"{name}.pdf"),str(page_dir/"page")],check=True)
        list_pages = sorted(page_dir.glob("page-*.png"),key=lambda p:int(p.stem.split("-")[-1]))
        contact(list_pages,round_dir/f"pdf_{name}.png",5,(315,422) if name!=DECK else (370,223))
        if name!=DECK:
            for start in range(0,len(list_pages),12):
                contact(list_pages[start:start+12],round_dir/f"{name}_{start+1:02d}.png",4,(310,430))


def main() -> None:
    """Report structural issues and create images for manual review."""
    parser=argparse.ArgumentParser()
    parser.add_argument("round",choices=("Draft","Final"))
    parser.add_argument("--skip-images",action="store_true")
    args=parser.parse_args()
    round_dir=WORK/args.round
    folder=OUT if args.round=="Final" else round_dir
    editorial=read_json(WORK/"editorial.json")
    for item in editorial["slides"]:
        assert all((ROOT/source).is_file() for source in item["sources"]), item["title"]
    counts=pptx(folder/f"{DECK}.pptx",editorial["slides"])
    pages=pdf(folder,editorial["slides"])
    short = read_json(WORK/"short.json")["slides"]
    assert len(short) == 15 and len(editorial["slides"]) == 36
    short_package = pptx(folder/f"{DECK}_Sintesi.pptx",short)
    pdf(folder,short,"_Sintesi")
    assert pages["questions"] == 18 and pages["script"] == 37
    numbers=get_numbers()
    with (ROOT/"results/m16/metrics.csv").open(encoding="utf-8") as file:
        nominal = {(r["protocol"],r["policy"]):r for r in csv.DictReader(file) if r["case"]=="nominal"}
    table = editorial["slides"][27]["rows"]
    for row, policy in zip(table, ("Stop","R12","P","OL-0.5","NMPC-0.5"),strict=True):
        expected = [round(float(nominal[group,policy][metric]),2)
                    for group in ("STEP4","Extension") for metric in ("week12_kg","final_kg")]
        assert [float(value.replace("−","-").replace(",",".")) for value in row[1:]] == expected
    count = len(questions(editorial["questions"]))
    assert count == 51
    metrics=read_json(round_dir/"bounds.json")
    metrics.extend(read_json(WORK/(args.round+"Short")/"bounds.json"))
    overflow=[x for x in metrics if (x["textWidth"]>x["shapeWidth"]+1.5 or x["textHeight"]>x["shapeHeight"]+2)]
    summary=dict(package=counts,pdf=pages,numbers=numbers,overflow=overflow,
                 charts=sum(len(item.get("assets",[])) for item in editorial["slides"]),
                 diagrams=sum(item["kind"] in ("architecture","flow","roadmap") for item in editorial["slides"]),
                 short=short_package, questions=count)
    (round_dir/"validation.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    assert not overflow, overflow
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    if not args.skip_images:
        images(round_dir,folder)


if __name__=="__main__":
    main()
