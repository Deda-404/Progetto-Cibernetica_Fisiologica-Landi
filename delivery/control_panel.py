"""Read-only educational view of the versioned M16 group simulations."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[1] / "results/m16"


def display_control() -> None:
    """Compare archived strategies without accepting clinical inputs."""
    st.header("Controllo del recupero ponderale")
    st.warning("Simulazione accademica di gruppo. Nessuna decisione clinica o prescrizione individuale.")
    st.caption("M16 · M09 congelato · 48 settimane dal cambio. Ingresso nullo per tutti da settimana 12. "
               "La concentrazione può persistere. Nessuna stima di rischio da AUC.")
    protocol = st.selectbox("Profilo di gruppo", ["STEP4", "Extension"], key="control_group")
    st.write("Supporto mantenuto dopo 20 settimane." if protocol == "STEP4"
             else "Supporto interrotto dopo 68 settimane. Finestra comune limitata a 48 settimane.")
    metrics = pd.read_csv(DATA / "metrics.csv")
    group = metrics[metrics.protocol == protocol]
    nominal = group[group.case == "nominal"].set_index("policy")
    selected = st.multiselect("Strategie", nominal.index.tolist(),
                              default=["Stop", "R12", "P", "OL-0.5", "NMPC-0.5"], key="control_policies")
    st.caption("R8/R12 = rampe prefissate, Flat = costante, P = solo peso, OL = piano ottimo fisso, "
               "NMPC = stato completo ideale. Il suffisso degli ottimi indica il peso del costo d'ingresso.")
    if not selected:
        st.info("Seleziona almeno una strategia.")
        return
    profiles = pd.read_csv(DATA / "traces.csv")
    data = profiles[(profiles.protocol == protocol) & profiles.policy.isin(selected)]
    color = alt.Color("policy:N", title="Strategia", scale=alt.Scale(domain=selected, scheme="tableau20"))
    panels = [("weight_kg", "Peso (kg)"), ("u", "Ingresso normalizzato"),
              ("c_nmol_l", "C pre-evento (nmol/L)"), ("error_kg", "Scarto dal cambio (kg)")]
    for index, (field, label) in enumerate(panels):
        if index % 2 == 0:
            columns = st.columns(2)
        chart = alt.Chart(data).mark_line(interpolate="step-after" if field == "u" else "linear").encode(
            x=alt.X("week:Q", title="Settimane dal cambio"), color=color,
            y=alt.Y(f"{field}:Q", title=label, scale=alt.Scale(zero=field != "weight_kg")),
            tooltip=["policy", "week", alt.Tooltip(field, format=".3f")])
        columns[index % 2].altair_chart(chart, use_container_width=True)
    st.subheader("Recupero ed esposizione")
    view = nominal.loc[selected].reset_index()
    points = alt.Chart(view).mark_point(size=120, filled=True).encode(
        x=alt.X("auc:Q", title="AUC (nmol·giorno/L)"),
        y=alt.Y("final_kg:Q", title="Recupero a 48 settimane (kg)", scale=alt.Scale(zero=False)),
        color=color, shape=alt.Shape("pareto2:N", title="Frontiera 2D (1 = sì)"),
        tooltip=["policy", "final_kg", "sum_u", "auc", "roughness", "pareto4"])
    st.altair_chart(points, use_container_width=True)
    st.caption("Dominanza calcolata su tutte le strategie nominali. In 4D si aggiungono somma ingressi e "
               "somma dei quadrati delle variazioni. Punti coincidenti possono sovrapporsi.")
    labels = {"policy": "Strategia", "week12_kg": "Δ12 kg", "final_kg": "Δ48 kg",
              "tail_kg": "Δ12–48 kg", "sum_u": "Σu", "auc": "AUC nmol·g/L",
              "tail_auc": "AUC 12–48 nmol·g/L", "roughness": "Σ(Δu)²", "pareto4": "Frontiera 4D",
              "violations": "Violazioni", "success": "Successi", "solves": "Ottimizzazioni",
              "rejected": "Piani scartati"}
    st.dataframe(view[list(labels)].rename(columns=labels), hide_index=True)
    with st.expander("Scenari perturbati e diagnostica"):
        st.caption("S0–S7 sono scenari Sobol. Stress separati su struttura, misura del peso e stato centrale. "
                   "OL riusa il piano nominale. Solo le cinque strategie preregistrate sono sottoposte a stress.")
        stress = group[(group.case != "nominal") & group.policy.isin(selected)]
        st.dataframe(stress[["case", *labels, "failures"]].rename(columns=labels), hide_index=True)
