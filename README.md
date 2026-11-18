# Semaglutide e regolazione del peso corporeo

Progetto di Cibernetica Fisiologica (260II), Laurea Magistrale in Ingegneria Robotica e dell’Automazione, Università di Pisa. Studente: Alessio De Dato. Docenti di riferimento: Alberto Landi e Paolo Piaggi.

La domanda di ricerca è quanto del recupero ponderale dopo sospensione della semaglutide si possa spiegare con la perdita dell’esposizione farmacologica e il ripristino del feedback dell’appetito. La popolazione obiettivo comprende adulti con obesità senza diabete. L’analisi riguarda traiettorie medie di gruppo.

## Riproduzione del primo esperimento

Con Python 3.12, dalla radice del repository:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m simulations.hall_linear
.\.venv\Scripts\python.exe -m simulations.hall_lancet
.\.venv\Scripts\python.exe -m simulations.hall_appetite
```

Gli script producono tre benchmark metabolici in `results/figures/` e `results/metrics/`.

1. [Primo ordine](results/figures/hall_linear.png). Baseline, restrizione e ripristino dell’apporto con ingressi illustrativi. Confronto con la soluzione analitica.
2. [Bilancio non lineare](results/figures/hall_lancet.png). Ricostruzione dell’esempio Lancet 2011, Fig. 3, con massa grassa, tessuto magro, glicogeno, fluidi e termogenesi adattativa.
3. [Feedback dell’appetito](results/figures/hall_appetite.png). Caso ridotto di Hall 2024, Tab. 1, e ricostruzione non lineare confrontata con la curva di peso pubblicata in Fig. 1G.

Il punto di avanzamento e gli scarti numerici sono nel [registro di ricerca](docs/research_log.md).

- [Roadmap](ROADMAP.md)
- [Proposta e disegno dello studio](docs/project_proposal.md)
- [Modello matematico](docs/mathematical_model.md)
- [Riferimenti](docs/scientific_references.md) e [registro parametri](docs/parameter_registry.md)
- [Limiti](docs/limitations.md) e [indice della relazione](docs/report_outline.md)
