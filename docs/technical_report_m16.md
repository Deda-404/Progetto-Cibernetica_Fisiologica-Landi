# M16 · Cosa rimane dopo lo stop comune?

**Risultato principale.** Il vantaggio iniziale si riduce molto durante le 36 settimane a ingresso nullo. Con il costo centrale la differenza NMPC meno Stop passa da −3,87 a −0,32 kg in STEP4 e da −7,78 a −0,65 kg in Extension. In quest'ultimo caso il piano ottimo fisso e l'NMPC producono la stessa azione nominale. La simulazione non dimostra un beneficio specifico della ripianificazione.

[Protocollo congelato](control_validation_protocol.md) nel commit 4dc64f3 · [Modello, costo e limiti di osservazione](technical_report_m15.md) · [Dati numerici](../results/m16/metrics.csv) · [Tracce](../results/m16/traces.csv) · [Tempi](../results/m16/timing.csv)

## Due profili, un orizzonte comune

M09 mantiene i parametri stimati su STEP 1. Profilo STEP4 con supporto mantenuto e riferimento simulato 96,636 kg alla settimana di studio 20. Extension con cessazione del supporto e riferimento 88,387 kg alla settimana 68. Origine locale prima della prima azione alternativa. Gli endpoint comuni corrispondono alle settimane di studio 68 e 116. Le 52 settimane originali dell'Extension rimangono in [M13](technical_report_m13.md). Il recupero Stop a 48 settimane di 16,587 kg è perciò diverso dai 16,736 kg a 52 settimane. Popolazioni, estimand, conteggi e incertezza della digitalizzazione restano quelli di M13. Nessun dato clinico viene aggiunto o confrontato come se provenisse da un braccio di controllo esterno. [Rubino et al., Tab. 1 e Fig. 2C](https://doi.org/10.1001/jama.2021.3224) · [Wilding et al., Tab. 1, Fig. 1A e Tab. S1](https://doi.org/10.1111/dom.14725)

![Quadro nominale di tutte le politiche](../results/m16/summary.png)

Il suffisso degli ottimi indica $r$. Il recupero $R_j=W_j-W_s$ è con segno. Per tutte le righe nominali $\max R_j=R_{48}$. Per distinguere l'andamento iniziale dalla coda si riportano anche $R_{48}-R_{12}$, picco di $W_{j+1}-W_j$ in kg/settimana e integrale trapezoidale di $|R|$ in kg·settimana. La media è $R_{48}/48$. Le concentrazioni delle figure sono campioni pre-evento, non picchi o medie settimanali. La colonna effect è la risposta frazionaria PD. Nelle tabelle AUC in nmol·giorno/L, $TV=\sum|\Delta u|$ e ruvidità $=\sum(\Delta u)^2$. L'ultimo zero della traccia è un marcatore di fine finestra.

| Profilo e strategia | Δ12–48 kg | Picco kg/sett. | IAE | AUC 12–48 | C a 12 nmol/L |
|---|---:|---:|---:|---:|---:|
| STEP4 Stop | 2,84 | 0,438 | 233,4 | 0,095 | 0,010 |
| R12 | 6,82 | 0,516 | 168,2 | 69,0 | 7,13 |
| P | 4,90 | 0,346 | 193,7 | 112,3 | 11,57 |
| OL-0.5 | 8,82 | 0,598 | 147,4 | 559,1 | 57,64 |
| NMPC-0.5 | 6,39 | 0,481 | 162,8 | 272,5 | 28,09 |
| Extension Stop | 6,69 | 1,165 | 589,8 | 0,097 | 0,010 |
| R12 | 10,66 | 0,803 | 496,0 | 69,0 | 7,13 |
| P | 11,27 | 1,165 | 497,3 | 334,8 | 34,51 |
| OL-0.5 e NMPC-0.5 | 13,82 | 0,925 | 433,3 | 574,9 | 59,27 |

![Profili nominali STEP4](../results/m16/STEP4.png)

![Profili nominali Extension](../results/m16/Extension.png)

**Spostamento temporale.** In STEP4 OL-0.5 porta il peso 2,68 kg sotto il riferimento a 12 settimane. Il recupero successivo di 8,82 kg supera quello dello Stop di quasi 6 kg. In Extension l'NMPC centrale utilizza tutto l'ingresso disponibile nei blocchi attivi. A 48 settimane resta un divario contenuto a fronte di AUC 6958 contro 575 con Stop. La concentrazione nominale finale è inferiore a $10^{-8}$ nmol/L in tutte le politiche. La memoria della composizione corporea e degli stati metabolici sopravvive al washout. Non si può inferire un cambiamento dell'equilibrio finale con supporto identico.

## Compromessi e confronti appaiati

![Dominanza tra profili simulati ed estremi degli scarti appaiati](../results/m16/tradeoff.png)

- **Risorse appaiate.** R12 e Flat hanno somma 6 e AUC complessive equivalenti entro il margine relativo preregistrato. In STEP4 la loro AUC 12–48 è rispettivamente 69,0 e 287,5 e il recupero a 48 settimane è 6,344 contro 6,251 kg. In Extension 16,243 contro 16,149 kg. La forma temporale ha quindi effetto anche con la stessa risorsa totale. R12 ha minore ruvidità, 0,080 contro 0,500.
- **Dominanza.** Minimizzando AUC e recupero, R8, R12 e Flat sono dominati in STEP4, solo R12 in Extension. In quattro dimensioni tutte le righe nominali rimangono non dominate, incluse coincidenze. Il vantaggio di regolarità può annullare una dominanza in proiezione. La linea tratteggiata collega punti discreti, senza inferire fattibilità dei segmenti.
- **Sensibilità.** Da $r=0,05$ a $5$ in STEP4 OL scende da 10 a 8 unità e NMPC da 6 a 4. In Extension OL resta a 12 e NMPC scende da 12 a 8. Vincoli e alfabeto limitano la risoluzione. OL vede tutta la coda, NMPC solo otto settimane per volta. Differiscono anche le informazioni e l'orizzonte, quindi il confronto non isola causalmente il valore della retroazione. P usa solo il peso e in STEP4 porta il picco settimanale a 0,346 kg contro 0,438 con Stop, con recupero finale ancora di 6,508 kg.

## Otto scenari congiunti e tre stress separati

Mediana [minimo, massimo] del recupero a 48 settimane, kg. In parentesi l'indice del massimo. Le colonne finali riportano le mediane delle differenze entro scenario contro Stop. I punti sono gli otto iniziali del [disegno M14](../results/m14/scenarios.csv), con nuovi run-in, stesso predittore nominale e stessi ingressi comportamentali previsti per profilo. Le componenti di disturbo non sono campioni da una popolazione.

| Politica | STEP4 | Extension | Δ STEP4 | Δ Extension |
|---|---|---|---:|---:|
| Stop | 6,231 [5,886, 6,715] (S3) | 15,893 [15,272, 16,494] (S6) | 0 | 0 |
| R12 | 5,948 [5,573, 6,430] (S3) | 15,570 [14,999, 16,094] (S6) | −0,319 | −0,321 |
| P | 6,083 [5,733, 6,558] (S3) | 15,510 [14,946, 16,030] (S6) | −0,165 | −0,380 |
| OL-0.5 | 5,776 [5,366, 6,254] (S3) | 15,283 [14,757, 15,734] (S6) | −0,511 | −0,607 |
| NMPC-0.5 | 6,064 [5,242, 6,456] (S5) | 15,340 [14,891, 15,734] (S6) | −0,372 | −0,567 |

![Due casi senza vantaggio rispetto allo Stop](../results/m16/counterexamples.png)

In STEP4 NMPC varia da 0 a 12 unità. In S2 e S7 sceglie sempre zero e coincide con Stop. **Limite della rappresentazione** emerso con le perturbazioni congiunte. Anche fornendo gli stati esatti, lo stesso vettore è letto rispetto a basali diversi. Per glicogeno basale comune, $h_{pred}(x)-h_{plant}(x)=(W_{0,pred}-W_{0,plant})-(F_{0,pred}-F_{0,plant})$. In questi due casi lo scarto è negativo. La figura è una diagnosi successiva all'esperimento, con più parametri variati insieme. Una futura prova separata potrebbe allineare le uscite e isolare questa causa. Si conservano integralmente i risultati preregistrati.

Con PD1 e partizione modificata il confronto Stop/NMPC diventa 6,621/6,435 kg e 17,187/16,810 kg. Il cambiamento combina struttura, stime già archiviate e stato al cambio. Il rumore sul peso sposta la somma di P da 1,610 a 1,716 e da 4,888 a 4,988, con variazioni finali inferiori a 0,006 kg. La sovrastima del compartimento centrale sposta NMPC STEP4 da 6,369 a 6,330 kg a parità di somma e lascia invariata l'Extension. Un solo vettore di rumore e un solo errore sistematico non quantificano rischio o probabilità. Né universalità né superiorità robusta dimostrate.

## Costo computazionale e confini della decisione

132 combinazioni per replica, 90 ottimizzazioni su 90 riuscite, zero candidati scartati e zero violazioni. I 750 punteggi includono le rivalutazioni dei piani OL ai tre pesi. I piani OL sono calcolati una sola volta per gruppo e riusati negli stress. I tempi reali della prima esecuzione concorrente, senza run-in, hanno mediana 3,66 s per P e 39,36 s per NMPC-0.5 su 24 casi. L'ottimizzazione OL condivisa ha richiesto circa 248 s per gruppo oltre all'applicazione. I tempi dipendono fortemente dal carico, i casi senza ottimizzazione hanno zero tentativi. I test forzano separatamente insieme vuoto ed errore del predittore per controllare il ripiego a zero.

**Limite dominante.** La sovrastima M14 di 4,74 kg a 52 settimane nell'Extension è maggiore delle differenze qui ottenute a 48. Il confronto di ordini di grandezza su orizzonti diversi non costituisce una banda d'errore sugli effetti appaiati. I dati M08 e M12 non forniscono una relazione dinamica esposizione–eventi avversi. Nessuna conclusione sulla sicurezza né indicazione terapeutica.

**Da discutere con Landi e Piaggi.** Quale metrica dopo esposizione residua è più informativa? Quale parte dello scarto si separa con misure indipendenti di assunzione, attività, concentrazione e composizione? Per una pubblicazione servirebbero un confronto con pari orizzonte di predizione e osservazione realistica, una coorte esterna riservata e una verifica indipendente della dinamica tardiva. Il contributo del progetto è un confronto riproducibile nel modello ibrido M09, con separazione tra ritardo del recupero, ingresso ed esposizione. La via più parsimoniosa per discutere la retroazione resta P, con NMPC come riferimento ideale.

## Decisione per il checkpoint

**GO per il controllo computazionale.** Stop replica i due follow-up M09 entro il margine stabilito. I due replay concordano anche a livello binario sui risultati scientifici e sulle figure nella stessa macchina. Il costo in secondi varia. Nessuna violazione, i test di regressione e del simulatore passano in [CI](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/actions/runs/49101428368). Il [registro di verifica](research_log.md#13-dicembre-2026--m15-e-m16) include il timeout locale, il controllo dei dati e la correzione dello script di audit.

**READY per il consolidamento accademico dopo revisione.** Presentare prima P, poi OL e NMPC come confronto a informazioni e orizzonti differenti. Portare insieme il grafico della coda e i controesempi. Nessuna validazione clinica del controllore, nessun aggiornamento automatico della consegna definitiva.
