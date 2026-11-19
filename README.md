# Semaglutide e regolazione del peso corporeo

Progetto di Cibernetica Fisiologica (260II), Laurea Magistrale in Ingegneria Robotica e dell’Automazione, Università di Pisa. Studente: Alessio De Dato. Docenti di riferimento: Alberto Landi e Paolo Piaggi.

La domanda di ricerca è quanto del recupero ponderale dopo sospensione della semaglutide si possa spiegare con la perdita dell’esposizione farmacologica e il ripristino del feedback dell’appetito. La popolazione obiettivo comprende adulti con obesità senza diabete. L’analisi riguarda traiettorie medie di gruppo.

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
```

Gli script producono grafici in `results/figures/` e metriche in `results/metrics/`. GitHub Actions esegue la suite su Python 3.12 e 3.13.

1. [Primo ordine](results/figures/hall_linear.png). Baseline, restrizione e ripristino dell’apporto con ingressi illustrativi. Confronto con la soluzione analitica.
2. [Bilancio non lineare](results/figures/hall_lancet.png). Ricostruzione dell’esempio Lancet 2011, Fig. 3, con massa grassa, tessuto magro, glicogeno, fluidi e termogenesi adattativa.
3. [Feedback dell’appetito](results/figures/hall_appetite.png). Caso ridotto di Hall 2024, Tab. 1, e ricostruzione non lineare confrontata con la curva di peso pubblicata in Fig. 1G.
4. [Hall 2024, Fig. 1G–H](results/figures/hall_figure_1gh.png). Peso, massa grassa, apporto e dispendio con le due partizioni energetiche. [Metriche e diagnostica](results/metrics/hall_figure_1gh.json) e [residui puntuali](results/metrics/hall_figure_1gh_residuals.csv).
5. [Farmacocinetica isolata](results/figures/semaglutide_pk.png). Esposizione prevista dallo schema nominale STEP 4 e verifica con soluzione analitica. [Metriche PK](results/metrics/semaglutide_pk.json).
6. [Sistema integrato PK/PD e Hall](results/figures/integrated_pkpd.png). Prosecuzione, sospensione funzionale, confronto con Hall e ipotesi Emax/Hill. [Metriche e sensibilità sul peso](results/metrics/integrated_pkpd.json) · [Schema a blocchi](docs/block_diagrams/integrated_model.svg).
7. [Recupero ponderale dopo sospensione](results/figures/weight_regain.png). Confronto della [previsione congelata](results/predictions/README.md) con STEP 4 e STEP 1 Extension. [Metriche](results/metrics/weight_regain.json) · [Residui per visita](results/metrics/weight_regain_residuals.csv).

Il [registro di ricerca](docs/research_log.md) riporta avanzamento, scarti e limiti di riproducibilità. Il [registro dei dati](data/processed/README.md) documenta la provenienza delle serie simulate pubblicate e delle osservazioni.

La simulazione integrata usa i calendari nominali STEP come ingressi. Le ampiezze al riferimento e la forma Emax/Hill sono ipotesi esplorative. Il comando M07 legge le previsioni archiviate e rigenera il confronto clinico. La stima dei parametri su STEP 1 è riservata a M09.

- [Roadmap](ROADMAP.md)
- [Proposta e disegno dello studio](docs/project_proposal.md)
- [Modello matematico](docs/mathematical_model.md)
- [Riferimenti](docs/scientific_references.md) e [registro parametri](docs/parameter_registry.md)
- [Limiti](docs/limitations.md) e [indice della relazione](docs/report_outline.md)
