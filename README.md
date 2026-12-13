# Semaglutide e regolazione del peso corporeo

Progetto di Cibernetica Fisiologica (260II), Laurea Magistrale in Ingegneria Robotica e dell’Automazione, Università di Pisa. Studente Alessio De Dato. Docenti di riferimento Alberto Landi e Paolo Piaggi.

## Problema

Quanto del recupero medio di peso dopo la sospensione della semaglutide è compatibile con il calo dell’esposizione e la risposta compensatoria dell’appetito? La popolazione obiettivo comprende adulti con obesità senza diabete. I confronti usano le medie delle coorti STEP, che includono anche persone con sovrappeso e comorbidità correlate. Il regime studiato è quello sottocutaneo settimanale dei trial, con mantenimento a 2,4 mg. [Proposta e disegno](docs/project_proposal.md)

## Controllo del recupero · M15–M16

Quanto del vantaggio iniziale rimane dopo 36 settimane senza nuovi ingressi? Il [progetto del controllo](docs/technical_report_m15.md) confronta sospensione, rampe, regolatore proporzionale sul peso, piano ottimo e controllo predittivo ideale. La [verifica computazionale](docs/technical_report_m16.md) separa l'effetto sul peso dall'esposizione e dagli eventi avversi. Tutte le strategie sono simulazioni di gruppo. Il benchmark storico resta disponibile nella prima sezione di Streamlit.

[Protocollo congelato](docs/control_validation_protocol.md) · [Tabelle e figure](results/m16/) · [Riproduzione](docs/getting_started.md) · [Domande d'esame](docs/control_exam_defense.md)

## Obiettivi

1. Descrivere la perdita ponderale durante il trattamento e confrontarla con STEP 1.
2. Descrivere recupero ponderale, washout e risposta metabolica dopo la sospensione in STEP 4 e STEP 1 Extension.
3. Analizzare frequenza, durata e gravità degli eventi avversi durante il trattamento nelle finestre osservate.
4. Esaminare le evidenze sugli eventi avversi dopo l’ultima dose, distinguendo esposizione residua e follow-up tardivo.

## Modello matematico

Il bilancio di Hall 2011 collega apporto e dispendio a massa grassa, tessuto magro, glicogeno, fluidi e termogenesi. Hall 2024 chiude l’anello attraverso la risposta dell’appetito alla variazione di peso. Il progetto sostituisce la rampa di soppressione con una funzione saturante della concentrazione, calcolata da un deposito sottocutaneo e un compartimento centrale con dosi discrete. Il modello di riferimento PD0/Emax mantiene costante il guadagno del feedback. Il candidato PD1 ammette anche la sua modulazione farmacologica. Alla sospensione si omettono le dosi e si propagano gli stati raggiunti, così il peso e la concentrazione restano continui. [Equazioni e unità](docs/mathematical_model.md) · [Registro dei parametri](docs/parameter_registry.md) · [Codice del modello](src/cibernetica/)

## Contributo progettuale

Alessio De Dato ha definito la domanda sul recupero ponderale, scelto la semaglutide e diretto l’impostazione scientifica. La proposta documenta la scelta di Hall, l’accoppiamento fra esposizione e appetito e il ruolo dei tre studi STEP. Il percorso tecnico ha formalizzato gli eventi di dose, la normalizzazione della risposta e il confronto fra modelli. L’analisi si è poi estesa ai quattro obiettivi della consegna, mantenendo la tollerabilità su basi statistico-descrittive per i limiti delle osservazioni. La relazione descrive il supporto degli strumenti informatici allo sviluppo. [Proposta](docs/project_proposal.md) · [Registro della ricerca](docs/research_log.md) · [Decisioni e riscontri](docs/final_audit.md)

## Metodologia

La risposta analitica controlla l’integrazione del bilancio lineare e della farmacocinetica. Le Figure 3 (Hall 2011) e 1G–H (Hall 2024) forniscono esempi pubblicati per la ricostruzione. La stima M09 usa 11 medie osservate *on-treatment* per ciascun braccio di STEP 1, con pari peso per visita. STEP 4 ed Extension sono riservati alla verifica prima della stima e il modello vi è applicato con i parametri congelati. L’analisi di sicurezza usa i conteggi per braccio, differenze assolute e IC puntuali al 95% di Newcombe, conservando denominatori, finestre e durate per episodio. [Protocollo](docs/identification_protocol.md) · [Simulazioni](simulations/) · [Verifica clinica](validation/) · [Provenienza dei dati](data/processed/README.md)

## Risultati principali

**M13 · Recupero precoce dopo il passaggio a placebo.** Alle settimane 24 e 28 di STEP 4, rispetto al peso alla settimana 20, l’RMSE è 1,132 punti percentuali con washout e 2,309 con azzeramento immediato dell’effetto. Entrambi sovrastimano il recupero. Il confronto retrospettivo usa i parametri congelati M09. [Rapporto e abstract](docs/technical_report_m13.md) · [Dati e grafici](results/m13/)

| Obiettivo | Risultato |
| --- | --- |
| Perdita ponderale | RMSE di calibrazione STEP 1 pari a 0,356 pp nei due bracci. A settimana 68, −16,33% simulato contro −16,9% osservato *on-treatment* nel braccio semaglutide (Fig. 1B). |
| Recupero ponderale | In STEP 4 dopo il passaggio a placebo, +6,69 kg simulati contro +6,10 kg (Tab. 2, *treatment policy*). Nell’Extension, +16,74 kg contro +12,00 kg (Tab. S1, 197 differenze appaiate), con errore finale **+4,74 kg** e recupero iniziale più rapido nel modello. |
| Eventi durante il trattamento | In STEP 1 la nausea interessa 577/1306 partecipanti contro 114/655 (Tab. 3). Differenza +26,78 pp, IC 95% 22,69–30,61. La Fig. S8 riporta mediane per episodio di 8 e 6 giorni. |
| Eventi dopo la sospensione | Nella fase randomizzata di STEP 4 gli esordi GI interessano 224/535 continuatori e 70/268 partecipanti passati a placebo (Tab. 3). Il conteggio nel braccio passato a placebo cumula esposizione residua e follow-up più tardivo. Nell’Extension manca una raccolta sistematica degli eventi. |

I dati di peso sono disponibili insieme ai residui per visita. Il dossier di sicurezza documenta anche frequenze degli altri sintomi, intensità, eventi seri e finestre. [Risultati e figure](results/) · [Fonti e analisi di sicurezza](docs/m12_evidence.md)

## Validazione e limiti

L’accordo su STEP 1 è interno alla calibrazione. STEP 4 è una coorte esterna al fit, già esaminata in M07. L’Extension è un sottogruppo di STEP 1. Le verifiche sono quindi retrospettive e distinguono le curve osservate dagli endpoint tabulati. Le traiettorie aggregate lasciano indeterminato il contributo dei singoli meccanismi al recupero. I dati di sicurezza permettono confronti per studio, mentre esordio, persistenza e risoluzione dopo la sospensione richiederebbero osservazioni per finestra e tempi individuali. [Limiti e criteri di verifica](docs/final_audit.md)

## Esecuzione

Con Python 3.12 o 3.13, dalla radice del repository e con un ambiente virtuale attivo.

~~~sh
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest
python -m validation.m13 --output build/m13-replay
python -m scripts.m12_analysis
python -m scripts.build_m12
~~~

La compilazione richiede pdfLaTeX e BibTeX. Il comando `python -m streamlit run app.py --server.address 127.0.0.1` avvia il simulatore didattico. La guida riporta i comandi Windows e Linux e il replay integrale con output separati. [Guida di riproduzione](docs/getting_started.md)

## Relazione e presentazione

- [Relazione scientifica (PDF)](report/relazione_finale.pdf) · [Sorgente LaTeX](report/relazione_finale.tex)
- [Presentazione d’esame (PDF)](presentation/esame_finale.pdf) · [Sorgente Beamer](presentation/esame_finale.tex)

## Riferimenti scientifici

- Bilancio energetico in Hall et al. 2011, Webappendix e Fig. 3. Regolazione dell’appetito in Hall 2024, Methods, Tab. 1 e Fig. 1G–H. [Hall 2011](https://doi.org/10.1016/S0140-6736(11)60812-X) · [Hall 2024](https://doi.org/10.1002/oby.24027)
- STEP 1, Fig. 1B e Tab. 3. STEP 4, Fig. 2C e Tab. 2–3. STEP 1 Extension, Fig. 1A e Tab. S1. [STEP 1](https://doi.org/10.1056/NEJMoa2032183) · [STEP 4](https://doi.org/10.1001/jama.2021.3224) · [Extension](https://doi.org/10.1111/dom.14725)
- Tollerabilità gastrointestinale in Wharton et al. 2022, Fig. 1–2 e Tab. S2. Parametri PK nella revisione FDA, sez. 4.1.1 e Tab. 4.1.4. [Wharton](https://doi.org/10.1111/dom.14551) · [FDA](https://www.fda.gov/media/166020/download?attachment=) · [Registro delle fonti](docs/scientific_references.md)
