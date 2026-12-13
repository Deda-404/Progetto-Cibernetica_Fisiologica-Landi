# Audit della consegna M00–M16

**13 dicembre 2026 · READY per la revisione accademica.** I materiali sono consultabili e la riproduzione locale dei risultati congelati ha superato i controlli sotto indicati. La decisione riguarda la consegna in bozza. Revisione, autorizzazione al merge, tag, release e invio ai docenti restano separati.

## Versioni e confini

- Base verificata su `origin/main` prima e dopo la preparazione degli elaborati, `89c7fd1535aff96afb885780bc00af72411f8eae`. [PR 12](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/pull/12) e [PR 13](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/pull/13) integrate. [Actions della base](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/actions/runs/49102624938) riuscite.
- Commit finale degli elaborati su `codex/final-academic-release-m16` prima della chiusura documentale, `702f3ee5c3334f5c4e189f7deb19271f73d4b7cb`. Relazione in `a56e0b6`, presentazione ed esame in `75e3e06`, normalizzazione del tracciato SVG in `702f3ee`.
- Il commit che contiene questo verbale è identificato da `git log -1 --format=%H -- docs/exam_release_audit.md`. Il suo SHA e l’esito delle [Actions del ramo](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/actions?query=branch%3Acodex%2Ffinal-academic-release-m16) sono riportati nella PR dopo il push. Il commit di pubblicazione su main sarà determinato soltanto dopo la revisione.
- Nessuna modifica a modello, codice del simulatore, protocolli, dati, parametri stimati, calendari, risultati archiviati, test o soglie. Nessuna ricalibrazione M09 o risintonizzazione. Gli script di composizione editoriale usano risultati esistenti. Il materiale M12 è storico. [Note per la futura release](release_notes_v1.0-exam.md).

## Verifica scientifica

| Fase | Controllo e riscontro |
|---|---|
| M00–M03 | Bilancio dimensionale in kcal/giorno, conversione di ECF da litri, segno del richiamo e soluzione esponenziale nel limite lineare. Hall 2011, Fig. 3 a 365 giorni, 80,527 contro 80,5 kg e 18,074 contro 18,1% di massa grassa. Hall 2024, Fig. 1G–H, RMSE 0,501 pp e bias +0,485 pp sul peso. È una ricostruzione delle curve. |
| M04–M06 | PK apparente in mg equivalenti, concentrazione in nmol/L, eliminazione con rapporto CL/V e controllo analitico della dose singola. Solo il deposito salta. Soppressione saturante normalizzata all’esposizione di riferimento. Metabolismo inizialmente in equilibrio e trasferimento dell’intero stato alla sospensione. |
| M07–M09 | Predizione storica distinta dalla selezione successiva. Eventi avversi aggregati con finestre proprie. RMSE 0,356 pp su STEP 1 per PD0/Emax originale. Stima della soppressione al limite superiore. Dopo il cambio STEP 4 +6,69 kg simulati e +6,10 kg secondo l’estimand treatment policy. Extension +16,74 contro +12,00 kg appaiati a 52 settimane. |
| M10–M12 | Invariante di Forbes e modo neutro. Raggio locale ridotto 0,93013. Analisi di sensibilità e robustezza M10 ricontrollata sugli archivi senza ripetere le riottimizzazioni. Schema M11 e analisi M12 distinti dal problema di controllo. La sorveglianza degli eventi dopo lo stop è incompleta. |
| M13 | A 24 e 28 settimane di studio, RMSE 1,132 pp con washout e 2,309 pp con soppressione rimossa subito. Su sette visite i 1,566 pp ancorati alla settimana 20 hanno un denominatore diverso dai 1,54 pp di M09. |
| M14 | La trasformazione congiunta di volume, clearance, semisaturazione e soppressione mantiene identica la risposta a riferimento fisso. Con s = 0,95 la concentrazione cresce del 5,26% e lo scarto di peso resta entro 1,43 × 10⁻¹³ kg. |
| M15 | Salto prima del flusso di sette giorni. Jacobiani sulla superficie vincolata, rango effettivo 5/6 per raggiungibilità e osservazione con il solo peso alla soglia relativa 10⁻⁸. L’aggiunta di C migliora il condizionamento. Nessun osservatore operativo. P satura tra zero e uno. OL considera 27 piani su 48 settimane, NMPC 9 + 9 + 3 su orizzonti di otto, con ripianificazione ogni quattro. |
| M16 | 132 combinazioni, 90 ottimizzazioni riuscite, nessuna violazione. Verifiche di costo, somma, AUC, ruvidità e dominanza sulla griglia. Il vantaggio nominale di NMPC centrale su Stop scende da 3,87 a 0,32 kg in STEP 4 e da 7,78 a 0,65 kg nell’Extension dopo 36 settimane a comando nullo. |

Le equazioni e i localizzatori delle fonti sono nella [relazione](../report/relazione_finale.pdf), nel [registro](parameter_registry.md) e nel [manifest delle slide](../presentation/final_canva/Sources_Manifest.md). Le medie digitalizzate mantengono le [definizioni d’origine](../data/processed/README.md). STEP 4 era già stato esplorato. L’Extension deriva dalla coorte STEP 1. Il confronto retrospettivo non costituisce una verifica clinica indipendente.

Il limite quantitativo più evidente è lo scarto di +4,74 kg a 52 settimane nell’Extension. Il confronto M16 termina a 48 settimane, con Stop a +16,59 kg. Il diverso orizzonte predittivo di OL e NMPC, lo stato ideale, il disallineamento dei basali e gli otto scenari congiunti impediscono conclusioni generali. In S2 e S7 di STEP 4 NMPC coincide con Stop. Nell’Extension nominale il piano OL centrale coincide con NMPC centrale. AUC e rischio clinico restano distinti. Manca una dinamica identificata degli eventi avversi.

## Esecuzione e criteri

Ambiente Windows, PowerShell, Python 3.12.10 in un nuovo ambiente virtuale. Dipendenze fissate nel progetto, NumPy 2.2.6, SciPy 1.15.3, Matplotlib 3.10.7, pytest 8.4.2 e Streamlit 1.50.0. Variabile `OPENBLAS_NUM_THREADS=1`. Build scientifico separato dalle dipendenze documentali.

| Controllo | Evidenza |
|---|---|
| Installazione e test | `pip check` senza conflitti. 159 test superati in 258,58 s, comprese le prove del simulatore. Nessun cambiamento dei criteri per il replay. |
| Simulatore | Avvio locale in modalità headless. Risposte `ok` da `/_stcore/health` e HTTP 200 sulla radice. Preset storici e pannello M16 coperti dalla suite. |
| Fondamenti, M07, M09 e M12 | 7 + 4 + 2 + 1 file numerici riprodotti identici byte per byte. Otto PNG con codifica diversa, dimensioni e valori di tutti i pixel RGB identici. Le figure PDF M12 sono state rigenerate per la relazione. |
| M13 e M14 | 23 e 5 file rispettivamente, comprese le figure, identici byte per byte. |
| M15 e M16 | 21 hash della [base congelata](../results/m15/baseline.sha256) verificati con LF. Identità binaria per local.json, metrics.csv, traces.csv e 14 figure PNG/SVG. Solo timing.csv varia come previsto. Differenze relative di AUC R12–Flat inferiori a 3 × 10⁻¹³, entro 10⁻⁶. |
| Relazione | 29 pagine, 10 capitoli, 17 riferimenti BibTeX, nessuna citazione irrisolta o riga eccedente nel log finale. Avviso bibliografico su fascicolo senza volume per [Cochrane CD015092](https://pubmed.ncbi.nlm.nih.gov/41161683/). È conservato il riferimento con DOI. |
| Esposizione | [Controlli Office e Canva](../presentation/final_canva/QA_Report.md). 36 slide principali, sintesi di 15, copione di 37 pagine e 51 domande con scheda finale. Nessuna prova cronometrata dal vivo. |
| Diff e distribuzione | Percorsi relativi della consegna verificati, analisi dei file versionati e dei pacchetti Office per percorsi locali e schemi comuni di credenziali. Il solo riscontro testuale da esaminare era parte dell’URL EMA. Nessuna credenziale individuata. Solo dati aggregati, nessuna nuova copia di articoli. Nessuna modifica a licenza, visibilità o accesso Canva. |

Il controllo dei riferimenti riguarda la coerenza con le fonti archiviate, i DOI e i localizzatori. Non certifica diritti di terzi e non comprende una nuova estrazione indipendente di ogni punto degli studi. Un criterio di Windows ha bloccato l’estensione nativa di FontTools per i PDF. Il replay M12 e la compilazione sono riusciti con la distribuzione pure Python 4.69.1 dello stesso pacchetto in un percorso di build dedicato, senza alterare la protezione del sistema.

## Come ripetere i controlli

Dopo la creazione dell’ambiente secondo la [guida](getting_started.md), dalla radice con ambiente attivo. I comandi di calibrazione e riottimizzazione storica restano esclusi.

~~~sh
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest -q --durations=4
python -m simulations.hall_linear --output-dir build/exam/basic
python -m simulations.hall_lancet --output-dir build/exam/basic
python -m simulations.hall_appetite --output-dir build/exam/basic
python -m simulations.hall_figure_1gh --output-dir build/exam/basic
python -m simulations.semaglutide_pk --output-dir build/exam/basic
python -m simulations.integrated_pkpd --output-dir build/exam/basic
python -m simulations.weight_regain --freeze --prediction-dir build/exam/m07/predictions
python -m simulations.weight_regain --prediction-dir build/exam/m07/predictions --output-dir build/exam/m07
python -m validation.clinical_validation --calibration results/metrics/calibration.json --output-dir build/exam/m09
python -m scripts.m12_analysis --output-dir build/exam/m12
python -m validation.m13 --output build/exam/m13
python -m analysis.m14 --output build/exam/m14
python -m scripts.m14_figures --output build/exam/m14
python -m analysis.control_linearization --output build/exam/control-m15
python -m simulations.control_benchmark --output build/exam/control-m16 --workers 2
python -m scripts.control_audit --second build/exam
python -m scripts.control_figures --m15 build/exam/control-m15 --m16 build/exam/control-m16
python -m scripts.build_m12 --output-dir build/exam
git diff --check origin/main HEAD
~~~

## Manifest SHA-256

Hash dei file consegnati, con normalizzazione CRLF → LF per CSV e JSON. Una nuova esportazione Office può variare nei metadati. I file scientifici seguono i criteri di confronto sopra riportati.

| File | SHA-256 |
|---|---|
| [relazione_finale.pdf](../report/relazione_finale.pdf) | `e943b3c9be839f3e236c085750363dc096b306deb07b51c87a13481192f20493` |
| [Copione_Cibernetica_Fisiologica.docx](../presentation/final_canva/Copione_Cibernetica_Fisiologica.docx) | `510f3ac3b4327d6e0f6b9c5227be147912a49164f6fd122f55426266e3213b75` |
| [Copione_Cibernetica_Fisiologica.pdf](../presentation/final_canva/Copione_Cibernetica_Fisiologica.pdf) | `decf166b910a713fdf6a19bdf7a4f1b95f1683212e4d3ed0627222b5478820b0` |
| [Domande_e_Risposte_Esame.docx](../presentation/final_canva/Domande_e_Risposte_Esame.docx) | `aa2408bfd781cd560c61d16fa7f419fc272d87433d510362d72ec6bce6158c5a` |
| [Domande_e_Risposte_Esame.pdf](../presentation/final_canva/Domande_e_Risposte_Esame.pdf) | `1606a49d3d721abd6442051abbd54cecdf03299796ecc1f79ed54836f5037c2f` |
| [Presentazione_Cibernetica_Fisiologica.pdf](../presentation/final_canva/Presentazione_Cibernetica_Fisiologica.pdf) | `0138ca5658f6a4eab0d516867f61501653116a2a5a6ffb9bc858c2be2c917098` |
| [Presentazione_Cibernetica_Fisiologica.pptx](../presentation/final_canva/Presentazione_Cibernetica_Fisiologica.pptx) | `c26b2da597ae2441cac85cd235b0df9422e0ded78a1b535ba0ad97be0b2a13a1` |
| [Presentazione_Cibernetica_Fisiologica_Sintesi.pdf](../presentation/final_canva/Presentazione_Cibernetica_Fisiologica_Sintesi.pdf) | `3d10aace82279e6fa28bec9222bfe40e2578a433bb409ad85e51bb11d5585f47` |
| [Presentazione_Cibernetica_Fisiologica_Sintesi.pptx](../presentation/final_canva/Presentazione_Cibernetica_Fisiologica_Sintesi.pptx) | `67fa38ccdf9bc5473ef4df606cab56d4f0582ae4b6626229f11885f023ab2810` |
| [calibration.json](../results/metrics/calibration.json) | `2988c21be7f81ef54006c005c0b1cb691d37e8e72db6b99e7c3982cc880b42aa` |
| [metrics.json](../results/m13/metrics.json) | `597c73798ce7120798aa4f294611a44a619238431ecdb2db2fb902a7ffdde5cc` |
| [diagnostics.json](../results/m14/diagnostics.json) | `de69d35076865f66eae70f478a761ef30bb781ca4608dad14d519c123d6e6660` |
| [local.json](../results/m15/local.json) | `4a19595b9bfd6f4e592aeebecb4e28ac84e03d47a43f99074f7c21d2167a4d0d` |
| [metrics.csv](../results/m16/metrics.csv) | `157b288bdb04376d05cde64697e63165d239752f7106e484b63606627f9ff6fa` |
| [traces.csv](../results/m16/traces.csv) | `c335aa779c6fb5daacedfca5982d84b96302f335dbdfeb3b8b0b6da1500f07c0` |
