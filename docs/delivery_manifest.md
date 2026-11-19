# Manifest della consegna M11

| Deliverable | Materiale consegnato | Dipendenze e origine |
| --- | --- | --- |
| Relazione | [PDF](../report/relazione.pdf) · [LaTeX](../report/relazione.tex) · [Sezioni](../report/sections/) · [BibTeX](../report/references.bib) | Risultati M00–M10 e riferimenti primari con DOI e localizzatori |
| Schema del sistema | [PDF vettoriale](block_diagrams/schema_m11.pdf) · [TikZ](block_diagrams/schema_m11.tex) | Eventi, bilancio, guadagno, segni e uscite del modello integrato |
| One-page | [PDF A4](../report/one-page.pdf) · [LaTeX](../report/one-page.tex) | Schema, equazioni e metriche di gruppo |
| Presentazione d’esame | [PDF esteso](../presentation/esame.pdf) · [LaTeX](../presentation/esame.tex) · [PDF breve](../presentation/esame-breve.pdf) · [LaTeX breve](../presentation/esame-breve.tex) | 14 slide e 6 slide. Figure derivate dalle metriche, dal CSV dei residui e dallo schema |
| Preparazione alla discussione | [Scaletta orale](../presentation/discussione.md) · [32 domande con risposte](../presentation/domande.md) | Versioni da 15 e 5 minuti |
| Simulatore locale | [Streamlit](../app.py) · [Adattatore](../delivery/simulator.py) · [Dipendenze](../requirements-app.txt) · [Test simulatore](../tests/test_delivery_simulator.py) · [Test UI](../tests/test_simulator_app.py) | Preset M07, M09 e PD1 originali, tre protocolli STEP, ingressi esplorativi, grafici e overlay condizionale |
| Compilazione | [Script PDF](../scripts/build_delivery.py) · [Figure per proiezione](../scripts/delivery_figures.py) · [Guida Windows e Linux](getting_started.md) | Legge i risultati versionati. Tracciati da dati archiviati, senza nuova simulazione durante il build |
| Audit e provenienza | [Audit M11](final_audit.md) · [Registro della ricerca](research_log.md) · [Registro dei parametri](parameter_registry.md) · [Provenienza dei dati](../data/processed/README.md) | Replay isolato, verifiche numeriche e confronto con gli archivi |

I benchmark di riferimento sono la [previsione M07](../results/predictions/README.md), la [calibrazione M09](../results/metrics/calibration.json), la [verifica clinica](../results/metrics/clinical_validation.json) e l’[analisi M10](../results/metrics/system_analysis.json). I PDF di letteratura e i raster di digitalizzazione sono conservati localmente.
