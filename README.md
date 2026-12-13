# Modellazione e controllo del peso durante e dopo la terapia con semaglutide

**Università di Pisa** · Laurea Magistrale in Ingegneria Robotica e dell’Automazione
Cibernetica Fisiologica (260II) · Alessio De Dato · Prof. Alberto Landi e Prof. Paolo Piaggi

[Relazione](report/relazione_finale.pdf) · [Slide complete](presentation/final_canva/Presentazione_Cibernetica_Fisiologica.pdf) · [Sintesi](presentation/final_canva/Presentazione_Cibernetica_Fisiologica_Sintesi.pdf) · [Audit](docs/exam_release_audit.md)

## Domanda di ricerca

Quanto del recupero medio dopo l’ultima dose si spiega con il decadimento dell’esposizione e la compensazione dell’appetito? Se l’ingresso viene modulato per dodici settimane, quanto del vantaggio resta dopo altre 36 senza comando?

## Sintesi

Un modello ibrido collega la farmacocinetica della semaglutide al bilancio energetico di Hall. Il riferimento calibrato sulle medie di STEP 1 segue la perdita di peso in terapia. Dopo la sospensione anticipa il recupero e lo sovrastima soprattutto nell’Extension. Il confronto computazionale mostra che la differenza di peso tra strategie si riduce molto dopo lo stop comune. I risultati riguardano traiettorie di gruppo e non danno indicazioni terapeutiche.

## Cinque obiettivi

1. Riprodurre la perdita ponderale media durante il trattamento.
2. Separare gli effetti del washout, dell’appetito e del sostegno comportamentale sul recupero.
3. Descrivere la frequenza e la durata degli eventi avversi in terapia.
4. Distinguere le evidenze dopo l’ultima dose dalle informazioni mancanti sul rischio tardivo.
5. Confrontare controllo del peso, esposizione e regolarità dei comandi a parità di durata.

## Architettura

Calendario settimanale → deposito e compartimento centrale → concentrazione → soppressione saturante dell’apporto → bilancio di Hall → peso. Solo il deposito salta. L’appetito reagisce alla differenza dal peso basale. Il controllore esterno usa come riferimento il peso simulato al cambio di fase.

[Modello matematico](docs/mathematical_model.md) · [Registro dei parametri](docs/parameter_registry.md) · [Schema dei due anelli](results/m15/architecture.png)

## Metodo

La verifica numerica precede il confronto con le figure pubblicate. La [calibrazione](docs/identification_protocol.md) usa 11 visite per braccio di STEP 1 durante la terapia. STEP 4 era già stato esaminato in M07 e l’Extension riutilizza un sottogruppo di STEP 1. I confronti successivi alla stima sono retrospettivi. Le [fonti delle medie](data/processed/README.md) distinguono visite digitalizzate, estimand, incertezza ed endpoint tabulati.

## Contributo progettuale

Alessio De Dato ha impostato la domanda sul recupero, la scelta della semaglutide e il confronto tra fasi. Il lavoro integra modelli pubblicati con una legge concentrazione–apporto di progetto, una verifica dell’identificabilità e un confronto tra strategie. Implementazione, controlli numerici e documentazione hanno ricevuto assistenza da strumenti di IA. Il [registro della ricerca](docs/research_log.md) conserva la sequenza delle scelte.

## Risultati principali

| Passaggio | Risultato e interpretazione |
|---|---|
| [Hall 2011](results/metrics/hall_lancet.json) e [Hall 2024](results/metrics/hall_figure_1gh.json) | A 365 giorni 80,527 contro 80,5 kg. Nella ricostruzione 2024 RMSE del peso 0,501 punti percentuali (pp). |
| [STEP 1, M09](results/metrics/calibration.json) | PD0/Emax originale, RMSE 0,356 pp. Soppressione di riferimento al tetto di 1600 kcal/giorno. |
| [STEP 4](results/metrics/clinical_validation.json) | Dopo il passaggio a placebo +6,69 kg simulati contro +6,10 kg stimati a 48 settimane. |
| [STEP 1 Extension](results/metrics/clinical_validation.json) | A 52 settimane +16,74 contro +12,00 kg appaiati. Scarto +4,74 kg. |
| [Washout, M13](docs/technical_report_m13.md) | Alle visite 24 e 28 di STEP 4 l’RMSE passa da 2,309 pp con risposta azzerata a 1,132 pp con risposta residua. Il denominatore è il peso alla settimana 20. |
| [Stabilità](results/metrics/system_analysis.json) e [identificabilità](docs/technical_report_m14.md) | Raggio settimanale ridotto 0,93013. Una trasformazione congiunta PK/PD lascia invariato il peso anche aumentando la concentrazione del 5,26%. |

## Controllo M15–M16

Il [progetto M15](docs/technical_report_m15.md) confronta stop, rampe, comando costante, proporzionale sul peso, piano ottimo ad anello aperto (OL) e controllo predittivo non lineare (NMPC). La [verifica M16](docs/technical_report_m16.md) mantiene lo stesso stato iniziale entro profilo. Le differenze sono calcolate prima dell’arrotondamento.

| Profilo | Vantaggio NMPC centrale su Stop a 12 settimane | A 48 settimane |
|---|---:|---:|
| STEP 4, supporto mantenuto | 3,87 kg | 0,32 kg |
| Extension, supporto interrotto | 7,78 kg | 0,65 kg |

L’Extension M16 termina alla settimana di studio 116. Il confronto storico arriva alla 120. OL e NMPC centrali coincidono nell’Extension. In due degli otto scenari perturbati STEP 4, NMPC coincide con Stop. Non emerge una superiorità generale del predittore.

[Politiche](src/cibernetica/control.py) · [Ottimizzazione](src/cibernetica/optimal_control.py) · [Metriche](results/m16/metrics.csv) · [Serie settimanali](results/m16/traces.csv) · [Altri risultati](results/)

## Limiti

Dal solo peso la ricostruzione degli stati è mal condizionata. NMPC usa stati ideali, un orizzonte diverso da OL e coordinate basali potenzialmente disallineate negli stress. Gli otto scenari congiunti esplorano controesempi. L’AUC misura esposizione. Le [evidenze sugli eventi avversi](docs/m12_evidence.md) non identificano un modello dinamico del rischio. Il controllore è verificato in simulazione e manca una validazione clinica.

## Elaborati per l’esame

| Materiale | File |
|---|---|
| Relazione | [PDF](report/relazione_finale.pdf) · [LaTeX](report/relazione_finale.tex) |
| Presentazione completa, 36 slide | [PowerPoint con note](presentation/final_canva/Presentazione_Cibernetica_Fisiologica.pptx) · [PDF](presentation/final_canva/Presentazione_Cibernetica_Fisiologica.pdf) |
| Sintesi, 15 slide | [PowerPoint](presentation/final_canva/Presentazione_Cibernetica_Fisiologica_Sintesi.pptx) · [PDF](presentation/final_canva/Presentazione_Cibernetica_Fisiologica_Sintesi.pdf) |
| Esposizione, 24 minuti indicativi | [Copione PDF](presentation/final_canva/Copione_Cibernetica_Fisiologica.pdf) · [Word](presentation/final_canva/Copione_Cibernetica_Fisiologica.docx) |
| Preparazione orale | [Domande e scheda finale](presentation/final_canva/Domande_e_Risposte_Esame.pdf) · [Word](presentation/final_canva/Domande_e_Risposte_Esame.docx) |
| Verifiche | [Manifest delle figure](presentation/final_canva/Sources_Manifest.md) · [Canva, accesso del proprietario](https://www.canva.com/design/DAHdn1fGPas/view) · [Verifiche Office](presentation/final_canva/QA_Report.md) · [Audit finale](docs/exam_release_audit.md) |

Il materiale in `report/m12/` e la presentazione Beamer `presentation/esame_finale.*` documentano la fase storica M12. La consegna corrente è quella indicata in tabella.

## Installazione e riproduzione

In un ambiente Python 3.12 pulito, dalla radice del repository dopo l’attivazione dell’ambiente virtuale, eseguire

~~~sh
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest -q
python -m streamlit run app.py --server.address 127.0.0.1
~~~

Il [simulatore](app.py) include i preset storici e il [pannello M16](delivery/control_panel.py). Per replicare i risultati consultare la [guida](docs/getting_started.md) e i [comandi di audit](docs/exam_release_audit.md). Per compilare la relazione con pdfLaTeX e BibTeX usare `python -m scripts.build_m12 --output-dir build/exam`. Il nome storico dello script è conservato per compatibilità.

## Riferimenti scientifici

- Bilancio energetico in Hall et al. 2011, Webappendix e Fig. 3. Regolazione dell’appetito in Hall 2024, Methods, Tab. 1 e Fig. 1G–H. [Hall 2011](https://doi.org/10.1016/S0140-6736(11)60812-X) · [Hall 2024](https://doi.org/10.1002/oby.24027)
- STEP 1, Fig. 1B e Tab. 3. STEP 4, Fig. 2C e Tab. 2–3. STEP 1 Extension, Fig. 1A e Tab. S1. [STEP 1](https://doi.org/10.1056/NEJMoa2032183) · [STEP 4](https://doi.org/10.1001/jama.2021.3224) · [Extension](https://doi.org/10.1111/dom.14725)
- Tollerabilità gastrointestinale in Wharton et al. 2022, Fig. 1–2 e Tab. S2. Parametri PK nella revisione FDA, sez. 4.1.1 e Tab. 4.1.4. [Wharton](https://doi.org/10.1111/dom.14551) · [FDA](https://www.fda.gov/media/166020/download?attachment=) · [Registro delle fonti](docs/scientific_references.md)
