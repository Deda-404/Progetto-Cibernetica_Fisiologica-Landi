# Roadmap della ricerca

La priorità è spiegare il recupero ponderale dopo sospensione. Gli scenari passano da verifiche numeriche a confronti con dati longitudinali indipendenti. I file indicati per le milestone aperte sono deliverable previsti.

| Milestone e stato | Obiettivo, dipendenze e file | Fonte, test e accettazione | Limite |
| --- | --- | --- | --- |
| M00 · completata | Allineamento a GitHub e ambiente Python. `AGENTS.md`, `pyproject.toml`, `requirements.txt`, `README.md`. | Installazione del pacchetto in venv e verifica della storia Git. | Sviluppo sul branch dedicato. |
| M01 · registro iniziale completato | Repertoriare fonti, parametri, unità e disegno di verifica. M00. `docs/scientific_references.md`, `docs/parameter_registry.md`. | DOI, localizzatori e ruolo dei dati per Hall e STEP. Revisione da approfondire per modulo. | Seminario protetto da password. Curve cliniche da estrarre in M09. |
| M02 · completata | Riprodurre bilancio energetico e composizione corporea. M01. `metabolism.py`, `hall_nonlinear.py`, simulazioni e test. | Hall et al. (2011), appendice, eq. 1–15 e Fig. 3 del testo principale. Test di soluzione analitica, bilancio, limite lineare e valori finali mostrati nella Fig. 3. | Benchmark su un esempio pubblicato di simulazione. |
| M03 · in corso | Riprodurre feedback proporzionale, rampa $P(t)$ e plateau. M02. `appetite.py`, benchmark e dati derivati. | Hall (2024), Tab. 1 e Fig. 1. Verificato il modello ridotto. Ricostruzione non lineare con RMSE di 0,50 punti percentuali sul peso in Fig. 1G. Verificare origine dello scarto e completare confronto con massa grassa, apporto e dispendio prima della PK/PD. | Parametri arrotondati e dettagli della simulazione non riportati. |
| M04 · da avviare | Implementare PK sottocutanea con dosi discrete, assorbimento ed eliminazione. M01, M03. `pk.py`. | Strathe et al. (2023) e documentazione regolatoria. Verificare salti nel deposito, continuità nella concentrazione, non negatività, emivita e accumulo. | Popolazione di riferimento e convenzione apparente $V/F$, $CL/F$ da esplicitare. |
| M05 · da avviare | Confrontare Emax e Hill per apporto e guadagno di feedback. M03–M04. `pd.py`. | Hall (2024), studi dose–esposizione–risposta. Testare assenza d’effetto a concentrazione nulla, monotonia e saturazione delle ipotesi. | I dati aggregati sul peso possono confondere $E_{max}$, $EC_{50}$, $n$ e modulazione di $k$. |
| M06 · da avviare | Integrare spazio di stato e schema a blocchi. M02–M05. `model.py`, `scenarios.py`. | Hall e fonti PK. Verificare equilibrio, riduzione al modello senza farmaco e continuità degli stati durante gli eventi. | Le mappe concentrazione–apporto e concentrazione–guadagno sono ipotesi del progetto. |
| M07 · da avviare | Simulare prosecuzione e sospensione. M06. `simulations/`, `results/`. | STEP 4 e STEP 1 Extension. Confrontare washout, recupero e traiettoria di prosecuzione, preservando inizializzazione e intervento dietetico di ciascun trial. | Le differenze del disegno sperimentale impediscono di aggregare direttamente i due studi. |
| M08 · condizionata ai dati | Valutare `adverse_effects.py` e lo scenario nausea. M04, M07. | Wharton et al. (2022), Fig. 2 e supplemento. Servono serie temporali e informazione sufficiente a distinguere insorgenza e risoluzione. | Una curva di prevalenza da sola identifica al più un bilancio fra i due flussi. |
| M09 · da avviare | Estrarre dati, stimare parametri con `least_squares` e verificare su dati riservati. M06–M07. `data/processed/`, `identification/fit.py`, `validation/`. | STEP 1 per calibrazione, STEP 4 per verifica primaria, Extension per verifica correlata. Riportare RMSE, MAE, residui ed errore relativo dove il denominatore è informativo. | Registrare estimand, incertezza di digitalizzazione e uso precedente dei dati da parte di Hall. |
| M10 · da avviare | Analizzare poli, Jacobiano, sensibilità e incertezza. M06 e M09. `analysis/stability.py`, `sensitivity.py`, `identifiability.py`. | Verifica nel limite lineare e lungo le traiettorie periodiche, profili di likelihood e perturbazioni dei parametri. | Gli intervalli sul fit dei dati medi descrivono incertezza del modello di gruppo. |
| M11 · da avviare | Redigere la relazione e valutare un simulatore interattivo. M09–M10. `docs/`, `results/`, `app.py` se utile. | Riproduzione dell’intera pipeline in ambiente pulito e tracciabilità delle figure. | L’interfaccia è facoltativa. |

## Scenari

| ID | Ingresso o confronto | Stato |
| --- | --- | --- |
| S01 | Baseline in equilibrio senza farmaco | Verificato in M02 |
| S02 | Restrizione calorica continua e ripristino dell’apporto | Verificato nella formulazione lineare |
| S03 | Trattamento con profilo temporale pubblicato | Rampa fenomenologica ridotta verificata in M03, esposizione prevista in M06 |
| S04 | Prosecuzione dopo il run-in | Previsto in M07 |
| S05 | Sospensione e washout | Previsto in M07 |
| S06 | Variazione di massa grassa iniziale e BMI | Previsto in M02 e M10 |
| S07 | Variabilità della risposta farmacologica | Previsto in M10 |
| S08 | Tollerabilità gastrointestinale | Condizionato a M08 |
