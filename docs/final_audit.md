# Audit della consegna accademica

Base di confronto `06033c0`, merge della milestone M12. La revisione rende leggibile il percorso scientifico, semplifica l’albero di consegna e rende il build finale autonomo dagli strumenti editoriali M11. Il repertorio di benchmark, con i dati e la provenienza, rimane il riferimento del replay.

## Organizzazione

| Funzione | Collocazione |
| --- | --- |
| Consegna e simulatore | Relazione e slide finali con sorgenti e PDF. Interfaccia `app.py`, adattatore `delivery/simulator.py` e schema vettoriale usato dai documenti. [Relazione](../report/relazione_finale.tex) · [Slide](../presentation/esame_finale.tex) |
| Riproducibilità | Modello, identificazione, analisi, simulazioni, verifica clinica, test e script di build. CSV derivati con registri di provenienza, JSON, residui e figure di riferimento. [Guida ed esecuzione](getting_started.md) · [Dati](../data/processed/README.md) · [Risultati](../results/) |
| Documentazione scientifica | Equazioni, fonti, parametri, protocolli fissati prima della stima e rapporti di verifica. [Modello](mathematical_model.md) · [Parametri](parameter_registry.md) · [Evidenze cliniche](m12_evidence.md) |
| Storia scientifica | Proposta iniziale, roadmap, registro di ricerca e audit M11, con gli hash del materiale congelato. [Proposta](project_proposal.md) · [Roadmap](roadmap.md) · [Registro](research_log.md) · [Audit M11](audit_m11.md) |
| Materiali editoriali archiviati | Relazione precedente, sintesi A4, slide estese e brevi, scaletta e domande, manifest e generatore storici. L’indice preliminare è consultabile nello snapshot M12. [Consegna M11](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/tree/14df8b1) · [Indice preliminare](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/blob/06033c0/docs/report_outline.md) |

Per riprodurre gli impaginati storici si può aprire un worktree al commit `14df8b1` e usare il suo `python -m scripts.build_delivery`. Dati grezzi e PDF della letteratura sono gestiti localmente. [Registro dei dati grezzi](../data/raw/README.md)

## Provenienza delle decisioni

La concezione, la scelta del problema e della semaglutide, gli obiettivi e la direzione scientifica sono attribuiti ad Alessio De Dato in base alle indicazioni ricevute per la consegna. La proposta versionata all’avvio (`ee65297`) riscontra il quesito ponderale, la scelta di Hall, il disegno PK/PD e i ruoli dei tre studi STEP. La tabella segue le scelte tecniche e le evidenze disponibili. La cronologia attesta quando compaiono i materiali. Le fonti e i protocolli consentono di valutare selezione e interpretazione clinica, mentre l’implementazione, le verifiche e la revisione editoriale sono attività di sviluppo assistito documentate in relazione. [Proposta iniziale](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/blob/ee65297/docs/project_proposal.md) · [Relazione, cap. 1](../report/m12/01_introduzione.tex)

| Decisione | Evidenza e motivazione |
| --- | --- |
| Problema di ricerca e semaglutide | La proposta parte dal recupero dopo l’ultima dose. Il calendario settimanale e la cessazione programmata negli studi STEP permettono di studiare un cambio di ingressi con uno stato iniziale ereditato. [Proposta](project_proposal.md) |
| Quattro obiettivi | La proposta privilegia il recupero e prevede di valutare la fattibilità di un’estensione per la nausea. La consegna M12 formalizza i quattro obiettivi su peso e sicurezza durante e dopo il trattamento. [Quattro domande](../report/m12/01_introduzione.tex) · [Evoluzione](research_log.md) |
| Hall come riferimento | Il bilancio del 2011 separa le riserve e offre un limite lineare verificabile. Il feedback del 2024 dà una legge per il richiamo dell’appetito e una rampa di confronto. M02 e M03 misurano gli scarti rispetto agli esempi pubblicati. [Fondamenti](../report/m12/02_fondamenti.tex) · [Equazioni e verifiche](m12_evidence.md) |
| Farmacocinetica | L’idea di introdurre l’esposizione è nella proposta. M04 formalizza il deposito e il compartimento centrale apparente con parametri tipici FDA. La soluzione a dose singola e la sovrapposizione controllano l’integrazione. [PK](../src/cibernetica/pk.py) · [Parametri PK](parameter_registry.md) |
| Farmacodinamica | La proposta distingue soppressione dell’apporto e modulazione del guadagno. M05 formalizza PD0 e PD1, con mappa Emax/Hill ancorata a un’esposizione di riferimento derivata. M09 mantiene PD0/Emax con partizione originale perché il vantaggio di PD1 è sotto le soglie fissate. [PD](../src/cibernetica/pd.py) · [Protocollo](identification_protocol.md) |
| Sistema integrato | M06 accoppia esposizione, apporto e bilancio con propagazione tra eventi. Bilancio, salti e continuità vengono verificati separatamente. [Modello e stabilità](../report/m12/03_modello.tex) · [Integrazione](../src/cibernetica/model.py) |
| Scenari di trattamento e interruzione | La proposta definisce le fasi. M07 le traduce nei calendari STEP 4 e Extension, distinguendo prosecuzione del supporto e sua cessazione. La previsione M07 è congelata prima della digitalizzazione delle curve di confronto. [Scenari](../simulations/weight_regain.py) · [Archivio M07](../results/predictions/README.md) |
| Studi per stima e verifica | La proposta assegna i ruoli a STEP 1, STEP 4 ed Extension. M09 specifica visite, estimand, pesi e controlli e congela il fit prima della verifica (`a4649dd`, `d771da3`). [Protocollo](identification_protocol.md) · [Verifica](../validation/clinical_validation.py) |
| Limiti degli eventi avversi | M08 esplicita l’ambiguità dei tassi di nausea a partire dalla prevalenza. M12 conserva intensità, serietà, durate e finestre e tratta gli eventi dopo l’ultima dose come analisi descrittiva. [Valutazione della nausea](nausea_assessment.md) · [Fonti e finestre](m12_evidence.md) |

## Lettura dal punto di vista del docente

| Verifica | Riscontro |
| --- | --- |
| 1. Problema scelto | Il quesito sul recupero, la popolazione obiettivo e le coorti effettive sono espliciti. [Introduzione](../report/m12/01_introduzione.tex) |
| 2. Scelta di Hall | Il bilancio spiega le scale metaboliche e il feedback dà un meccanismo per il plateau e il recupero. [Fondamenti](../report/m12/02_fondamenti.tex) |
| 3. Formulazioni ed estensioni | Il modello distingue il bilancio e il feedback pubblicati dalle ipotesi di accoppiamento PK/PD e dalle scelte esplorative. [Modello](../report/m12/03_modello.tex) · [Parametri](parameter_registry.md) |
| 4. Motivazioni metodologiche | Il criterio di parsimonia, il peso paritario delle visite e la scelta degli ingressi di fase sono documentati. [Metodi](../report/m12/04_metodi.tex) · [Protocollo](identification_protocol.md) |
| 5. Riproduzione dei risultati | Hall 2011 concorda con i valori arrotondati entro 0,0271 kg e 0,0264 pp di grasso al giorno 365. Hall 2024 è ricostruito con RMSE del peso 0,501 pp e bias +0,485 pp sulle curve simulate digitalizzate. Il replay dei risultati del progetto è registrato nella sezione seguente. [Benchmark 2011](../results/metrics/hall_lancet.json) · [Benchmark 2024](../results/metrics/hall_figure_1gh.json) |
| 6. Dati della stima | Solo le 11 visite per braccio osservate on-treatment STEP 1 entrano nel fit. Le altre serie conservano la loro definizione, il denominatore e l’asse temporale. [Dati e provenienza](../data/processed/README.md) · [Protocollo](identification_protocol.md) |
| 7. Evidenza di verifica | STEP 4 è esterno al fit e già esaminato in M07. L’Extension proviene dalla coorte di calibrazione. Gli endpoint in kg sono distinti dai residui sulle medie alle visite. [Metodi](../report/m12/04_metodi.tex) · [Risultati](../report/m12/05_risultati.tex) |
| 8. Limiti | L’Extension conserva lo scarto finale +4,74 kg. Collinearità e bound limitano l’attribuzione meccanicistica. La sicurezza tardiva rimane senza stime per finestra. [Discussione](../report/m12/06_conclusioni.tex) |
| 9. Codice e riproduzione | Il modello ha un solo percorso di integrazione per i benchmark e il simulatore, con un ramo separato per la rampa illustrativa dello stile di vita. Le macro della pubblicazione derivano dagli archivi. [Integratore](../src/cibernetica/model.py) · [Build](../scripts/build_m12.py) · [Guida](getting_started.md) |
| 10. Contributo dello studente | La domanda, il disegno e l’interpretazione emergono dalla proposta e dalle motivazioni scientifiche. Le decisioni documentate durante lo sviluppo sono ricostruite sopra con i relativi artefatti. [Proposta](project_proposal.md) · [Relazione](../report/m12/01_introduzione.tex) |
