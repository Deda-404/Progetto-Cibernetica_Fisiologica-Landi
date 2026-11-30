# Verifica della presentazione

## Base e evidenza scientifica

Base Git `796e5f6229376ea1d90e321296e584436ac8a5e3` di `main`. Il ramo di consegna è `codex/final-canva-presentation`. Il lavoro editoriale è contenuto in questa cartella.

Il confronto con relazione, documentazione, codice, CSV, JSON, figure e bibliografia ha verificato equazioni, segni della retroazione, condizioni di salto, unità, scale temporali e natura dei parametri. Il [manifest](Sources_Manifest.md) indica per ogni slide i file e i localizzatori bibliografici. I nuovi grafici usano i risultati archiviati o il simulatore con la configurazione congelata. Le visite cliniche digitalizzate restano marcatori distinti dalle traiettorie simulate. Le barre categoriali mostrano percentuali di persone o giorni per episodio secondo le definizioni delle fonti.

| Verifica | Esito |
| --- | --- |
| Hall M02 e M03 | A giorno 365, +0,0271 kg e −0,0264 pp di grasso rispetto ai valori arrotondati. Per la ricostruzione Hall 2024, RMSE del peso 0,501 pp e bias +0,485 pp. |
| Calibrazione STEP 1 | Solo 11 visite on-treatment per braccio, a pari peso. PD0/Emax originale, RMSE 0,356 pp. Ampiezza della soppressione al limite superiore. |
| Confronti clinici | STEP 4 ed Extension valutati senza rifit. La sospensione STEP 4 ha RMSE ancorato 1,54 pp e uno scarto in kg a fine fase di +0,59. Nell’Extension resta +4,74 kg contro il dato appaiato. |
| Stabilità e incertezza | Attrazione locale sulla foglia di Forbes. Incertezza dai quantili degli scenari propagati, senza livello di copertura clinica. |
| Sicurezza | Frequenze, episodi, durate, serietà e finestre conservano i rispettivi denominatori. La raccolta tardiva disponibile lascia aperta la quantificazione del rischio per finestra. |
| Software | `OPENBLAS_NUM_THREADS=1`, Python 3.12, NumPy 2.2.6, SciPy 1.15.3 e Streamlit 1.50.0. Suite completa `python -m pytest -q`, 132 passati. |

La documentazione registra 2,5 mg nell’intestazione della Tab. 1 del PDF locale di Hall 2024 e 2,4 mg in Methods, Results e Fig. 1G–H. La presentazione usa i coefficienti pubblicati nella ricostruzione fenomenologica e il regime 2,4 mg dal protocollo STEP. I valori ~0,76 e ~0,37 nmol/L descrivono due diverse origini temporali del washout, sette settimane dall’ultima dose e sette settimane dalla prima dose omessa. Le differenze fra le curve per visita e gli endpoint pubblicati restano esplicite.

## Integrità e resa grafica

| Criterio | Riscontro |
| --- | --- |
| Slide e note | 30 slide, 30 note del relatore e numerazione identica nel PDF. |
| Elementi | 19 figure quantitative, anche multipannello, 8 tabelle native e 6 schemi a blocchi. Dieci riquadri di equazioni separati, con sorgenti vettoriali. |
| Pacchetto PPTX | Archivio ZIP integro. 147 parti XML o RELS analizzate e 202 relazioni interne risolte. 29 risorse grafiche incorporate. |
| PowerPoint | Apertura in Microsoft PowerPoint 16.0, canvas da 960 × 540 pt. Esportazione di tutte le slide in PNG 1920 × 1080 e in PDF. |
| Impaginazione | Ispezione dei render e controllo dei limiti delle caselle in PowerPoint. Nel primo giro sono state corrette etichette strette, ritagli di grafici e la selezione delle serie nel grafico dei residui. Verifica finale senza eccedenze rilevate. |
| PDF e Word | Presentazione di 30 pagine, copione di 40 pagine e PDF separato di 9 pagine con 27 domande. Il PDF del copione deriva dal DOCX aperto con Word 16.0. Tutte le pagine sono state renderizzate per la verifica. |
| Animazioni | Comparse native su 5 slide PowerPoint: roadmap, metodo, architettura, PK e salti. Sono presenti nella sequenza PowerPoint e nella struttura Open XML salvata. |
| Canva | Verificati titolo, dimensioni, numerazione e note su tutte le pagine. Le 30 note corrispondono al testo del PowerPoint. Le anteprime sono state confrontate con il PowerPoint per titoli, formule, grafici, tabelle e schemi. I diagrammi sono statici. [Progetto e dimensioni](Canva_Link.md) |

[Contact sheet da PowerPoint](assets/contact_sheet.png)

## Riproduzione

Dal root del repository, con le dipendenze scientifiche del progetto, Poppler, Office per Windows e il runtime documentale con `@oai/artifact-tool`, `python-docx` e `pypdf`:

1. Predisporre `build/final-canva` e rendere i moduli Node disponibili in questa cartella. Copiare `source/deck.mjs` in `build/final-canva/deck.mjs`.
2. Eseguire `node build/final-canva/deck.mjs --equations` e `python -m presentation.final_canva.source.assets` con l’ambiente scientifico del progetto.
3. Eseguire `node build/final-canva/deck.mjs` e `python -m presentation.final_canva.source.script` con il runtime documentale.
4. Eseguire `presentation/final_canva/source/export_office.ps1 -Round Final` e `python -m presentation.final_canva.source.check Final`.

I sorgenti scientifici, le serie CSV originali e gli archivi JSON restano quelli del commit di base.
