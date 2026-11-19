"""Render the scientific figures from the serialized M10 quantities."""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt

COLORS = {"M07": "#777777", "M09": "#087a91", "PD1_original": "#ad4a2f",
          "PD1_modified": "#388357", "Hill_modified": "#764f99"}
LABELS = {"M07": "M07", "M09": "M09 · PD0", "PD1_original": "PD1 originale",
          "PD1_modified": "PD1 modificata", "Hill_modified": "Hill modificata"}
COORDINATE_LABELS = {
    "deficit": "Deficit efficace", "suppression": "Soppressione", "eta": "Frazione η", "ec50": "EC₅₀",
    "hill": "Esponente di Hill", "forbes_kg": "Forbes", "absorption_per_day": "Assorbimento",
    "apparent_clearance_l_per_day": "Clearance apparente", "apparent_volume_l": "Volume apparente",
    "baseline_gain": "Guadagno basale", "activity_kcal_per_kg_day": "Attività",
}


def save(fig: plt.Figure, output: Path) -> None:
    """Apply a consistent grid and export a standalone PNG."""
    for ax in fig.axes:
        if ax.get_label() != "<colorbar>":
            ax.grid(alpha=0.18)
    fig.savefig(output, dpi=165)
    plt.close(fig)


def plot_dynamics(data: dict, output: Path) -> None:
    """Compare time scales and signed transients with consistent scenario colors."""
    fig, axes = plt.subplots(2, 2, figsize=(12.2, 7.8), layout="constrained")
    fig.suptitle("Equilibri locali e transitorio dopo la prima dose omessa")
    times, drug, weight, balance = axes.flat
    times.set(title="Rilassamento metabolico · concentrazione fissata", ylabel="Costante modale (giorni)",
              yscale="log", xticks=range(len(data)), xticklabels=[LABELS[key] for key in data])
    times.tick_params(axis="x", labelrotation=20)
    drug.set(title="Washout · PK comune in STEP 4", ylabel="Concentrazione (nmol/L)", yscale="log", xlim=(0, 12))
    weight.set(title="Recupero ponderale", ylabel="Variazione dalla sospensione (kg)")
    balance.set(title="Bilancio energetico · Extension", ylabel="Apporto − dispendio (kcal/giorno)")
    for ax in (drug, weight, balance):
        ax.set_xlabel("Settimane dalla prima dose omessa")
    for i, (name, scenario) in enumerate(data.items()):
        modes = scenario["equilibria"]["clamped_exposure"]["reduced_metabolic"]["modes"]
        times.scatter(np.full(len(modes), i), [m["time_days"] for m in modes], color=COLORS[name])
        step4 = scenario["withdrawal"]["STEP4"]["weekly"]
        extension = scenario["withdrawal"]["Extension"]["weekly"]
        if name == "M09":
            drug.plot(np.asarray(step4["days"])[:13] / 7, step4["concentration_nmol_per_l"][:13],
                      color="#3f6068")
        if name in ("M07", "M09", "PD1_original"):
            for trace, style in ((step4, "-"), (extension, "--")):
                weight.plot(np.asarray(trace["days"]) / 7, trace["regain_kg"], style, color=COLORS[name],
                            label=LABELS[name] if style == "-" else None)
            balance.plot(np.asarray(extension["days"]) / 7,
                         np.asarray(extension["intake_kcal_per_day"]) - extension["expenditure_kcal_per_day"],
                         color=COLORS[name], label=LABELS[name])
    weight.plot([], [], color="#333333", label="STEP 4")
    weight.plot([], [], "--", color="#333333", label="Extension")
    weight.legend(fontsize=8, ncol=2)
    balance.legend(fontsize=8)
    save(fig, output)


def plot_periodic(data: dict, output: Path) -> None:
    """Show Floquet contraction, the unit mode and periodic outputs."""
    fig, axes = plt.subplots(2, 2, figsize=(11.7, 7.8), layout="constrained")
    fig.suptitle("Orbita settimanale di mantenimento · sezione pre-dose")
    spectrum, zoom, pk, weight = axes.flat
    spectrum.set(title="Spettro dei moltiplicatori ridotti", xlabel="Parte reale", ylabel="Parte immaginaria")
    theta = np.linspace(0, 2 * np.pi, 240)
    spectrum.plot(np.cos(theta), np.sin(theta), color="#999999", ls=":")
    spectrum.set_aspect("equal")
    zoom.set(title="Modo dominante e coordinata di Forbes", xlabel="Modulo del moltiplicatore",
             xlim=(0.91, 1.006), yticks=range(len(data)), yticklabels=[LABELS[key] for key in data])
    pk.set(title="Esposizione PK comune sull’orbita", xlabel="Giorni dalla dose", ylabel="Concentrazione (nmol/L)")
    weight.set(title="Oscillazione ponderale sull’orbita", xlabel="Giorni dalla dose",
               ylabel="Variazione dal valore pre-dose (kg)")
    for i, (key, scenario) in enumerate(data.items()):
        orbit = scenario["periodic"]
        modes = orbit["reduced_monodromy"]["modes"]
        spectrum.scatter([m["real"] for m in modes], [m["imag"] for m in modes], s=24, color=COLORS[key])
        ambient = orbit["ambient_monodromy"]["spectral_radius"]
        zoom.scatter(orbit["reduced_monodromy"]["spectral_radius"], i, color=COLORS[key])
        zoom.scatter(ambient, i, s=33, edgecolor=COLORS[key], facecolor="white")
        cycle = orbit["cycle"]
        if key == "M09":
            pk.plot(cycle["days"], cycle["concentration_nmol_L"], color="#3f6068")
        w = np.asarray(cycle["weight_kg"])
        weight.plot(cycle["days"], w - w[0], color=COLORS[key], label=LABELS[key])
    zoom.axvline(1, ls=":", color="#666666")
    weight.legend(fontsize=8)
    save(fig, output)


def plot_local(data: dict, output: Path) -> None:
    """Visualize scaled derivatives and their time dependence for the selected model."""
    fig, axes = plt.subplots(1, 3, figsize=(15.6, 6.0), layout="constrained")
    fig.suptitle("Sensibilità locale M09 · variazione per unità di scala del parametro")
    for ax, (protocol, local) in zip(axes[:2], data["M09"].items(), strict=True):
        coordinates = local["coordinates"]
        metrics = ("end_weight_kg", "signed_weight_change_kg", "days_to_half_regain",
                   "final_fat_kg", "final_fat_free_kg", "terminal_reduced_tau_days")
        matrix = np.array([[entry["fine_metrics"][metric] for metric in metrics]
                           for entry in coordinates.values()], dtype=float)
        limit = np.nanmax(np.abs(matrix), axis=0)
        limit[limit == 0] = 1
        image = ax.imshow(matrix / limit, aspect="auto", cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set(title="STEP 4" if protocol == "STEP4" else protocol, yticks=range(len(coordinates)),
               yticklabels=[COORDINATE_LABELS[name] for name in coordinates],
               xticks=range(len(metrics)), xticklabels=["Peso", "Recupero", "Metà", "Grassa", "Priva", "τ"])
        ax.tick_params(axis="x", labelrotation=25)
        fig.colorbar(image, ax=ax, shrink=0.62, label="Derivata / massimo assoluto di colonna")
    ax = axes[2]
    local = data["M09"]["Extension"]
    for name in ("suppression", "deficit", "eta", "apparent_clearance_l_per_day", "baseline_gain"):
        ax.plot(np.asarray(local["days"]) / 7, local["coordinates"][name]["fine_weekly"]["regain_kg"],
                label=COORDINATE_LABELS[name])
    ax.set(title="Extension · sensibilità nel tempo", xlabel="Settimane dalla sospensione",
           ylabel="Derivata del recupero (kg per unità di scala)")
    ax.legend(fontsize=8)
    save(fig, output)


def plot_profiles(data: dict, output: Path) -> None:
    """Plot descriptive profiled costs and the sensitivity to alternative ceilings."""
    fig, axes = plt.subplots(2, 3, figsize=(14.2, 7.8), layout="constrained")
    fig.suptitle("STEP 1 · profili del costo e sensibilità al vincolo sulla soppressione")
    for ax, (name, rows), axis_label in zip(axes.flat[:4], data["profiles"].items(), (
        "Deficit efficace (kcal/giorno)", "Soppressione (kcal/giorno)", "Frazione di riduzione del guadagno",
        "EC₅₀ (nmol/L)",
    ), strict=True):
        x = [row["fixed"][name] for row in rows]
        y = [row["sse_pp2"] if row["success"] else np.nan for row in rows]
        ax.plot(x, y, "o-", color="#087a91")
        ax.set(xlabel=axis_label, ylabel="SSE profilata (pp²)", yscale="log")
    bound, direction = axes.flat[4:]
    for key, scale in (("original", 1), ("modified", 1), ("original", 0.9), ("original", 1.1)):
        cases = [row for row in data["bound_scenarios"] if row["partition"] == key and row["gain_scale"] == scale]
        label = "Originale" if key == "original" else "Modificata"
        bound.plot([row["suppression_ceiling"] for row in cases],
                   [row["sse_pp2"] if row["success"] else np.nan for row in cases],
                   ".-", label=f"{label}, k₀ × {scale:g}")
    bound.set(xlabel="Tetto di soppressione (kcal/giorno)", ylabel="SSE (pp²)", yscale="log")
    bound.legend(fontsize=8)
    for label, key in (("Originale", "original"), ("Modificata", "modified")):
        j = data["jacobians"][key]["shape_diagnostics"]["hill_and_ec50"]
        direction.semilogy(np.arange(1, len(j["singular_values"]) + 1), j["singular_values"], "o-", label=label)
    direction.set(xlabel="Indice del valore singolare", ylabel="Sensibilità scalata (pp)",
                  title="PD1 · diagnostica estesa")
    direction.legend(fontsize=8)
    save(fig, output)


def plot_uncertainty(data: dict, output: Path) -> None:
    """Plot medians and central empirical scenario envelopes for Extension."""
    fig, axes = plt.subplots(2, 3, figsize=(13.8, 7.7), layout="constrained")
    fig.suptitle("STEP 1 Extension · mediane e quantili 5–95 degli scenari")
    for ax, (key, title, ylabel) in zip(axes.flat, (
        ("concentration_nmol_per_l", "Esposizione", "Concentrazione (nmol/L)"),
        ("intake_kcal_per_day", "Apporto", "Energia (kcal/giorno)"),
        ("weight_kg", "Peso", "Massa (kg)"),
        ("regain_kg", "Recupero", "Δ peso (kg)"),
        ("fat_kg", "Massa grassa", "Massa (kg)"),
        ("fat_free_kg", "Massa priva di grasso", "Massa (kg)"),
    ), strict=True):
        ax.set(title=title, ylabel=ylabel, xlabel="Settimane dalla sospensione")
        for name, reference in data.items():
            if key == "concentration_nmol_per_l" and name != "M09":
                continue
            cohort = reference["protocols"]["Extension"]
            segment = slice(0, 13) if key == "concentration_nmol_per_l" else slice(None)
            week = np.asarray(cohort["days"])[segment] / 7
            bounds = cohort["envelopes"][key]
            color = "#3f6068" if key == "concentration_nmol_per_l" else COLORS[name]
            ax.fill_between(week, bounds["q05"][segment], bounds["q95"][segment], color=color, alpha=0.18)
            ax.plot(week, bounds["median"][segment], color=color, label=LABELS[name])
        if key == "concentration_nmol_per_l":
            ax.set_xlim(0, 12)
            ax.set_yscale("log")
    axes[0, 1].legend(fontsize=8)
    save(fig, output)


def plot_lifestyle(data: dict, output: Path) -> None:
    """Show prespecified lifestyle schedules and distinct BMI/composition starts."""
    fig, axes = plt.subplots(1, 3, figsize=(14.4, 5.0), layout="constrained")
    fig.suptitle("STEP 1 Extension · profili dello stile di vita e condizioni iniziali")
    deficit, regain, bmi = axes
    labels = ("Interruzione", "Mantenimento", "Metà costante", "Rampa 4 settimane", "Rampa 12 settimane")
    weeks = np.asarray(data["days"]) / 7
    for label, item in zip(labels, data["profiles"].values(), strict=True):
        deficit.plot(weeks, item["deficit_kcal_day"], label=label)
        w = np.asarray(item["weight_kg"])
        regain.plot(weeks, w - w[0], label=label)
    deficit.set(ylabel="Deficit efficace (kcal/giorno)", title="Ingressi predefiniti")
    regain.set(ylabel="Recupero (kg)", title="Stato alla sospensione comune")
    for row in data["initializations"]:
        w = np.asarray(row["weight_kg"])
        bmi.plot(weeks, w - w[0], label=f"BMI {row['bmi_kg_m2']}, F₀ {row['baseline_fat_kg']:.1f} kg")
    bmi.set(ylabel="Recupero (kg)", title="BMI e massa grassa iniziale")
    for ax in axes:
        ax.set_xlabel("Settimane dalla sospensione")
    regain.legend(fontsize=8)
    bmi.legend(fontsize=8)
    save(fig, output)


def plot_all(payload: dict, folder: Path) -> None:
    """Write the six requested M10 figures."""
    plot_dynamics(payload["dynamics"], folder / "stability.png")
    plot_periodic(payload["dynamics"], folder / "periodic_stability.png")
    plot_local(payload["local"], folder / "sensitivity.png")
    plot_profiles(payload["identifiability"], folder / "identifiability.png")
    plot_uncertainty(payload["uncertainty"], folder / "uncertainty.png")
    plot_lifestyle(payload["lifestyle_and_bmi"], folder / "lifestyle_sensitivity.png")
