# Controllo degli elaborati per l’esame

La presentazione principale comprende 36 slide in 16:9. La sintesi seleziona 15 pagine dagli stessi sorgenti e aggiorna numeri e passaggi. I 24 minuti sono una stima basata su 2489 parole con pause. La durata non è stata misurata con una prova dal vivo.

| Oggetto | Verifica del 13 dicembre 2026 |
|---|---|
| PowerPoint 16.0 | Apertura, salvataggio, riapertura, rendering e controllo dei limiti del testo. Nessuno sconfinamento residuo rilevato dopo l’aumento dello spazio per le etichette PD0 e PD1. |
| PPTX principale | 36 note con fonti, 6 tabelle native, 26 immagini, animazioni progressive su 11 slide. Nessuna relazione interna interrotta. |
| Sintesi | 15 note, 4 tabelle, 7 immagini, sequenze progressive su 5 slide. |
| PDF | Titoli, numerazione, rapporto d’aspetto e pagine confrontati con i sorgenti. [Anteprima completa](assets/contact_sheet.png). |
| Word 16.0 | Copione di 37 pagine inclusa la guida iniziale. Fascicolo di 18 pagine con 51 domande per argomento, incluse tutte le 27 sul controllo, e scheda conclusiva. |
| Canva | 36 anteprime a confronto con la versione nativa. Note verificate per tutte le pagine ignorando gli spazi. PDF scaricato e visualizzato, PPTX scaricato, riaperto e renderizzato con PowerPoint. Tutte le pagine e i testi orali sono presenti. |

Il progetto Canva è Full HD (1920 × 1080). Il rendering di verifica delle 51 pagine native è stato eseguito a 3840 × 2160. La risoluzione dei singoli grafici varia con la fonte. L’esportazione PPTX da Canva non conserva le sequenze di animazione di Office. Per questa ragione il repository distribuisce il file nativo, con PDF corrispondente. Non sono state modificate le autorizzazioni di condivisione.

## Rigenerazione

Dalla radice del repository, con le risorse versionate in `assets`, usare Node con `@oai/artifact-tool` 2.8.194 risolvibile da `build/exam`, Python con Matplotlib, Pillow, python-docx e pypdf, Poppler, PowerPoint e Word. Il pacchetto di generazione delle slide è una dipendenza editoriale dell’ambiente di authoring. Per leggere o modificare direttamente i file Office non è necessario installarlo.

~~~powershell
New-Item -ItemType Directory -Force build/exam
python -m presentation.final_canva.source.tail
Copy-Item presentation/final_canva/source/deck.mjs build/exam/deck.mjs
node build/exam/deck.mjs
node build/exam/deck.mjs --short
python -m presentation.final_canva.source.script
& ./presentation/final_canva/source/export_office.ps1 -Round Final
& ./presentation/final_canva/source/export_office.ps1 -Round Final -Short
python -m presentation.final_canva.source.check Final
Copy-Item build/exam/Final/contact_all.png presentation/final_canva/assets/contact_sheet.png
~~~

Questi comandi sovrascrivono gli elaborati locali. Per una verifica indipendente eseguirli in una copia di lavoro separata. Il generatore storico `source/assets.py` documenta la produzione dei grafici precedenti. Il [manifest](Sources_Manifest.md) indica fonti, equazioni e figure effettivamente impiegate. La data e i metadati dei pacchetti Office possono variare.
