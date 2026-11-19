# Indice della relazione

1. **Introduzione.** Omeostasi ponderale, contesto fisiologico della semaglutide, domanda di ricerca.
2. **Stato dell’arte.** Hall 2011 e 2024, confronto con T2D, studi STEP, esperimenti sull’apporto e modello esposizione–peso di Strathe.
3. **Modellazione.** Stato ibrido, PK con eventi, ancoraggio di Emax e Hill, PD0 e PD1, criterio per PD2, feedback, stile di vita e partizione corporea. [Schema a blocchi](block_diagrams/integrated_model.svg).
4. **Implementazione in Python.** Solver a eventi condiviso, modelli di Hall, dati, tracciabilità e verifiche analitiche e numeriche.
5. **Identificazione e analisi.** Equilibrio a concentrazione costante, regime periodico, protocollo di calibrazione su STEP 1, confronto PD0/PD1, diagnostica locale e partizioni separate. [Protocollo](identification_protocol.md)
6. **Simulazioni.** Baseline, confronto Hall–PK/PD e confronto retrospettivo M07/M09 su STEP 4 e STEP 1 Extension, con confronto delle condizioni al cambio e controfattuali. Valutazione metodologica della tollerabilità gastrointestinale. [Rapporto tecnico](technical_report_m08_m09.md)
7. **Discussione e conclusioni.** Interpretazione fisiologica e cibernetica, limiti, generalizzabilità e sviluppi.

**Appendici.** Equazioni e unità, parametri, codice, dati e istruzioni per riprodurre ciascun risultato.
