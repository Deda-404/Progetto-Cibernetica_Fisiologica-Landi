# Semaglutide e regolazione del peso corporeo

Progetto di Cibernetica Fisiologica (260II), Laurea Magistrale in Ingegneria Robotica e dell’Automazione, Università di Pisa. Studente: Alessio De Dato. Docenti di riferimento: Alberto Landi e Paolo Piaggi.

La domanda di ricerca è quanto del recupero ponderale dopo sospensione della semaglutide si possa spiegare con la perdita dell’esposizione farmacologica e il ripristino del feedback dell’appetito. La popolazione obiettivo comprende adulti con obesità senza diabete. L’analisi riguarda traiettorie medie di gruppo.

## Consegna scientifica M12

- [Relazione finale A4](report/relazione_finale.pdf) · [Presentazione finale Beamer](presentation/esame_finale.pdf)
- [Fonti, finestre di osservazione e riproduzione](docs/m12_evidence.md) · [Conteggi eventi avversi](data/processed/m12_adverse_events.csv) · [Differenze e intervalli](results/m12/adverse_events.json)

M12 integra perdita e recupero ponderale con i risultati clinici di sicurezza durante il trattamento e dopo la sospensione. I contrasti di sicurezza sono specifici per studio e protocollo. I prodotti M12 si rigenerano con `python -m scripts.m12_analysis` e `python -m scripts.build_m12`.

## Archivio della consegna M11

- [Relazione](report/relazione.pdf) · [Sintesi A4](report/one-page.pdf) · [Schema vettoriale](docs/block_diagrams/schema_m11.pdf)
- [Presentazione di esame](presentation/esame.pdf) · [Versione breve](presentation/esame-breve.pdf) · [Scaletta orale](presentation/discussione.md) · [Domande e risposte](presentation/domande.md)
- [Guida Windows e Linux](docs/getting_started.md) · [Manifest dei deliverable](docs/delivery_manifest.md) · [Audit M11](docs/final_audit.md)

Il simulatore didattico gira in locale installando `requirements-app.txt` e avviando `python -m streamlit run app.py --server.address 127.0.0.1`. I preset riproducono le previsioni archiviate e le impostazioni esplorative usano gli stessi moduli Python.

## Riproduzione dei risultati

Dalla radice del repository con Python 3.12.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m simulations.hall_linear
.\.venv\Scripts\python.exe -m simulations.hall_lancet
.\.venv\Scripts\python.exe -m simulations.hall_appetite
.\.venv\Scripts\python.exe -m simulations.hall_figure_1gh
.\.venv\Scripts\python.exe -m simulations.semaglutide_pk
.\.venv\Scripts\python.exe -m simulations.integrated_pkpd
.\.venv\Scripts\python.exe -m simulations.weight_regain
.\.venv\Scripts\python.exe -m simulations.calibration
.\.venv\Scripts\python.exe -m validation.clinical_validation
.\.venv\Scripts\python.exe -m simulations.system_analysis
```

Gli script producono grafici in `results/figures/` e metriche in `results/metrics/`. GitHub Actions esegue la suite su Python 3.12 e 3.13.

1. [Primo ordine](results/figures/hall_linear.png). Baseline, restrizione e ripristino dell’apporto con ingressi illustrativi. Confronto con la soluzione analitica.
2. [Bilancio non lineare](results/figures/hall_lancet.png). Ricostruzione dell’esempio Lancet 2011, Fig. 3, con massa grassa, tessuto magro, glicogeno, fluidi e termogenesi adattativa.
3. [Feedback dell’appetito](results/figures/hall_appetite.png). Caso ridotto di Hall 2024, Tab. 1, e ricostruzione non lineare confrontata con la curva di peso pubblicata in Fig. 1G.
4. [Hall 2024, Fig. 1G–H](results/figures/hall_figure_1gh.png). Peso, massa grassa, apporto e dispendio con le due partizioni energetiche. [Metriche e diagnostica](results/metrics/hall_figure_1gh.json) e [residui puntuali](results/metrics/hall_figure_1gh_residuals.csv).
5. [Farmacocinetica isolata](results/figures/semaglutide_pk.png). Esposizione prevista dallo schema nominale STEP 4 e verifica con soluzione analitica. [Metriche PK](results/metrics/semaglutide_pk.json).
6. [Sistema integrato PK/PD e Hall](results/figures/integrated_pkpd.png). Prosecuzione, sospensione funzionale, confronto con Hall e ipotesi Emax/Hill. [Metriche e sensibilità sul peso](results/metrics/integrated_pkpd.json) · [Schema a blocchi](docs/block_diagrams/integrated_model.svg).
7. [Recupero ponderale dopo sospensione](results/figures/weight_regain.png). Confronto della [previsione congelata](results/predictions/README.md) con STEP 4 e STEP 1 Extension. [Metriche](results/metrics/weight_regain.json) · [Residui per visita](results/metrics/weight_regain_residuals.csv).
8. [Calibrazione STEP 1](results/figures/calibration.png). Fit congiunto dei due bracci osservati on-treatment. [Protocollo](docs/identification_protocol.md) · [Parametri a confronto](results/figures/parameter_comparison.png) · [Configurazione congelata e tentativi di stima](results/metrics/calibration.json).
9. [Verifica dopo il cambio di fase](results/figures/clinical_validation.png). Previsioni M07 e M09 su STEP 4 e STEP 1 Extension. [Metriche](results/metrics/clinical_validation.json) · [Residui](results/metrics/clinical_validation_residuals.csv).
10. [Analisi sistemistica M10](docs/technical_report_m10.md). [Equilibri e washout](results/figures/stability.png) · [Orbita settimanale](results/figures/periodic_stability.png) · [Sensibilità](results/figures/sensitivity.png) · [Profili STEP 1](results/figures/identifiability.png) · [Scenari multivariati](results/figures/uncertainty.png) · [Stile di vita e BMI](results/figures/lifestyle_sensitivity.png) · [Metriche](results/metrics/system_analysis.json).

Il [registro di ricerca](docs/research_log.md) riporta avanzamento, scarti e limiti di riproducibilità. Il [registro dei dati](data/processed/README.md) documenta la provenienza delle serie simulate pubblicate e delle osservazioni.

La simulazione integrata usa i calendari nominali STEP come ingressi. Il comando M07 legge le previsioni archiviate e rigenera il suo confronto. M09 esegue la stima con il solo CSV di STEP 1. Il comando di verifica legge la configurazione salvata e i due CSV di follow-up e usa nomi di output distinti da M07. Per rigenerare entrambi in una cartella separata, passare `--output-dir <cartella>` ai due comandi M09 e `--calibration <cartella>/metrics/calibration.json` al comando di verifica. La calibrazione non stampa risultati intermedi e può richiedere diversi minuti.

M10 verifica gli hash M07 e M09 prima dell’analisi. Il comando completo esegue le tre componenti più costose e può richiedere diversi minuti. Per eseguire una componente, usare `--component` con `local`, `identifiability` o `uncertainty`, insieme a `--components-dir <cartella>`. Per ricomporre i risultati, usare `--components-dir <cartella> --reuse-components`. I risultati presentati usano `--ensemble-power 6` e `--profile-max-nfev 35`, i valori di default. `--output-dir <cartella>` rigenera gli artefatti M10 altrove. [Protocollo M10](docs/system_analysis_protocol.md)

- [Roadmap](ROADMAP.md)
- [Proposta e disegno dello studio](docs/project_proposal.md)
- [Modello matematico](docs/mathematical_model.md)
- [Riferimenti](docs/scientific_references.md) e [registro parametri](docs/parameter_registry.md)
- [Limiti](docs/limitations.md) e [indice della relazione](docs/report_outline.md)
- [Rapporto tecnico M08–M09](docs/technical_report_m08_m09.md) e [valutazione della tollerabilità gastrointestinale](docs/nausea_assessment.md)
