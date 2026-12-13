"""Generate the editable oral script and the slide-by-slide source manifest."""

from __future__ import annotations

import json
from math import floor
from pathlib import Path
from typing import Any

from presentation.final_canva.source.oral import REVIEW, questions
from docx import Document
from docx.document import Document as WordDocument
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "presentation/final_canva"
WORK = ROOT / "build/exam"
DATA: dict[str, Any] = json.loads((WORK/"editorial.json").read_text(encoding="utf-8"))
SLIDES: list[dict[str, Any]] = DATA["slides"]
BASE = "89c7fd1535aff96afb885780bc00af72411f8eae"


def page_field(paragraph: Any) -> None:
    """Insert a Word PAGE field in the footer."""
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def setup(doc: WordDocument, heading: str) -> None:
    """Apply the study document page and typography styles."""
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin = Cm(2.7)
    section.bottom_margin = Cm(2.4)
    section.left_margin = section.right_margin = Cm(2.45)
    section.header_distance = Cm(1.35)
    section.footer_distance = Cm(1.35)
    for name, size, bold in (("Normal", 12, False), ("Title", 33, True),
                             ("Heading 1", 26, True), ("Heading 2", 14, True), ("Heading 3", 12, True)):
        style = doc.styles[name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.color.rgb = RGBColor.from_string("151A21")
        style.paragraph_format.space_after = Pt(9 if name=="Normal" else 5)
        style.paragraph_format.space_before = Pt(11 if name.startswith("Heading") else 0)
        if name in ("Title", "Heading 1", "Heading 2"):
            style.paragraph_format.keep_with_next = True
    doc.styles["Normal"].paragraph_format.line_spacing = 1.22
    title_style = doc.styles["Title"]._element.get_or_add_pPr()
    border = title_style.find(qn("w:pBdr"))
    if border is not None:
        title_style.remove(border)
    header = section.header.paragraphs[0]
    run = header.add_run(heading)
    run.font.name = "Arial"
    run.font.bold = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0, 0, 0)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    lead = footer.add_run("Alessio De Dato    /    ")
    lead.font.size = Pt(9)
    lead.font.color.rgb = RGBColor.from_string("536273")
    page_field(footer)
    doc.core_properties.author = "Alessio De Dato"
    doc.core_properties.title = heading


def label(doc: WordDocument, text: str) -> None:
    """Add a compact navigation label."""
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(text)
    run.bold = True
    run.font.color.rgb = RGBColor.from_string("123B70")
    run.font.size = Pt(10)


def reference_url(reference: str) -> str:
    """Resolve a DOI or a regulator’s URL."""
    return reference if reference.startswith("https://") else f"https://doi.org/{reference}"


def source_text(doc: WordDocument, values: list[str]) -> None:
    """Write readable source lines in a compact type size."""
    for value in values:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.paragraph_format.line_spacing = 1.1
        run = paragraph.add_run(value)
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor.from_string("536273")


def timing() -> list[int]:
    """Allocate the 24-minute delivery budget by spoken word count."""
    weights = [len(slide["talk"].split()) for slide in SLIDES]
    exact = [1440*weight/sum(weights) for weight in weights]
    base = [floor(value) for value in exact]
    order = sorted(range(len(base)), key=lambda index: exact[index]-base[index], reverse=True)
    for index in order[:1440-sum(base)]:
        base[index] += 1
    return base


def fmt(seconds: int) -> str:
    """Return minutes and zero-padded seconds."""
    return f"{seconds//60}:{seconds%60:02}"


def write_questions(doc: WordDocument) -> None:
    """Prepare a separate study guide with a one-page review."""
    for index, (topic, (question, answer, source)) in enumerate(questions(DATA["questions"])):
        if index % 3 == 0:
            if index:
                doc.add_page_break()
            label(doc, "DOMANDE E RISPOSTE    /    ALESSIO DE DATO")
            doc.add_paragraph(topic, style="Heading 1")
        doc.add_paragraph(f"{index+1:02d}  {question}", style="Heading 2")
        doc.add_paragraph(answer)
        source_text(doc, [source.replace("; ", " · ")])
    doc.add_page_break()
    doc.add_paragraph("Scheda di ripasso", style="Heading 1")
    for title, body in REVIEW:
        doc.add_paragraph(title, style="Heading 2")
        doc.add_paragraph(body)


def write_documents() -> None:
    """Build the long and stand-alone study documents from one editorial source."""
    doc = Document()
    setup(doc, "Copione di Cibernetica Fisiologica")
    doc.add_paragraph("Copione di Cibernetica Fisiologica", style="Title")
    doc.add_paragraph(SLIDES[0]["title"], style="Heading 2")
    doc.add_paragraph("Alessio De Dato · Università di Pisa")
    doc.add_paragraph("Laurea Magistrale in Ingegneria Robotica e dell’Automazione")
    doc.add_paragraph("Prof. Alberto Landi e Prof. Paolo Piaggi")
    doc.add_paragraph("Esposizione principale", style="Heading 2")
    doc.add_paragraph("Leggi i paragrafi Esposizione in ordine e accompagna formule e grafici con le pause indicate dai tempi. La durata di riferimento è 24 minuti. Gli approfondimenti e il fascicolo di domande sono riservati alla discussione.")
    doc.add_paragraph("Scansione dei 24 minuti", style="Heading 2")
    budget = timing()
    for lo, hi, topic in [(1,5,"Domanda e metodo"),(6,9,"Modelli di Hall"),(10,18,"Modello e dati"),
                          (19,21,"Analisi sistemistica"),(22,31,"Controllo"),(32,36,"Sicurezza e conclusioni")]:
        doc.add_paragraph(f"Slide {lo:02d}–{hi:02d}  ·  {topic}  ·  {fmt(sum(budget[lo-1:hi]))}")
    for index, (slide, seconds) in enumerate(zip(SLIDES,budget,strict=True)):
        doc.add_page_break()
        label(doc, f"SLIDE {index+1:02d} DI {len(SLIDES):02d}     /     TEMPO INDICATIVO {fmt(seconds)}")
        title = "Copertina" if index == 0 else slide["title"]
        doc.add_paragraph(title, style="Heading 1")
        doc.add_paragraph("Obiettivo", style="Heading 2")
        doc.add_paragraph("Inquadrare il tema, la popolazione e il disegno." if index==0 else slide["takeaway"] or title)
        doc.add_paragraph("Esposizione", style="Heading 2")
        doc.add_paragraph(slide["talk"])
        doc.add_paragraph("Approfondimento", style="Heading 2")
        doc.add_paragraph(slide["detail"])
        if index+1 < len(SLIDES):
            doc.add_paragraph("Passaggio", style="Heading 2")
            doc.add_paragraph(f"Slide {index+2:02d} · {SLIDES[index+1]['title']}")
        doc.add_paragraph("Fonti", style="Heading 2")
        exact = [" · ".join((*DATA["bibliography"][key], locator)) for key, locator in slide["refs"]]
        if len(" · ".join(slide["sources"])) < 160:
            source_text(doc, [" · ".join(slide["sources"]), *exact])
        else:
            source_text(doc, slide["sources"] + exact)
    doc.save(OUT/"Copione_Cibernetica_Fisiologica.docx")
    qa = Document()
    setup(qa, "Domande e risposte di Cibernetica Fisiologica")
    write_questions(qa)
    qa.save(OUT/"Domande_e_Risposte_Esame.docx")


def write_manifest() -> None:
    """Trace each slide and derived resource to the base Git snapshot."""
    lines = [
        "# Fonti delle slide", "",
        f"Base scientifica Git `{BASE}`. I risultati M02–M16 si riferiscono ai dati aggregati e alle simulazioni versionate. Le nuove figure riorganizzano gli archivi o ripetono le configurazioni M09 congelate. La mappa PD valuta la legge implementata sul dominio di concentrazione nominale. Ogni punto osservato deriva da una riga disponibile.", "",
        "Le unità del progetto sono giorni, kg, kcal, mg e L. Il tempo dei grafici clinici è espresso in settimane da 7 giorni. Le percentuali ponderali M09 partono dalla settimana 0 del protocollo, i residui STEP 4 M13 usano la settimana 20 e i residui sono in punti percentuali. Per le conversioni e per le definizioni delle visite, si vedano [provenienza dei dati](../../data/processed/README.md), [registro dei parametri](../../docs/parameter_registry.md) e [protocollo](../../docs/identification_protocol.md).", "",
        "## Fonti per slide", "",
    ]
    for index, slide in enumerate(SLIDES,1):
        lines.extend([f"### {index:02d} · {slide['title']}", ""])
        for key, locator in slide["refs"]:
            author, reference = DATA["bibliography"][key]
            lines.append(f"- {author}, {locator}. [{reference if not reference.startswith('https:') else 'Documento'}]({reference_url(reference).replace('<','%3C').replace('>','%3E')})")
        lines.append("- Repository. " + ", ".join(f"[`{name}`](../../{name})" for name in slide["sources"]) + ".")
        if slide.get("assets"):
            lines.append("- Risorse. " + ", ".join(f"[`{name}.png`]({'../../' if name.startswith('results/') else 'assets/'}{name}.png)" for name in slide["assets"]) + ".")
        if slide["equations"]:
            lines.append("- Equazioni. " + ", ".join(f"[`{name}.svg`](assets/{name}.svg)" for name,_ in slide["equations"]) + ".")
        lines.extend([f"- Nota di interpretazione. {slide['detail']}", ""])
    lines += [
        "## Derivazione grafica", "",
        "- Hall, titolazione PK, pannelli del sistema integrato e stabilità periodica riprendono i raster di `results/figures`. Le tre diagnostiche M10 usano direttamente le serie nel JSON archiviato. Il diamante nel grafico d’incertezza indica l’endpoint clinico appaiato dell’Extension riportato in Tab. S1.",
        "- La calibrazione, le durate e la sequenza washout/peso derivano dai PDF M12. I grafici per STEP 4 ed Extension riproducono il simulatore archiviato senza rifit e sovrappongono i marcatori digitalizzati.",
        "- I residui provengono da `clinical_validation_residuals.csv`. Le frequenze derivano da persone con almeno un evento divise per persone del braccio. Le mediane GI provengono dalla Fig. S8 STEP 1.",
        "- Il grafico Stop meno NMPC deriva dai campioni nominali di M16. Si rigenera con `python -m presentation.final_canva.source.tail`. I pannelli M13 e M16 usano direttamente le figure congelate.",
        "- I biomarcatori mantengono unità e natura delle medie. I denominatori e le dispersioni rimangono in `m12_extension_markers.csv`.",
        "- I grafici vettoriali ridisegnati e le formule sono disponibili anche come SVG. Le slide usano PNG incorporati per compatibilità. Schemi e tabelle quantitative rimangono elementi editabili in PowerPoint.",
    ]
    (OUT/"Sources_Manifest.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__ == "__main__":
    write_documents()
    write_manifest()
