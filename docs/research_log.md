# Registro di ricerca

## 18 novembre 2026

Lo sviluppo è partito dal commit `e861fe8`, che conteneva il README iniziale. Sono stati impostati branch dedicato, ambiente Python 3.12, roadmap, fonti, parametri e piano di calibrazione e verifica. La scaletta e i quattro PDF di Hall erano leggibili. Il seminario richiede una password.

| Esperimento | Risultato | Interpretazione |
| --- | --- | --- |
| Modello lineare AJCN con riduzione illustrativa di 300 kcal/giorno | Baseline invariata. Costante di tempo 413,64 giorni. Al giorno 180, −4,81 kg. Al giorno 900, −12,09 kg con restrizione continua e −0,84 kg se l’apporto viene ripristinato al giorno 180. | Il ripristino produce +3,97 kg tra i giorni 180 e 900. Scarto massimo dalla soluzione analitica 1,73 × 10⁻¹⁰ kg. L’ingresso rappresenta una perturbazione dietetica. |
| Lancet 2011, ricostruzione Fig. 3 | 79,88 kg al giorno 180 a fronte di un obiettivo di 80,0 kg. Al giorno 365, 80,53 kg e 18,07% di massa grassa, contro 80,5 kg e 18,1% pubblicati. | I valori finali coincidono alla precisione mostrata. Si assume il 50% dell’energia dai carboidrati e sodio costante. L’esempio pubblicato è una simulazione. |
| Hall 2024, modello ridotto, Tab. 1 | Costante di tempo 158,82 giorni contro 160 tabulati. Equilibrio −19,12 kg contro −19,1 kg tabulati. | Gli scarti sono compatibili con l’uso dei coefficienti arrotondati. |
| Hall 2024, ricostruzione non lineare, Fig. 1G | Su dieci punti del peso simulato, RMSE 0,50 punti percentuali, scarto medio +0,48 e massimo assoluto 0,69. | La ricostruzione sottostima la perdita. Occorre verificare l’inizializzazione, gli ingressi dietetici e le altre uscite della Fig. 1G–H. |

I test automatici verificano equilibri, bilancio energetico, discontinuità dell’ingresso, limite lineare, regressione sulla Fig. 3 e segno del feedback. I [grafici](../results/figures/) e le [metriche](../results/metrics/) sono riproducibili con i comandi del [README](../README.md).

La prossima verifica è il completamento di M03. L’incertezza dovuta all’arrotondamento dei coefficienti e alle ipotesi dietetiche andrà quantificata senza ritarare i parametri sulla curva di riferimento. PK/PD, sospensione farmacologica, calibrazione e verifica clinica restano da sviluppare.

## 18 novembre 2026 · iterazione M03–M04

Base di sviluppo `b6cd572`, merge della prima iterazione su `main`. Il coefficiente di Forbes è ora configurabile e mantiene il valore originale di default. La suite viene eseguita da GitHub Actions su Python 3.12 e 3.13.

### M03 · confronto con Hall 2024

Le quattro ricostruzioni sono confrontate con le **curve simulate** digitalizzate dai pannelli 1G–H. Le osservazioni riportate da Hall sono in un CSV distinto. Provenienza, risoluzione e coordinate di lettura sono nel [registro dati](../data/processed/README.md).

| Uscita | Punti | RMSE | Scarto medio con segno |
| --- | ---: | ---: | ---: |
| Peso | 10 | 0,50 pp | +0,48 pp |
| Massa grassa | 15 | 0,28 pp | +0,27 pp |
| Apporto | 16 | 17,19 kcal/giorno | +14,84 kcal/giorno |
| Dispendio | 15 | 11,56 kcal/giorno | +11,16 kcal/giorno |

Alla settimana 68 le ricostruzioni originale e modificata danno rispettivamente −16,98% e −16,88% di peso, −30,38% e −22,34% di massa grassa, −423 e −489 kcal/giorno di apporto, −369 e −449 kcal/giorno di dispendio. Il marcatore di massa grassa riportato da Hall è circa −22,8%. Isolando l’aumento del coefficiente di Forbes e mantenendo il feedback originale, la massa grassa scende del 21,80%. Con i parametri modificati e il moltiplicatore nominale 3, scende del 21,51%. Il fit modificato pubblicato è descritto in testo e tabella, con le traiettorie dell’autore omesse. [Hall 2024, Fig. 1G–H e Tab. 1](https://doi.org/10.1002/oby.24027).

**Origine dello scarto.** I nove casi a metà cifra intorno a $\rho,\varepsilon$ lasciano un errore medio sul peso fra +0,39 e +0,58 pp. Con carboidrati assoluti costanti, l’RMSE dell’apporto scende da 17,19 a 6,50 kcal/giorno e quello del peso sale da 0,50 a 0,65 pp. Applicando direttamente $\Delta EI=-P-k\Delta W$ al peso digitalizzato su 14 tempi sovrapposti, l’apporto implicito risulta in media 36,3 kcal/giorno sopra le letture di 1H. Usando il peso basale del sottogruppo DXA di STEP 1, l’RMSE fra pannelli scende da 38,5 a 30,0 kcal/giorno e lo scarto medio cambia segno. Il singolo peso basale necessario a chiudere l’identità varierebbe lungo la curva fra 84,0 e 102,7 kg. Questi controlli lasciano aperta l’origine dello scarto esatto e mostrano che la sola dinamica metabolica, la sola scala del peso o l’arrotondamento esaminato non spiegano simultaneamente le curve. Si conservano i coefficienti pubblicati. [STEP 1, Supplementary Appendix, Tabella S1](https://www.nejm.org/doi/suppl/10.1056/NEJMoa2032183/suppl_file/nejmoa2032183_appendix.pdf).

### M04 · verifica del sottosistema farmacocinetico

Il modello tipico della revisione FDA dà un picco a 2,95 giorni dopo una dose singola e un’emivita terminale di 6,70 giorni. La concentrazione media periodica teorica a 2,4 mg settimanali è 75,99127 nmol/L, contro 75,99126 nell’ultima settimana simulata. Le due integrazioni dello schema STEP 4 concordano con la sovrapposizione analitica entro 1,34 × 10⁻¹⁰ mg negli stati. Nel ramo di sospensione, la concentrazione passa da 58,26 nmol/L alla prima dose omessa a 0,76 nmol/L sette settimane dopo l’ultima dose effettiva. [FDA, Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=), [protocollo STEP 4](https://doi.org/10.1001/jama.2021.3224).

Come confronto esterno, la monografia canadese riporta 155 ore di emivita, 119 nmol/L di picco e un’AUC settimanale corrispondente a 87,49 nmol/L di concentrazione media. La ricostruzione tipica dà 160,77 ore, 86,87 nmol/L di picco e 75,99 nmol/L di media. Servono serie temporali di concentrazione comparabili per una verifica predittiva esterna. [Monografia canadese, Tab. 7](https://pdf.hres.ca/dpd_pm/00075043.PDF).

La prossima milestone è M05. La PK è stata verificata in isolamento e le ipotesi farmacodinamiche verranno sviluppate separatamente.

## 18 novembre 2026 · iterazione M05–M06

Base di sviluppo `8eacdff`, merge della PR #2 su `main`. L’integrazione riutilizza i bilanci di Hall, le equazioni PK e il solver a eventi di M04. Sono stati condivisi il calendario nominale, la ricostruzione del basale e la legge di salto per usare gli stessi ingressi e condizioni nei benchmark. I cinque esperimenti precedenti riproducono le metriche esistenti.

### Farmacodinamica esplorativa

La soppressione dell’apporto è coerente con gli studi ad libitum. Gli studi differiscono per finestra di osservazione e misurano pasti in laboratorio. Il trial di Tronieri mostra riduzione persistente dell’apporto al pranzo con attenuazione di alcune differenze soggettive a 40 e 60 settimane. La relazione tra concentrazione e guadagno di feedback resta un’ipotesi. PD0 è il caso più semplice, PD1 consente il confronto meccanicistico e PD2 resta subordinata a misure temporali dell’appetito rispetto all’esposizione. [Friedrichsen et al. 2021](https://doi.org/10.1111/dom.14280), [Blundell et al. 2017](https://doi.org/10.1111/dom.12932), [Tronieri et al. 2026](https://doi.org/10.1016/j.ajcnut.2026.101403).

### Risultati delle simulazioni

| Scenario | Risultato in kg |
| --- | --- |
| S01, nessuna dose | Peso e composizione in equilibrio. |
| S02, schema nominale 68 settimane | Variazione del peso −17,43 con PD1/Emax. Nell’alternativa con deficit esogeno 500 kcal/giorno e soppressione farmacologica 800 kcal/giorno a $C_{\mathrm{ref}}$, −17,63. |
| S03, 104 settimane | Peso −18,70 nel ramo lineare, −18,48 nel ramo non lineare con partizione originale e −17,43 con partizione modificata. Nei due rami non lineari la massa grassa varia di −14,33 e −10,03, la massa priva di grasso di −4,15 e −7,40. |
| S04, dose omessa alla settimana 20 | Recupero funzionale di +7,17 tra la prima dose omessa e la settimana 68. Il guadagno ritorna a 95 kcal/(kg·giorno) e il peso finale è 0,29 kg sotto il basale. |
| S05, confronto fra modelli | RMSE di 1,25 rispetto alla traiettoria di peso del modello fenomenologico di Hall. Analisi fra simulazioni. |
| S06, PD0 e PD1 a 104 settimane | PD0/Emax −11,25, PD0/Hill −11,15, PD1/Emax −18,48, PD1/Hill −18,24. Tutte hanno la stessa soppressione a $C_{\mathrm{ref}}$. |

L’equilibrio teorico lineare a concentrazione di riferimento fissata è −19,12 kg rispetto al basale, con polo −0,006296 giorno⁻¹. Il moltiplicatore settimanale della perturbazione di peso è 0,95679, calcolato dall’ultima settimana a PK periodica. Il peso varia ancora di −0,013 kg fra gli ultimi due campioni separati da una settimana. Variare le tolleranze da $(10^{-5},10^{-7})$ a $(10^{-11},10^{-13})$ modifica il peso nello scenario di sospensione al più di $4.27\times10^{-6}$ kg. Verificati anche equilibrio, riduzione a Hall, continuità agli eventi, positività e bilancio energetico. [Grafico](../results/figures/integrated_pkpd.png) · [Metriche](../results/metrics/integrated_pkpd.json).

### Sensibilità locale e identificabilità

Sono state usate soltanto undici osservazioni **sintetiche** del peso generato da PD1/Hill con partizione originale alle settimane 4–68. Il Jacobiano è calcolato con differenze centrate di passo 0,01 in coordinate logaritmiche per $EC_{50},n,P_\infty,\Delta k_\infty,C_{\mathrm{Forbes}}$. Le ampiezze asintotiche vengono perturbate indipendentemente e poi rimappate al riferimento. I valori singolari sono circa 55,96, 5,43, 2,12, 0,286 e 0,0348 kg per variazione logaritmica unitaria, con numero di condizionamento circa $1.61\times10^3$. Il coseno fra colonne è −0,999 per $EC_{50}$ e $P_\infty$, +0,971 per $P_\infty$ e $\Delta k_\infty$, +0,936 per $n$ e $\Delta k_\infty$. La direzione meno informativa ha una componente dominante sulla partizione.

Per una concentrazione costante, il peso di equilibrio dipende da un rapporto tra soppressione e guadagno totale. Nel limite di esposizione bassa, $P\approx(P_\infty/EC_{50}^n)C^n$. Nel limite di saturazione il peso è poco informativo sulla forma della curva. Il rango numerico sul caso sintetico e i coseni descrivono una sensibilità locale. Non stimano la correlazione di parametri clinici né dimostrano identificabilità strutturale. Il confronto tra ipotesi resta aperto sui dati sperimentali.

La prossima milestone è M07. La simulazione del washout verifica il funzionamento del sistema integrato e non usa le traiettorie cliniche di STEP 4 o STEP 1 Extension per stimare parametri.

## 19 novembre 2026 · M07

Base `5394fb5`, merge della PR #3 su `main`. La suite di partenza ha superato 82 test. Il commit `509d0be` salva gli ingressi, i parametri e le previsioni giornaliere prima di estrarre in modo sistematico le serie cliniche di verifica. La ripetizione del freeze in una directory separata ha riprodotto entrambi gli SHA-256 nella stessa installazione Python 3.12. Gli esiti riassuntivi pubblici erano già noti al progetto. Non si è effettuato alcun fit su STEP 4 o STEP 1 Extension. I dati STEP 1 sono stati acquisiti per M09. [Previsione congelata](../results/predictions/README.md) · [Registro dati](../data/processed/README.md).

### Previsione principale PD1/Emax con partizione originale

| Fase | Peso a inizio fase → finale (kg) | Δ peso (kg) | Δ peso (% di $W_s$) | Perdita precedente recuperata | Velocità media (kg/settimana) | Metà recupero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S07-A, STEP 4 prosecuzione | 98,44 → 89,57 | −8,87 | −9,01% | −101,3% | −0,185 | — |
| S07-B, STEP 4 sospensione | 98,44 → 102,65 | +4,21 | +4,28% | 48,1% | +0,088 | Oltre l’orizzonte osservato |
| S07-C, Extension | 87,97 → 105,12 | +17,15 | +19,49% | 97,3% | +0,330 | 9,52 settimane |

In STEP 4 la perdita simulata al termine del run-in è 8,76 kg contro 11,1 kg osservati nel FAS congiunto. Da settimana 20 a 68 il modello dà −9,01% nel braccio di prosecuzione e +4,28% nel braccio di sospensione. Le stime *treatment policy* di Tab. 2 sono −7,9% (IC 95% −8,6; −7,2) e +6,9% (5,8; 7,9). In kg il recupero è +4,21 nel modello e +6,1 stimati (5,1; 7,0). Il contrasto di variazioni in kg tra A e B è −13,08 nel modello e −13,2 nella stima. Per B le prime due velocità simulate sono +0,20 e +0,21 pp/settimana del peso iniziale contro +0,15 e +0,18 dalla figura. Nelle ultime otto settimane la simulazione è quasi piatta (+0,01 pp/settimana) mentre la curva cresce ancora (+0,14). La figura suggerisce circa metà della perdita recuperata alla visita finale. Il passaggio della soglia ricade nella risoluzione di lettura. [Rubino et al., Tab. 1–2, Fig. 2C](https://doi.org/10.1001/jama.2021.3224).

Nell’Extension il modello prevede +17,15 kg contro +12,0 kg osservati come differenza appaiata tra 68 e 120 settimane (DS 8,4, n=197). Rispetto al peso alla sospensione sono +19,49% contro +14,8% (DS 10,7). Rispetto al peso iniziale sono +16,24 pp contro +11,6 pp (DS 7,7). Dalla figura le prime sette settimane valgono +3,4 pp contro +6,71 simulate, quasi il doppio. Il modello recupera metà della perdita in 9,5 settimane. La stima interpolata della curva osservata è circa 25,5 settimane su visite rade. Alla fine il modello recupera il 97,3% della perdita contro circa il 68% ricavato dalla figura. Le medie assolute osservate a 68 e 120 settimane sono 87,5 e 99,0 kg, con campioni di numerosità diversa. [Wilding et al., Fig. 1A e Tab. 2](https://doi.org/10.1111/dom.14725) · [Appendix S1, Tab. S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9542252.1/DOM-24-1553-s002.docx).

| Scenario | Visite post-passaggio | RMSE / MAE dall’inizio del trial (pp) | RMSE / MAE sottraendo l’errore al cambio (pp) |
| --- | ---: | ---: | ---: |
| S07-A | 7 | 2,00 / 1,97 | 0,49 / 0,36 |
| S07-B | 7 | 2,59 / 2,51 | 0,68 / 0,48 |
| S07-C | 4 | 4,68 / 4,65 | 4,08 / 4,04 |

L’errore di ancoraggio spiega gran parte dello scarto nativo in STEP 4. Nell’Extension, anche dopo averlo sottratto, lo scarto finale è +4,54 pp. I residui puntuali permettono di verificare il cambio di segno o di pendenza senza interpretare l’RMSE come incertezza statistica. [Grafico](../results/figures/weight_regain.png) · [Metriche](../results/metrics/weight_regain.json) · [Residui](../results/metrics/weight_regain_residuals.csv).

### Quanto spiegano PK e retroazione

Dopo sette settimane dalla prima dose omessa, nei due bracci di sospensione la concentrazione simulata scende da circa 58–59 a 0,37 nmol/L e la soppressione farmacodinamica dell’apporto da 708–714 a circa 9 kcal/giorno. Il guadagno torna da circa 54 a 94,5 kcal/(kg·giorno), vicino a 95. La massa grassa e la massa priva di grasso aumentano rispettivamente di 2,88 e 1,33 kg in B e di 13,22 e 3,92 kg in C. Il rapido washout avvia il recupero, mentre la sua evoluzione su mesi dipende dal nuovo bilancio energetico e dalle condizioni iniziali.

I controfattuali partono dagli stessi stati alla sospensione. Lasciando svanire la soppressione ma fissando il guadagno al valore iniziale, il recupero finale simulato è +1,73 kg in B e +16,06 kg in C. Il ripristino del guadagno aggiunge quindi +2,48 e +1,08 kg in queste simulazioni. Alla settimana 7 le differenze sono +1,12 e +1,83 kg. Eliminando subito gli effetti PD, anziché seguire la PK, si anticipa il recupero alla settimana 7 di +0,78 kg in B e +1,01 kg in C. A fine fase le differenze sono inferiori a 0,05 kg. L’effetto dinamico del washout è soprattutto iniziale in questa parametrizzazione.

Lo scenario di stile di vita è quantitativamente influente. Conservando il termine di 500 kcal/giorno dopo settimana 68, C recupera 12,88 kg invece di 17,15 e sposta il punto di metà recupero da 9,5 a 15,6 settimane. Il trial documenta la cessazione del supporto, mentre la dinamica delle abitudini dopo la cessazione resta ignota. In B azzerare artificialmente il termine alla randomizzazione aumenta il recupero finale da 4,21 a 8,44 kg. Questi sono contrasti del modello e dipendono dalla rappresentazione dell’intervento. L’ipotesi a gradino in C contribuisce allo scarto iniziale. [STEP 4, Procedures](https://doi.org/10.1001/jama.2021.3224) · [Extension, §§2.1–2.3](https://doi.org/10.1111/dom.14725).

| S07-D | Δ kg A | Δ kg B | Δ kg C |
| --- | ---: | ---: | ---: |
| PD0/Emax, originale | −3,91 | +2,77 | +10,86 |
| PD0/Emax, modificata | −3,01 | +3,53 | +10,69 |
| PD0/Hill, originale | −4,55 | +2,08 | +10,79 |
| PD0/Hill, modificata | −3,68 | +2,82 | +10,63 |
| PD1/Emax, originale | −8,87 | +4,21 | +17,15 |
| PD1/Emax, modificata | −7,47 | +5,34 | +16,92 |
| PD1/Hill, originale | −9,73 | +3,15 | +16,90 |
| PD1/Hill, modificata | −8,47 | +4,16 | +16,72 |

PD0 riduce il recupero simulato in C e prevede una minore perdita durante il trattamento. Il suo minor recupero dipende anche dal minore deficit ponderale alla sospensione. La sostituzione di Emax con Hill ($n=2$) conserva l’effetto a $C_{\mathrm{ref}}$ ma cambia il profilo durante titolazione e washout. La partizione modificata accelera l’aumento precoce nelle configurazioni PD1, mentre in C incide poco sul recupero finale. L’influenza di PD0/PD1 e della partizione include gli effetti sulla fase iniziale e sulle condizioni di sospensione. Nessuna variante è stata selezionata usando l’errore di verifica. [Hall 2024, Methods, Results e Tab. 1](https://doi.org/10.1002/oby.24027).

L’adattamento metabolico esistente evolve con l’apporto, ad esempio in C il termine di termogenesi passa da circa −59 a +138 kcal/giorno in sette settimane. La risalita modererebbe l’accumulo a parità di apporto. I dati di peso non distinguono una previsione errata di questa risposta da un apporto o guadagno troppo elevato. Anche la differenza tra partecipanti selezionati dopo il run-in in STEP 4 e il sottoinsieme di completatori di STEP 1 nell’Extension limita il confronto. Il risultato sostiene una spiegazione meccanicistica parziale: il modello riproduce il verso del recupero, ma i tempi e l’entità non coincidono in entrambi i protocolli. Il fenomeno è interpretato come dinamica del bilancio energetico dopo la cessazione del trattamento. [Hall 2011, Webappendix](https://doi.org/10.1016/S0140-6736(11)60812-X) · [STEP 4, Results](https://doi.org/10.1001/jama.2021.3224) · [Extension, §§2.2–2.4](https://doi.org/10.1111/dom.14725).

La suite completa ha superato 90 test su Python 3.12.10. I controlli M07 verificano continuità degli stati, salto nel deposito durante la prosecuzione, cambio di ingresso nell’Extension, washout, denominatori, soglia e benchmark. Una seconda esecuzione ha prodotto gli stessi hash per grafico, metriche e residui. Per M09 si riserva STEP 1 alla calibrazione, tenendo conto del suo precedente uso da parte di Hall per il fit durante trattamento, e STEP 4 alla verifica primaria. L’Extension rimane una verifica correlata alla popolazione di calibrazione. Una futura modifica motivata dagli scarti M07 richiederà di dichiarare questa dipendenza prima di rivalutare i risultati.

## 19 novembre 2026 · M08–M09

Base `60ab323`, merge della PR #4. Tutti i 90 test di base superati. Il commit `a4649dd` fissa prima della stima il target STEP 1 on-treatment, la funzione obiettivo, i limiti, le metriche e i criteri di selezione. L’analisi M08 distingue incidenza, prevalenza e durata, con prevalenza insufficiente per risolvere separatamente i due flussi senza ipotesi ulteriori verificabili. La mediazione ponderale pubblicata non identifica un effetto della nausea sull’apporto. Il sistema di stato rimane quello di M07. [Valutazione M08](nausea_assessment.md) · [Protocollo M09](identification_protocol.md)

Il commit `d771da3` congela il fit prima del confronto M09. In STEP 1 l’RMSE con partizione originale scende da 0,792 pp per M07 a 0,356 con PD0 e 0,333 con PD1. Il miglioramento incrementale di PD1 resta sotto le soglie predefinite. Si conserva PD0 come riferimento, segnalando che la soppressione raggiunge il tetto di 1600 kcal/giorno. Con la partizione modificata, PD1/Emax è preferito nel confronto di sensibilità. L’aggiunta del termine Hill riduce l’RMSE da 0,339 a 0,163 pp, con vantaggio assoluto insufficiente e modulazione al limite. Tutte le 20 partenze del fit sono archiviate con stato, costo e diagnostica.

Verifica senza rifit. STEP 4 nella configurazione principale dà −6,65 kg in prosecuzione e +6,69 kg in sospensione. L’RMSE dal cambio di fase in sospensione peggiora da 0,68 a 1,54 pp anche se il recupero finale è più vicino ai +6,1 kg stimati. L’Extension rimane sovrastimata (+16,74 contro +12,0 kg appaiati). Nei controfattuali PD1/Emax a partizione originale, il ripristino del guadagno aggiunge 0,37 e 0,14 kg ai due recuperi finali, meno di M07. Il rapporto documenta questa sensibilità e i limiti della trasferibilità dell’ingresso stile di vita. [Rapporto tecnico](technical_report_m08_m09.md) · [Benchmark M09](../results/metrics/clinical_validation.json)

Su Python 3.12.10 passano tutti i 100 test e `pip check`. I test aggiunti comprendono recupero sintetico dei parametri, caso a limite, mancata convergenza, ripetibilità del multi-start, lettura del solo CSV di STEP 1 in calibrazione, conservazione degli hash M07 e distinzione delle scale del benchmark. La rigenerazione della verifica in una directory separata riproduce gli SHA-256 del grafico, delle metriche e dei residui M09.

## 19 novembre 2026 · M10

Base `516eca8`, merge della PR #5. Protocollo fissato in `afa94a6`. I due archivi M07 e la calibrazione M09 sono verificati con SHA-256 prima dell’uso. Le cinque configurazioni hanno equilibri locali attrattivi sulla foglia di Forbes. La mappa settimanale ridotta ha raggi spettrali 0,930–0,955. Il modo unitario dello spazio completo corrisponde all’invariante. La PK è praticamente periodica a settimana 68, mentre persistono differenze metaboliche dalla sua orbita. Dopo sospensione, l’emivita PK di 6,70 giorni è più breve della costante lenta di circa 103 giorni in M09 originale. [Equilibri e orbita](technical_report_m10.md)

Su STEP 1, alzare il tetto nominale 1600 porta la stima soltanto a 1600,43 kcal/giorno. Nelle otto riottimizzazioni ai bound con $k_0$ perturbato si applica la stessa variazione a semaglutide e placebo. Con tetto 2000, $k_0$ al 90% e al 110% dà soppressioni di 1489,82 e 1711,83 kcal/giorno e deficit di 388,62 e 435,09 kcal/giorno. Il costo profilato conferma la compensazione fra soppressione e modulazione e migliora al valore inferiore di EC50 esplorato, con partizione originale e $n=1$. Le 35 riottimizzazioni sono fisicamente ammissibili in entrambi i bracci. Gli hash e le previsioni nominali M09 coincidono con l’archivio.

Tutte le 256 simulazioni Sobol nei due protocolli sono ammissibili. Per M09 l’intervallo empirico 5–95 del recupero nell’Extension è 15,54–17,98 kg, sopra il valore appaiato osservato di 12,0 kg. Il mantenimento illustrativo del deficit dà 13,22 kg, contro 16,74 con azzeramento. Le rampe brevi ritardano il recupero iniziale. Il disegno separa l’incertezza di parametro dalla scelta di un ingresso. [Rapporto e grafici](technical_report_m10.md)

In locale passano 120 test su Python 3.12.10 e `pip check`. Ai controlli sistemistici si aggiungono il test della perturbazione di $k_0$ su entrambi i bracci, il confronto con e senza cache e la verifica dei margini fisici del placebo e del braccio semaglutide.

Ricomponendo le componenti in una cartella separata si ottengono gli stessi SHA-256 per il JSON e i sei grafici. Il confronto Git conferma l’identità dei dati, del codice fisiologico e degli artefatti precedenti.

## 19 novembre 2026 · M11

Base `e0a706b`, merge della PR #6. La consegna raccoglie risultati, equazioni e incertezze di M00–M10 in una relazione LaTeX, uno schema vettoriale, una sintesi A4 e due presentazioni. Il simulatore didattico richiama i riferimenti congelati e usa gli stessi moduli di simulazione. I confronti clinici sono circoscritti ai preset esatti. [Manifest storico](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/blob/14df8b1/docs/delivery_manifest.md) · [Audit M11](audit_m11.md)

## 21 novembre 2026 · M12

Base `e0bee7a`, merge della PR #7. La revisione analizza quattro esiti e preserva modello, calibrazione, dati e prodotti M00–M11. Per STEP 1 e STEP 4 si riportano differenze assolute e IC puntuali di Newcombe. La nausea in STEP 1 aumenta di 26,78 pp (IC 95% 22,69–30,61). Dopo il run-in STEP 4 il contrasto prosecuzione meno passaggio a placebo è +15,75 pp (8,83–22,22) per qualsiasi evento GI. Le finestre dei trial non separano l’esposizione residua dal rischio tardivo. L’Extension misura peso e biomarcatori senza sorveglianza sistematica degli EA.

Verificati i tre hash congelati, `pip check`, 128 test alla base e 132 nel ramo M12. La rigenerazione separata riproduce i cinque grafici vettoriali, il JSON e i PDF nell’ambiente locale. [Fonti e riproduzione M12](m12_evidence.md) · [Relazione](../report/relazione_finale.pdf) · [Presentazione](../presentation/esame_finale.pdf)

## M13 · verifica preliminare del 4 dicembre 2026

Base remota `eb8b99436837f124f440109f9eec3838cc4937c2`, branch `codex/m13-withdrawal-validation`. La verifica degli archivi M07 e della calibrazione M09 con `analysis.references.verify_archives()` ha riprodotto i tre SHA-256 attesi. La domanda riguarda la differenza di RMSE tra il washout M09 e l’azzeramento controfattuale della PD dopo il passaggio a placebo. La verifica è retrospettiva. Phase 0 e le milestone precedenti avevano già esaminato esiti STEP 4 e dell’Extension. Il rapporto locale di Phase 0 (§K.2, K.4 e K.6) proponeva la scala percentuale da settimana 0 e documentava differenze simulate anche a sette settimane. L’autorizzazione M13 fissa il riferimento a settimana 20 e assegna A al washout e B all’azzeramento immediato, invertendo le lettere della proposta. Il controllo seguente precede l’esecuzione di qualsiasi confronto M13.

| Fonte primaria o regolatoria | Riscontro per l’endpoint autorizzato |
| --- | --- |
| Rubino et al., Fig. 2C, p. 1421, e Tab. 2, p. 1420 | La curva osservata in-trial esprime variazioni percentuali dal peso alla settimana 0. La tabella riporta la variazione dal momento della randomizzazione alla settimana 68 e distingue kg e percentuali. [DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224) |
| FDA, NDA 215256, Clinical Review, Fig. 40, p. 135 (PDF p. 145), CSR 4376 Fig. 14.2.8 | Curva osservata in-trial con riferimento alla settimana 20, barre di un errore standard e un’unica serie per braccio su due scale. La didascalia identifica il punto separato 68* come stima **in percentuale**. La fonte permette di leggere la percentuale alle visite 24 e 28. L’asse destro da solo non documenta il calcolo separato della media delle variazioni individuali in kg. [Figura originale](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=145) |
| Novo Nordisk, studio NN9536-4376, sinossi del CSR, Tab. 3, p. 12 di 18 | Nel braccio placebo il peso medio alla randomizzazione è 95,4 kg. Alla settimana 68 le stime treatment policy sono +6,87% e +6,06 kg. Moltiplicando la stima percentuale per il peso medio si otterrebbero +6,55 kg. Questa verifica riguarda la definizione della misura ed è distinta dalle osservazioni delle visite precoci. [Sinossi originale](https://portal.dimdi.de/data/ctr/O-7005737-1-0-E8325B-20230719143708.pdf) |
| FDA, stessa revisione, Fig. 41, p. 136 (PDF p. 146) | Medie dei pesi assoluti osservati. Nel braccio placebo contribuiscono 268, 267 e 265 partecipanti alle settimane 20, 24 e 28. La sottrazione della media dei 268 alla media dei presenti a ogni visita produce una differenza tra medie con composizione variabile. Servirebbe il peso medio iniziale dei presenti a ciascuna visita o la loro variazione media appaiata. La didascalia riporta il trial 4376 e il richiamo di fonte indica 4375. [Figura originale](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=146) |
| ClinicalTrials.gov, NCT03548987, risultati | L’outcome in kg della fase randomizzata copre le settimane 20–68. [Registro dei risultati](https://clinicaltrials.gov/study/NCT03548987?tab=results) |

La revisione FDA conservata localmente ha SHA-256 `886db858d085d8ca9012e2a7f3958d4eed7622e93fac4b625edcc48e2463d7a1`. La sinossi ha SHA-256 `720397df2e28123ee5f7c66b39a87949cd426da9c2be14b0045de713c4297fe9`. Le pagine delle figure FDA sono state rasterizzate con Poppler e controllate leggendo assi, legenda, numerosità e nota al punto 68*. Non sono stati estratti valori per calcolare l’RMSE.

Per l’Extension, la Tab. S1 pubblica +12,0 kg (DS 8,4 kg) su 197 differenze appaiate nel braccio ex semaglutide fra settimane 68 e 120. I +16,74 kg del precedente M09 sono una previsione di gruppo inizializzata sull’ExAS. Coincidono unità e intervallo temporale, mentre la simulazione non ricostruisce il sottogruppo dei 197. La fine del supporto strutturato sullo stile di vita e la selezione al follow-up limitano l’attribuzione dei +4,74 kg al washout. [Wilding et al., §§2.1–2.4, Tab. 2 e Tab. S1, DOI 10.1111/dom.14725](https://doi.org/10.1111/dom.14725)

**Decisione iniziale, risolta con l’emendamento seguente.** Nelle fonti esaminate manca la conferma diretta della variazione media in kg dal peso individuale alla settimana 20 per entrambe le visite precoci. Il protocollo richiede autorizzazione per adottare un’altra misura. Una possibilità è mantenere braccio, settimane e riferimento individuale, usando l’RMSE in punti percentuali sulla curva in-trial della Fig. 40. L’endpoint originario in kg resta pendente. Il confronto dei modelli, la soglia e i risultati M13 restano da determinare secondo il protocollo che verrà confermato.

### Emendamento autorizzato e protocollo congelato prima delle simulazioni

Il 4 dicembre 2026 il titolare ha autorizzato l’RMSE in punti percentuali alle settimane 24 e 28, nel braccio passato a placebo, rispetto alla settimana 20. Si conservano la calibrazione STEP 1, gli endpoint secondari direttamente confrontabili e la separazione fra dati osservati e stimati. A indica washout e B indica ablation. Si usa il modello originale PD0/Emax selezionato in M09, senza stima o selezione sui dati qui valutati. Il seed storico del fit è 26009. M13 è deterministica. I parametri nominali e i bound rimangono quelli dell’archivio verificato.

**Misura.** Nel trial si osserva la media per visita di 100 × (peso individuale alla visita / peso individuale alla randomizzazione − 1). Nel modello si applica la stessa trasformazione alla traiettoria rappresentativa usando il proprio stato a settimana 20. Il modello non genera una distribuzione di individui, quindi resta un’approssimazione della media delle variazioni individuali. L’ancora è esattamente zero e viene esclusa dai punteggi. Il punto 68* stimato è separato dalle visite osservate. Nessuna conversione fra percentuali e kg. [Protocollo NN9536-4376, §10.3.1, pp. 48–49](https://cdn.clinicaltrials.gov/large-docs/87/NCT03548987/Prot_000.pdf#page=51) · [FDA, figura 40](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=145)

**Digitalizzazione.** Pagina PDF 145, Poppler a 150 dpi, 1275 × 1650 px, origine in alto a sinistra. Sono stati letti i centri dei marcatori e le numerosità sotto il grafico. La scala percentuale ha zero a y=434,5 e +8 a y=296,5. Si conserva 8 × (434,5 − y) / 138 arrotondato a 0,01 pp per il calcolo. L’accuratezza grafica è circa ±0,25 pp, pari a circa quattro pixel, inclusi spessore del marcatore e calibrazione. Alle settimane 24 e 28 la lettura delle barre ±1 SE nel braccio placebo è limitata dalla risoluzione. Si adottano inviluppi conservativi rispettivamente di 0,25 e 0,35 pp per la semilunghezza di una barra visibile. [Coordinate e dati osservati](../data/processed/m13_step4_fda40.csv)

**Regola decisionale.** Residuo = simulato meno osservato. Media semplice delle due visite. Si definisce vantaggio di A come RMSE(B) − RMSE(A), in pp. Soglia descrittiva simmetrica 0,50 pp, pari a due volte l’incertezza grafica. Una perturbazione delle letture di norma quadratica media ≤0,25 pp può spostare la differenza di due RMSE di al più 0,50 pp per la disuguaglianza triangolare. Per attribuire un vantaggio si richiedono valore nominale oltre soglia, stesso segno su tutto il rettangolo delle letture e sul rettangolo allargato di ±(0,25 + 2 SE) per visita, e stesso segno nei controlli parametrici e numerici. Negli altri casi l’esito primario è inconclusivo. Gli stessi dati perturbati entrano in A e B. Tutti gli spostamenti comuni entro i limiti sono inclusi. Per delimitare l’ampiezza si usa una griglia 201 × 201 con margine Lipschitz per l’interno delle celle. La verifica del segno è esatta ai quattro vertici per la differenza delle somme quadratiche. Questi inviluppi sono scenari di incertezza, privi di interpretazione come intervalli di confidenza congiunti. Nessun test di significatività.

**Sensibilità prestabilite.** Una coordinata per volta su entrambe le fasi e in entrambi i modelli. Variazioni illustrative di ±10% di assorbimento, clearance apparente, volume apparente ed EC50, −10% soltanto della soppressione al riferimento per rispettare il tetto, e ±5% del peso basale con ricostruzione dell’equilibrio Hall. Si conserva la normalizzazione PD di M09. Si ripete il calcolo con DOP853 a tolleranze (rtol, atol) (10⁻⁷, 10⁻⁹) e (10⁻¹¹, 10⁻¹³), contro (10⁻⁹, 10⁻¹¹). Accettazione numerica sulla differenza di RMSE entro 0,001 pp. Risultati nominali e scenari restano distinti.

**Secondari.** Sette visite STEP 4, controllo di prosecuzione con somministrazione e PD ordinarie, finestre post-cambio (8,24] e (24,48] settimane. Extension alle settimane 75, 80, 104 e 120, con finestre (0,12], (12,36], (36,52] dal cambio, sulla differenza in pp della curva riferita a settimana 0 rispetto alla lettura a 68. Per ogni finestra RMSE, MAE, bias, massimo assoluto ed errore all’ultima visita. Ai termini delle fasi si comparano separatamente gli endpoint tabulati nelle unità native, conservando nome statistico e popolazione. In particolare i kg a 68 in STEP 4 sono stime secondo estimand, i kg a 120 nell’Extension sono differenze appaiate. Previsioni quotidiane, uscita PK e soppressione effettivamente applicata completano l’analisi.

**Integrità.** SHA-256 LF della figura 40 digitalizzata `f6122b82c1add6411f5d7e52db106ce5337b4e4c8cc1b3ef183a90a760e33cc7`. STEP 1 `6d85279975c7eed053282806e39c7300541927f4ad8eb60318608abe7d6955b4`, STEP 4 storico `c175110f0fbfcbfb880a828d742aa050b5a601f8d8cfe4cf21a59094691931b7`, Extension `0264bf2a04e3085898d77e74914cbe5ab19687ca5572d7dd1b3ccd74765abe2c`, calibrazione M09 `2988c21be7f81ef54006c005c0b1cb691d37e8e72db6b99e7c3982cc880b42aa`. L’integrazione non legge gli esiti e la valutazione non richiama l’ottimizzatore.

### M13 · Esecuzione e verifica del 6 dicembre 2026

Il protocollo è registrato nel commit `cddf986036ce81d80b8d6787934718a4340854a8`, precedente alle simulazioni. Il commit `13904cb1f48757cbce20664c29d94f0340025c1d` conserva codice, test e risultati. L’ispezione di una valutazione della funzione obiettivo M09 ha rilevato unicamente `step_1.csv` e 22 residui. Nessuna nuova stima. Configurazioni e hash sono in [metrics.json](../results/m13/metrics.json).

**Rettifiche di fonte.** Il riferimento alla formula nel protocollo NN9536-4376 è stato corretto da §9.4 a §10.3.1, pp. 48–49. Nel [Supplement 1 di Rubino et al., DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224) la eTable 2 a p. 10 contiene il peso medio complessivo alla randomizzazione, attribuito a eTable 3 nel CSV storico. La eTable 5 a p. 13 conferma le stime trial product. SHA-256 del supplemento locale `a1110e948a4a5bab503a2c4ee9de8f9fd3607e0ff4a85ad8b2dd515ccdef34d3`. Restano invariati dati, formula, endpoint e regola decisionale.

**Esito.** Alle settimane 24 e 28 l’RMSE è 1,132 pp in A e 2,309 pp in B. Il vantaggio di 1,177 pp supera il criterio descrittivo e conserva il segno in tutti gli scenari prestabiliti. Su sette visite gli RMSE sono 1,566 e 2,085 pp. Entrambi anticipano il recupero. L’Extension conserva una sovrastima di 4,74 kg in A. Il disegno retrospettivo e le medie aggregate limitano le conclusioni causali. [Rapporto, analisi delle incertezze e proposta M14](technical_report_m13.md)

**Controlli.** Baseline di 132 test superata. Con sette test M13 la prima esecuzione completa ha superato 139 test, con zero fallimenti. Il 6 dicembre la ripetizione ha dato 138 superati e un timeout di 30 s nel test preesistente `test_streamlit_default_and_exploratory_group`. Lo stesso test, ripetuto da solo senza modificare il limite, è passato (1/1). Tutti i test M13 sono passati in entrambe le esecuzioni. Nessun conflitto rilevato da `python -m pip check`. Due esecuzioni di `python -m validation.m13` in cartelle distinte hanno prodotto 23 file identici byte per byte nello stesso ambiente Python 3.12.10. Verificata la struttura XML dei dieci SVG. Le ripetizioni controllano il software e la riproducibilità numerica. Il confronto con i dati sperimentali resta distinto.

## M14 · Checkpoint del 6–7 dicembre 2026

La PR 11 è integrata in `d6ba8c26788102e4cb59c9defe96a2eedcd97b11`, stesso albero di `fe1fa20`. Branch `codex/m14-structural-discrepancy`. La richiesta M14 sostituisce la precedente ipotesi di confronto delle strategie di sospensione con un audit della discrepanza. Verificati gli archivi prima delle simulazioni. Riprodotte le previsioni M09 a parametri originali e le 23 uscite M13. Nessun nuovo fit. La calibrazione resta su STEP 1, tetto 1600 kcal/giorno. La Fig. 40 FDA e l’Extension restano dati già esaminati. Anche STEP 10 era noto in M12.

Il commit `3e01771` conserva analisi, test e grafici. Nelle 64 perturbazioni Sobol il vantaggio precoce A resta fra 0,984 e 1,247 pp. Nell’Extension il recupero simulato varia da 14,275 a 18,166 kg. Otto punti fattoriali separati verificano due interazioni. La trasformazione congiunta di CL, V, EC50 e soppressione conserva il peso per costruzione in PD0. Serve un segnale di esposizione per separare la scala PK dalla risposta farmacodinamica se si vogliono stimare insieme. Il [rapporto A–I](technical_report_m14.md) distingue il risultato analitico dai limiti della SVD e propone l’audit H4 prima della verifica di un ingresso H1 osservato indipendentemente.

Baseline 139/139, suite ampliata 144/144 in due esecuzioni, zero fallimenti. Il test Streamlit ha superato la prova isolata e le suite senza modifiche al timeout di 30 s per esecuzione dell’app. Durate della chiamata nelle due suite ampliate 2,82 e 5,99 s. Il precedente timeout non si è riprodotto e la causa resta incerta. La durata complessiva è variata da 68,41 a 1045,19 s, di cui 975,58 s nell’ultima prova per il test storico di recupero di parametri noti. Il test usa un caso artificiale di verifica software. Nessuna variazione dei risultati scientifici. Due generazioni dei cinque file M14 coincidono byte per byte. Dipendenze coerenti con pip check.

Nessun nuovo stato, modifica degli endpoint o strategia terapeutica. L’eventuale protocollo esterno, il trattamento di H1 e ogni stima futura restano soggetti ad autorizzazione.

## 13 dicembre 2026 · M15 e M16

Base `1c544c6d9b34e047d6f7b82f177f51bc3896b268`, merge confermato della [PR 12](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/pull/12), senza commit successivi su main al controllo. GitHub Actions della base completate con successo. [SHA-256 dei 21 archivi CSV/JSON preesistenti](../results/m15/baseline.sha256) sui contenuti Git, con normalizzazione LF al confronto. L'audit ha indicizzato codice, test e documentazione e approfondito le parti pertinenti al controllo, senza una revisione manuale riga per riga dell'intero archivio. M09 e i dati precedenti sono invariati. Nessun fit su STEP4 o Extension. Nessun nuovo stato.

**Sequenza.** `c482b99` congela le impronte e registra la ricerca iniziale. `4dc64f3` registra i [criteri M15](control_design_protocol.md) e il [confronto M16](control_validation_protocol.md) prima dei calcoli. `11c8729` implementa controllori, scenari e diagnostica. `64c201c` documenta [M15](technical_report_m15.md), `2fae984` conserva [M16](technical_report_m16.md), `b6dc958` aggiunge il pannello e la [difesa orale](control_exam_defense.md).

**Ambiente.** Windows, CPython 3.12.10, ambiente virtuale nuovo con requirements-app.txt, numpy 2.2.6, scipy 1.15.3, matplotlib 3.10.7, pytest 8.4.2, altair 5.5.0, pandas 2.3.3, streamlit 1.50.0. pip check senza conflitti. Baseline 144 test superati in 118,21 s. [CI del branch](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/actions/runs/49101428368) su Linux con 157 test superati su ciascuna versione Python 3.12 e 3.13, un modulo opzionale saltato in entrambi i job di base e 9 test superati nel job dedicato al simulatore. Durante la concorrenza locale il test storico dell'interfaccia ha superato una volta il timeout di 30 s. La verifica separata dopo le simulazioni è passata, 2/2 in 7,63 s. Timeout e tolleranze invariati.

**Repliche.** Replay storici nelle cartelle build/control-m13 e build/control-m14. Identità binaria locale di 23/23 e 5/5 file rispettivamente. [Due esecuzioni M15–M16](getting_started.md#replay-m15m16) in processi distinti, sei worker per M16, OPENBLAS_NUM_THREADS=1, stessa macchina. Identici local.json, metrics.csv, traces.csv e le sette coppie PNG/SVG, 17 artefatti. Tempi diversi come previsto. Il primo audit classificava la colonna testuale failures vuota come numerica mancante. Specificato il tipo stringa e verificata l'assenza di messaggi. Il controllo passa e respinge correttamente una copia temporanea con un comando modificato di 0,00001. Nessuna modifica ai dati. Differenza relativa di AUC R12–Flat inferiore a 3·10⁻¹³ in entrambi i gruppi. Controllati i link locali dei documenti modificati, il diff e le figure renderizzate.

**Decisione.** GO per la verifica computazionale. READY per predisporre il consolidamento accademico dopo revisione. Il vantaggio predittivo è nullo in due scenari STEP4 e si attenua dopo lo stop comune. Restano aperte la stima degli stati, la discrepanza tardiva e la valutazione esterna. Il ramo non comprende merge, release o modifiche ai documenti definitivi.
