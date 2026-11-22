# Audit finale M11

La base del replay è `e0a706b`, merge della PR #6 con la correzione `0814842` del guadagno condiviso. M11 usa il codice scientifico e i risultati di quella base. Il fit di riferimento resta PD0/Emax con partizione originale e tetto di soppressione pari a 1600 kcal/giorno. Le istruzioni M11 sono conservate insieme alla consegna storica. [Guida M11](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/blob/14df8b1/docs/getting_started.md)

## Equazioni, fonti e unità

| Controllo | Riscontro |
| --- | --- |
| Bilancio Hall, partizione e feedback | Leggi di bilancio e unità nel Webappendix Lancet, eq. 1–9. Riduzione locale nelle eq. 10–15. Rampa, guadagno e partizione modificata documentati in Hall 2024, Methods e Tab. 1. In M03 resta uno scarto medio di +0,485 pp sulla curva simulata di peso. [Lancet](https://doi.org/10.1016/S0140-6736(11)60812-X) · [Hall 2024](https://doi.org/10.1002/oby.24027) |
| Farmacocinetica, unità e continuità | Modello tipico FDA, sez. 4.1.1 e Tab. 4.1.4. Volume e clearance apparenti, concentrazione convertita da mg/L a nmol/L. Dose discontinua nel deposito, stato centrale continuo. L’errore centrale rispetto alla soluzione analitica è 1,33 × 10⁻¹⁰ mg equivalenti. [FDA](https://www.fda.gov/media/166020/download?attachment=) |
| Identificazione e riferimenti clinici | STEP 1 Fig. 1B per l’obiettivo, STEP 4 Fig. 2C ed Extension Fig. 1A per i residui. Le variazioni in kg usano STEP 4 Tab. 2 (treatment policy) ed Extension Tab. S1 (differenze appaiate). I CSV conservano popolazione, denominatore, coordinate e incertezza di lettura. [Dati](../data/processed/README.md) |
| Stabilità, sensibilità e ammissibilità | Invariante di Forbes con raggio ridotto M09 0,93013 e modo trasversale unitario. Correzione di k₀ applicata a entrambi i bracci STEP 1. Tutte le 35 riottimizzazioni e le 256 propagazioni Sobol archiviate rispettano i controlli del dominio. [M10](technical_report_m10.md) |

## Esecuzione e criteri di accettazione

Ambiente pulito Windows, Python 3.12.10 con NumPy 2.2.6, SciPy 1.15.3, Matplotlib 3.10.7, pytest 8.4.2. Per l’app sono installati Streamlit 1.50.0, Altair 5.5.0 e Pandas 2.3.3. `pip check` ha restituito zero conflitti. I 120 test su `e0a706b` e i 128 test sulla consegna con Streamlit sono passati. Il collaudo include i tre protocolli M09, il replay di M07 e PD1, il cambio di preset, la rampa e il blocco del confronto osservativo su scenari modificati. Il processo Streamlit ha risposto HTTP 200 al controllo locale di servizio.

| Replay | Criterio | Esito sul sistema di audit |
| --- | --- | --- |
| M00–M01 | Base Git, installazione, fonti e registri | Merge e dipendenze verificati. Fonti e dati tracciati nel materiale della consegna. |
| M02–M06 | Sei script e confronto con l’archivio | Sei JSON e CSV dei residui M03 identici byte per byte. Sei PNG rigenerati con pixel uguali e codifica binaria diversa. |
| M07–M08 | Previsione congelata, confronto e decisione sugli stati | CSV e JSON congelati M07 rigenerati con gli stessi byte. JSON e residui del benchmark identici. PNG identico per pixel. M08 è una verifica metodologica documentata e non aggiunge simulatori. |
| M09 | Replay della stima preregistrata e benchmark separati | La calibrazione riprodotta è identica byte per byte. JSON e CSV del benchmark con la configurazione congelata e con quella riprodotta sono identici. I tre PNG sono identici per pixel. |
| M10 | Replay integrale, diagnosi dei bound, grafici e Sobol | JSON identico byte per byte (SHA-256 `54a155fbf4b0fc5761238c2aed3d3aa4d6b8c3f62e097ce5aec78451abc3091b`). Sei PNG identici per pixel. Risultano ammissibili tutti i 35 candidati nei due bracci e tutte le 256 propagazioni. |
| M11 | Cinque PDF, bibliografia, formato, controllo a schermo | 16 pagine A4, one-page A4, schema vettoriale, 14 slide e 6 slide. Verifica di tutte le pagine con Poppler 26.07.0. Compilazione con MiKTeX 25.12 in due copie di percorsi diversi con gli stessi SHA-256 dei cinque PDF. |

I confronti distinguono identità dei dati (JSON e CSV), uguaglianza dei pixel decodificati e identità dei byte dei PNG. Nei 16 PNG rigenerati le sequenze binarie differiscono e i pixel coincidono. I PDF omettono i percorsi di compilazione e gli identificatori dipendenti dal percorso. L’identità binaria dei cinque PDF è verificata con lo stesso software in due copie della consegna. Altre distribuzioni TeX restano fuori da questo controllo.

## SHA-256 degli archivi congelati

Hash del contenuto con terminatori normalizzati a LF. Verificati dall’implementazione M10 e dal confronto con il replay.

| Artefatto | SHA-256 |
| --- | --- |
| `weight_regain_frozen.csv` | `1704f7064195e3f26d6fdd3b0a33e00693f4cd38dc8f23f7ff2eb1198cde5d46` |
| `weight_regain_frozen.json` | `d49de9f674269f24d4426c7f1a6ac006c5e71a934ca571f5ee303462fb80114d` |
| `calibration.json` | `2988c21be7f81ef54006c005c0b1cb691d37e8e72db6b99e7c3982cc880b42aa` |

## Limiti scientifici

Il riferimento simula +6,69 kg in STEP 4 dopo sospensione (stima clinica +6,10 kg) e +16,74 kg nell’Extension (variazione appaiata +12,00 kg). I residui ancorati indicano un recupero iniziale troppo rapido. I quantili Sobol descrivono scenari con ingressi e dipendenze dichiarati. I risultati di stabilità sono locali e sulla foglia invariante. Le serie aggregate e retrospettive lasciano irrisolta l’attribuzione del recupero a singoli meccanismi. La riproduzione dei risultati usa i CSV versionati, con le incertezze registrate in origine. Il seminario protetto e i PDF della letteratura restano locali.
