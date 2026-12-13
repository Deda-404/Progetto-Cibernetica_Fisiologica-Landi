"""Local Streamlit interface for the didactic PK/PD–Hall simulator."""

from dataclasses import replace

import altair as alt
import pandas as pd
import streamlit as st

from delivery.control_panel import display_control
from delivery.simulator import LIFESTYLE_NAMES, MODEL_NAMES, PROTOCOL_NAMES, Settings, Simulation, preset, simulate


@st.cache_data(show_spinner=False)
def cached_simulation(settings: Settings) -> Simulation:
    """Reuse a previously submitted scenario without writing results to disk."""
    return simulate(settings)


def trace_chart(result: Simulation, settings: Settings, fields: dict[str, str], unit: str) -> alt.LayerChart:
    """Draw measured observations only where the simulator permits an overlay."""
    frame = pd.DataFrame({"Settimana": result.series["week"],
                          **{label: result.series[key] for key, label in fields.items()}})
    long = frame.melt(id_vars="Settimana", var_name="Serie", value_name="Valore").dropna()
    palette = ["#06788a", "#ab4c32", "#665392"]
    observed_label = "Visite osservate"
    with_observations = "weight_change_pct" in fields and bool(result.clinical)
    names = [*fields.values(), *([observed_label] if with_observations else [])]
    color = alt.Color("Serie:N", scale=alt.Scale(domain=names, range=palette[:len(names)]),
                      legend=alt.Legend(orient="top", title=None))
    x = alt.X("Settimana:Q", title="Settimana dall’inizio del protocollo")
    y = alt.Y("Valore:Q", title=unit, scale=alt.Scale(zero=False))
    lines = alt.Chart(long).mark_line(strokeWidth=2.6).encode(x=x, y=y, color=color, tooltip=[
        alt.Tooltip("Settimana:Q", format=".1f"), "Serie:N", alt.Tooltip("Valore:Q", format=".3f"),
    ])
    boundary = alt.Chart(pd.DataFrame({"Settimana": [settings.phase_week]})).mark_rule(
        color="#737d85", strokeDash=[4, 4],
    ).encode(x=x)
    chart = boundary + lines
    if with_observations:
        clinical = pd.DataFrame({
            "Settimana": [int(row["week"]) for row in result.clinical],
            "Valore": [float(row["value"]) for row in result.clinical],
            "N": [int(row["n"]) for row in result.clinical],
            "Serie": observed_label,
        })
        points = alt.Chart(clinical).mark_point(size=55, filled=True).encode(
            x=x, y=y, color=color, tooltip=["Settimana:Q", "Valore:Q", "N:Q"],
        )
        chart += points
    return chart.properties(height=242).interactive()


def display(settings: Settings, result: Simulation) -> None:
    """Show outcomes, aligned weight data and interactive time series."""
    summary = result.recovery
    first, middle, last = st.columns(3)
    first.metric("Peso al cambio di fase", f"{summary['phase_start_weight_kg']:.2f} kg")
    middle.metric("Peso finale", f"{summary['end_weight_kg']:.2f} kg")
    last.metric("Variazione dopo il cambio", f"{summary['signed_weight_change_kg']:+.2f} kg")
    if result.clinical:
        doi = result.clinical[0]["doi"]
        panel = result.clinical[0]["source"]
        st.caption(f"Riferimento clinico: medie osservate di gruppo dalla [pubblicazione, {panel}](https://doi.org/{doi}). "
                   "La linea tratteggiata indica il cambio di fase.")
    else:
        st.caption("Scenario esplorativo. Il confronto con le visite osservate è disponibile per le impostazioni di riferimento.")
    body, energy, pk, composition = st.tabs(["Peso e BMI", "Energia", "Farmaco e retroazione", "Composizione"])

    def chart(fields: dict[str, str], unit: str) -> None:
        st.altair_chart(trace_chart(result, settings, fields, unit), use_container_width=True)

    with body:
        chart({"weight_kg": "Peso simulato"}, "Peso corporeo (kg)")
        chart({"weight_change_pct": "Previsione"}, "Variazione dal peso iniziale (%)")
        chart({"bmi": "BMI simulato"}, "BMI (kg/m²)")
        chart({"recovery_kg": "Variazione dal cambio di fase"}, "Variazione di peso (kg)")
    with energy:
        chart({"intake_kcal_per_day": "Apporto", "expenditure_kcal_per_day": "Dispendio"},
              "Flusso energetico (kcal/giorno)")
        chart({"deficit_kcal_per_day": "Deficit esterno", "suppression_kcal_per_day": "Soppressione farmacologica"},
              "Riduzione dell’apporto (kcal/giorno)")
    with pk:
        chart({"concentration_nmol_per_l": "Concentrazione simulata"}, "Concentrazione (nmol/L)")
        chart({"gain_kcal_per_kg_day": "Guadagno omeostatico"}, "Guadagno (kcal/kg/giorno)")
    with composition:
        chart({"fat_kg": "Massa grassa", "fat_free_kg": "Massa priva di grasso"}, "Massa (kg)")


def main() -> None:
    """Read a scenario from the controls and display its deterministic simulation."""
    st.set_page_config(page_title="Semaglutide e regolazione ponderale", layout="wide")
    st.title("Semaglutide e regolazione ponderale")
    st.caption("Simulatore didattico PK/PD–Hall per scenari medi di gruppo. Uso non clinico.")
    if st.sidebar.radio("Sezione", ["Simulatore", "Controllo M15–M16"], key="section") == "Controllo M15–M16":
        display_control()
        return
    with st.sidebar:
        model = st.selectbox("Configurazione", list(MODEL_NAMES), format_func=MODEL_NAMES.__getitem__, key="model")
        protocol = st.selectbox("Protocollo", list(PROTOCOL_NAMES), format_func=PROTOCOL_NAMES.__getitem__, key="protocol")
        reference = preset(model, protocol)
        continuing = protocol == "S07-A"
        prefix = f"{model}:{protocol}:"
        with st.form(f"{prefix}scenario"):
            phase = st.slider("Settimana di randomizzazione" if continuing else "Settimana di sospensione",
                              min_value=4, max_value=144, value=reference.phase_week, key=f"{prefix}phase_week")
            end = st.slider("Durata del trattamento (settimane)" if continuing else "Settimana finale del follow-up",
                            min_value=5, max_value=156, value=reference.end_week, key=f"{prefix}end_week")
            options = ["maintain"] if continuing else list(LIFESTYLE_NAMES)
            lifestyle = st.selectbox("Stile di vita dopo il cambio", options, index=options.index(reference.lifestyle),
                                     format_func=LIFESTYLE_NAMES.__getitem__, key=f"{prefix}lifestyle")
            weight = st.number_input("Peso iniziale (kg)", 70.0, 145.0, reference.baseline_kg,
                                     step=0.1, key=f"{prefix}weight")
            height = st.number_input("Altezza illustrativa (m)", 1.45, 2.0, reference.height_m,
                                     step=0.01, key=f"{prefix}height")
            fat = st.number_input("Massa grassa iniziale (kg)", 14.0, 94.25, reference.baseline_fat_kg,
                                  step=0.1, format="%.4f", key=f"{prefix}fat")
            with st.expander("Parametri esplorativi"):
                parameters = {}
                for name, label, minimum, maximum, step in (
                    ("deficit", "Deficit efficace (kcal/giorno)", 0.0, 500.0, 10.0),
                    ("suppression", "Soppressione al riferimento (kcal/giorno)", 0.0, 2000.0, 25.0),
                    ("eta", "Frazione di riduzione asintotica del guadagno", 0.0, 0.95, 0.01),
                    ("ec50", "EC₅₀ (nmol/L)", 25.0, 110.0, 1.0),
                    ("hill", "Esponente di Hill", 0.5, 3.0, 0.1),
                    ("baseline_gain", "Guadagno basale (kcal/kg/giorno)", 70.0, 120.0, 1.0),
                ):
                    parameters[name] = st.number_input(label, minimum, maximum, getattr(reference, name),
                                                       step=step, format="%.4f", key=f"{prefix}{name}")
            st.form_submit_button("Simula", type="primary")
    settings = replace(reference, phase_week=phase, end_week=end, lifestyle=lifestyle,
                       baseline_kg=weight, height_m=height, baseline_fat_kg=fat, **parameters)
    try:
        result = cached_simulation(settings)
    except (ValueError, RuntimeError) as exc:
        st.error(f"Scenario fuori dominio. {exc}")
        return
    st.header(PROTOCOL_NAMES[protocol])
    display(settings, result)


if __name__ == "__main__":
    main()
