"""Assemble the oral examination guide from the two existing question sets."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
Question = tuple[str, str, str]


def math_text(match: re.Match[str]) -> str:
    """Convert the small set of inline symbols in the versioned M15 notes."""
    value = match[1]
    for token, symbol in {
        r"\dot{\Delta L}": "d(ΔL)/dt", r"\dot F": "dF/dt", r"\dot Q": "dQ/dt",
        r"\dot x": "dx/dt", r"\Delta ": "Δ", r"\theta": "θ", r"\gamma": "γ",
        r"\delta ": "δ", r"\int_a^b": "∫[a,b]", r"\,": " ", r"\sum": "Σ",
        r"\cdot": " × ", r"\arg\min": "arg min", r"\log": " ln", r"\Phi": "Φ",
        "10^{10}": "10¹⁰", "10^{-8}": "10⁻⁸", "10^8": "10⁸", "10^5": "10⁵",
        "^{−1}": "⁻¹", "^{-1}": "⁻¹", "^2": "²", "^3": "³", "^*": "*",
        "_{i+1}": "(i+1)", "_{k+1}": "(k+1)", "_{sv}": "sv", "_{50}": "₅₀",
        "_0": "₀", "_i": "ᵢ", "_k": "ₖ", "_j": "ⱼ", "^-": "⁻",
    }.items():
        value = value.replace(token, symbol)
    if "\\" in value or "{" in value:
        raise ValueError(value)
    return value


def questions(old: list[list[str]]) -> list[tuple[str, Question]]:
    """Group questions by subject and keep all 27 control questions exactly once."""
    source = "docs/control_exam_defense.md"
    control = {}
    for line in (ROOT / source).read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"\*\*(\d+)\. (.*?)\*\* (.+)", line)
        if match:
            number, title, answer = match.groups()
            control[int(number)] = (title, re.sub(r"\$(.*?)\$", math_text, answer), f"{source} · domanda {number}")
    assert set(control) == set(range(1, 28))
    historic = {i: (q, a, ref) for i, (q, a, ref) in enumerate(old, 1)}
    historic[28] = ("Come si dimostra la simmetria PK/PD?",
                    "Moltiplico V e CL per s positivo. Il rapporto non cambia, quindi le quantità restano uguali e C diventa C/s. "
                    "Con K′ = K/s ottengo z(C/s,K/s) = z(C,K). Tengo Cᵣ fisso e moltiplico Pᵣ per z(Cᵣ,K′)/z(Cᵣ,K). "
                    "Nella risposta normalizzata il fattore si semplifica. P, apporto e peso coincidono per qualsiasi calendario comune.",
                    "Relazione §6.3 · M14, D")
    historic[29] = ("Che cosa isola l’ablazione del washout?",
                    "A stato iniziale comune B spegne subito la risposta PD e A la lascia decadere. A 24 e 28 settimane di STEP 4 "
                    "la riduzione di RMSE è 2,309 − 1,132 = 1,177 pp. Il denominatore M13 è il peso alla settimana 20. "
                    "Due visite non identificano la legge di risposta.", "Relazione §5.5 · M13")
    groups = [
        ("Fisiologia e modelli di Hall", [1, 2, 4]),
        ("Riproduzione e bilanci", [3, 17, -1]),
        ("Farmacocinetica e farmacodinamica", [6, 7, -5]),
        ("Sistema ibrido", [-2, -3, -4]),
        ("Identificazione e scelta del modello", [12, 13, 14]),
        ("Identificabilità e stabilità", [16, 28, 11]),
        ("Stabilità e linearizzazione", [-16, -17, -18]),
        ("Controllabilità e osservabilità", [-19, -20, -21]),
        ("Risultati clinici e residui", [18, 19, 26]),
        ("Sospensione e recupero ponderale", [29, 21, 20]),
        ("Controllo proporzionale", [-8, -9, -10]),
        ("Controllo ottimo e NMPC", [-11, -12, -13]),
        ("Orizzonte e vincoli", [-14, -15, -24]),
        ("Esposizione e Pareto", [-6, -7, -22]),
        ("Robustezza e controesempi", [27, -23, -25]),
        ("Eventi avversi e sicurezza", [22, 23, -26]),
        ("Contributo e pubblicazione", [5, 24, -27]),
    ]
    assert sorted(-i for _, ids in groups for i in ids if i < 0) == list(range(1, 28))
    return [(topic, historic[i] if i > 0 else control[-i]) for topic, ids in groups for i in ids]


REVIEW = [
    ("Bilancio e retroazione", "EI − EE = ρF dF/dt + ρL dΔL/dt + ρG dG/dt. Con w = W − W₀ e P costante, ρ dw/dt = −Dsv − P − (ε + k)w. Quindi τ = ρ/(ε + k)."),
    ("PK e PD", "Ad⁺ = Ad⁻ + D. dAd/dt = −ka Ad. dAc*/dt = ka Ad − ke Ac*. ke = CL/V. C = 10⁶ Ac*/(MV). P = Pᵣ z(C)/z(Cᵣ), z(C) = C/(K + C)."),
    ("Stabilità e identificabilità", "ΔL − 10,4 ln(F/F₀) è costante nel ramo originale. Raggio ridotto 0,93013. Con s = 0,95 la concentrazione cresce del 5,26% a peso invariato dopo la trasformazione congiunta."),
    ("Dati e finestre", "Hall 2011 a 365 giorni, 80,527 contro 80,5 kg. Hall 2024, RMSE 0,501 pp. STEP 1, 0,356 pp e Pᵣ al tetto. STEP 4, +6,69 contro +6,10 kg. Extension a 52 settimane, +16,74 contro +12,00 kg."),
    ("Controllo", "e = (W − Wₛ)/(2 kg). P usa clip(e/4, 0, 1). J = Σ[e(i+1)² + r uᵢ² + 0,25 (Δuᵢ)²] + 2 e(H)². OL valuta 27 piani a 48 settimane. NMPC valuta 9 + 9 + 3 piani a 8 settimane."),
    ("Risultato da difendere", "Stop meno NMPC fra 12 e 48 settimane, 3,87 → 0,32 kg in STEP 4 e 7,78 → 0,65 kg in Extension. Nell’Extension OL e NMPC centrali coincidono. AUC ed eventi avversi sono grandezze distinte."),
]
