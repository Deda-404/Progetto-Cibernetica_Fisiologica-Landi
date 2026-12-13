# Roadmap della ricerca

La priorità è spiegare il recupero ponderale dopo sospensione. Gli scenari passano da verifiche numeriche a confronti retrospettivi su dati longitudinali separati dalla calibrazione. L’Extension riutilizza un sottogruppo di STEP 1.

| Milestone e stato | Obiettivo, dipendenze e file | Fonte, test e accettazione | Limite |
| --- | --- | --- | --- |
| M00 · completata | Allineamento a GitHub e ambiente Python. `AGENTS.md`, `pyproject.toml`, `requirements.txt`, `README.md`. | Installazione del pacchetto in venv e verifica della storia Git. | Sviluppo sul branch dedicato. |
| M01 · registro iniziale completato | Repertoriare fonti, parametri, unità e disegno di verifica. M00. `docs/scientific_references.md`, `docs/parameter_registry.md`. | DOI, localizzatori e ruolo dei dati per Hall e STEP. Revisione da approfondire per modulo. | Seminario protetto da password. Curve cliniche da estrarre in M09. |
| M02 · completata | Riprodurre bilancio energetico e composizione corporea. M01. `metabolism.py`, `hall_nonlinear.py`, simulazioni e test. | Hall et al. (2011), appendice, eq. 1–15 e Fig. 3 del testo principale. Test di soluzione analitica, bilancio, limite lineare e valori finali mostrati nella Fig. 3. | Benchmark su un esempio pubblicato di simulazione. |
| M03 · completata come ricostruzione | Riprodurre feedback e rampa $P(t)$. M02. `appetite.py`, `simulations/hall_figure_1gh.py` e dati derivati. | Hall (2024), Tab. 1 e Fig. 1G–H. Verificati quattro output, entrambe le partizioni e sensibilità dello scarto a dieta e arrotondamento. | Le curve del fit modificato e l’inizializzazione esatta non sono riportate. |
| M04 · sottosistema isolato verificato | PK sottocutanea con dose discreta, assorbimento, accumulo e washout. M01, M03. `pk.py` e `simulations/semaglutide_pk.py`. | FDA §4.1.1, Tab. 4.1.4 e STEP 4. Test di eventi, bilancio, continuità, non negatività, emivita, media periodica e confronto con soluzione esatta. | Parametri tipici da STEP 1/STEP TEENS. Il confronto esterno è descrittivo. |
| M05 · implementata e verificata | Confronto Emax/Hill per PD0 e PD1. M03–M04. `pd.py`. | Hall, Strathe e studi sull’apporto. Test di ancoraggio, effetto nullo, continuità, monotonia, saturazione e guadagno non negativo. | $EC_{50}$ e $n$ esplorativi. PD2 rimane condizionata a dati sul ritardo. |
| M06 · integrata e verificata | Sistema ibrido a due rami metabolici, `model.py`, `scenarios.py` e schema a blocchi. M02–M05. | Test su equilibrio, bilancio, continuità, legge di salto, convergenza e limite esatto. Sensibilità locale sul peso sintetico. | Simulazioni preliminari. Le mappe concentrazione–apporto e concentrazione–guadagno sono ipotesi del progetto. |
| M07 · confronto esplorativo completato | Simulare prosecuzione e sospensione con PK/PD–Hall. `simulations/weight_regain.py`, `validation/withdrawal_benchmark.py`. | Previsione congelata prima della digitalizzazione. Confronti separati con STEP 4 e STEP 1 Extension a parità di protocollo nominale. | STEP 4 sottostima il recupero finale. L’Extension mostra un recupero iniziale e finale sovrastimato. |
| M08 · valutazione metodologica conclusa | Verificare la fattibilità di un sottosistema nausea. [Analisi](nausea_assessment.md). | Wharton et al. (2022), Fig. 1–2, Fig. 4, supplemento e dati STEP per sottogruppo. | Gli aggregati non separano insorgenza e risoluzione nella popolazione obiettivo. Il modello conserva gli stati di M07. |
| M09 · identificazione e confronto completati | Stimare con `least_squares` e confrontare sui dati riservati. [Protocollo](identification_protocol.md) · [Rapporto](technical_report_m08_m09.md). | STEP 1 on-treatment per calibrazione, STEP 4 per verifica primaria, Extension per verifica correlata. Benchmark M07 preservato. | Verifica retrospettiva su esiti già esaminati in M07. I residui aggregati lasciano aperta l’identificazione fisiologica. |
| M10 · analisi sistemistica completata | Equilibri, orbita periodica, riduzione di Forbes, sensibilità e robustezza. [Rapporto](technical_report_m10.md). | Verifiche nel limite lineare, profili di costo su STEP 1, test dei bound e scenari Sobol. Configurazioni M07 e M09 conservate. | Stabilità locale sulle foglie di Forbes. Inviluppi di scenario per medie simulate. |
| M11 · consegna scientifica | Relazione, schema, sintesi A4, presentazioni e simulatore Streamlit. [Manifest storico](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/blob/14df8b1/docs/delivery_manifest.md) | [Audit M11](audit_m11.md), controllo dei PDF, test e riproduzione in ambiente separato. | Interfaccia didattica su scenari medi. I limiti di M07–M10 restano pertinenti. |
| M12 · revisione scientifica | [Relazione finale](../report/relazione_finale.pdf), [presentazione finale](../presentation/esame_finale.pdf), grafici e contrasti di sicurezza dei trial STEP. | [Registro delle fonti e riproduzione](m12_evidence.md). Verifica di conteggi, finestre, IC e continuità dei benchmark M00–M11. | Il rischio di EA tardivi resta non quantificabile. La nausea resta un’analisi osservazionale. |

**M13 · Confronto retrospettivo completato.** Il washout riduce l’RMSE precoce di 1,177 pp in STEP 4. Resta una sovrastima di 4,74 kg nell’Extension. [Emendamento e criteri](research_log.md#emendamento-autorizzato-e-protocollo-congelato-prima-delle-simulazioni) · [Risultati e limiti](technical_report_m13.md)

**M14 · Integrata con PR #12.** [Rapporto decisionale A–I](technical_report_m14.md) e [diagnostica](../results/m14/). Il solo peso lascia una simmetria PK/PD e una forte confondibilità fra guadagno e attività. Il vantaggio precoce del washout persiste nei 64 scenari, insieme alla sovrastima tardiva. Restano aperte comparabilità delle coorti e misura indipendente del comportamento.

**M15 · Progetto del controllo.** [Scelta e derivazione](technical_report_m15.md), [letteratura](control_literature_review.md) e [difesa orale](control_exam_defense.md). Plant M09 invariato e analisi locale sulla foglia di Forbes.

**M16 · Verifica computazionale.** [Protocollo](control_validation_protocol.md), [risultati e decisione](technical_report_m16.md). Il consolidamento della relazione e della presentazione segue la revisione dei risultati. Nessuna release in questa fase.

## Scenari

| ID | Ingresso o confronto | Stato |
| --- | --- | --- |
| S01 | Baseline in equilibrio senza farmaco | Verificato in M02 |
| S02 | Restrizione calorica continua e ripristino dell’apporto | Verificato nella formulazione lineare |
| S03 | Trattamento con profilo temporale pubblicato | Rampa fenomenologica verificata in M03 ed esposizione isolata in M04 |
| S04 | Prosecuzione dopo il run-in | Esposizione simulata in M04 e risposta funzionale in M06. Verifica su dati in M07 |
| S05 | Sospensione e washout | Washout simulato in M04 e recupero funzionale in M06. Verifica su dati in M07 |
| S06 | Variazione di massa grassa iniziale e BMI | Quattro combinazioni illustrative confrontate in M10 |
| S07 | Variabilità della risposta farmacologica | Studiata con sensibilità locale e disegni multivariati M10 |
| S08 | Tollerabilità gastrointestinale | Condizionato a M08 |

### Scenari della simulazione M05–M06

Gli identificativi seguenti appartengono all’esperimento integrato. La tabella sopra conserva gli identificativi della roadmap generale.

| ID | Configurazione |
| --- | --- |
| S01 | Assenza di trattamento per 68 settimane. |
| S02 | Calendario nominale STEP 1 per 68 settimane. Controllo separato con un termine costante di stile di vita. |
| S03 | Prosecuzione esplorativa fino a 104 settimane. Modello lineare e due partizioni non lineari a PD invariata. |
| S04 | Prima dose omessa alla settimana 20 secondo il disegno STEP 4. Verifica funzionale fino alla settimana 68. |
| S05 | Confronto PK/PD con la rampa fenomenologica di Hall 2024 su 104 settimane. |
| S06 | Confronto a esposizione identica di PD0 e PD1, ciascuna con Emax e Hill. |

### Scenari M07

| ID | Protocollo simulato |
| --- | --- |
| S07-A | STEP 4, prosecuzione dopo 20 settimane di run-in fino alla settimana 68, con intervento sullo stile di vita. |
| S07-B | STEP 4, prima dose omessa alla settimana 20, seguito fino alla settimana 68 con lo stesso intervento sullo stile di vita. |
| S07-C | STEP 1 Extension, trattamento fino alla settimana 68, poi 52 settimane senza farmaco e senza intervento strutturato sullo stile di vita. |
| S07-D | Otto combinazioni di PD0/PD1, Emax/Hill e partizione originale/modificata, con gli stessi protocolli e scala farmacodinamica di riferimento. |
