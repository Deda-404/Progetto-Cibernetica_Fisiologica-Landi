# Rapporto tecnico · Tollerabilità, identificazione e verifica clinica

Progetto di Cibernetica Fisiologica, Università di Pisa. La domanda è quanta parte del recupero ponderale medio dopo la semaglutide sia compatibile con la caduta della concentrazione e il ritorno del feedback dell’appetito.

## Decisione M08

Si mantiene il sistema PK/PD–Hall senza stato nausea. Prevalenza, incidenza cumulativa, tasso di episodi e durata mediana riassumono aspetti differenti. Nel bilancio $\dot N=\lambda(C)(1-N)-\mu N$ si osserva il saldo dei flussi. Se l’insorgenza è libera nel tempo, un aumento $\delta$ della risoluzione può essere compensato da $\delta N/(1-N)$ nel tasso di insorgenza. Una curva di incidenza cumulativa del primo evento gastrointestinale aggrega condizioni diverse e non ricostruisce il rischio tempo-variante di nausea. La mediana degli episodi non determina una legge di risoluzione senza una forma distribuzionale assunta. Inoltre STEP 2 include diabete e STEP 4 condiziona il confronto alla tollerabilità nel run-in. La mediazione pubblicata a 68 settimane usa la presenza dell’evento e la variazione ponderale. Da questi aggregati non si ricava una soppressione calorica legata alla nausea. [Analisi M08](nausea_assessment.md) · [Wharton et al., Fig. 1–2 e Fig. 4](https://doi.org/10.1111/dom.14551)

## Disegno M09

Il commit `a4649dd` precede la stima. Il target primario usa 11 visite post-basale per ciascun braccio di STEP 1, serie osservate on-treatment della Fig. 1B. I pesi iniziali sono 105,4 kg per semaglutide e 105,2 kg per placebo dalla Tab. 1. Le stime finali *trial product* e *treatment policy* sono riferimenti descrittivi con definizioni diverse. Il modello assume il calendario nominale. Si minimizza $J=\sum_{a,i}r_{ai}^2$, con $r_{ai}=100[W_a(t_i)/W_{0a}-1]-y_{ai}$. Le visite hanno pari peso. I conteggi disponibili e l’incertezza di lettura della figura non ricostruiscono la varianza né la covarianza longitudinale delle medie. [Protocollo fissato prima del fit](identification_protocol.md) · [STEP 1, Fig. 1B e Tab. 1](https://doi.org/10.1056/NEJMoa2032183)

Si mantiene la PK M04 e il bilancio di Hall. Con $h(C)=C^n/(EC_{50}^n+C^n)$, la soppressione è $P_{ref}h(C)/h(C_{ref})$ e il guadagno è $k_0[1-\eta h(C)]$, con $\eta=0$ in PD0. La legge dell’apporto è $EI=EI_0-D_{sv}-P(C)-k(C)(W-W_0)$. Il placebo ha ingresso farmacologico nullo e condivide il deficit efficace $D_{sv}$, da distinguere dalle 500 kcal/giorno prescritte come obiettivo di counseling. $k_0=95$ kcal/(kg·giorno) è ancorato a Hall (2024), $C_{ref}=75{,}99$ nmol/L è derivato dalla PK a regime periodico e $EC_{50}=56{,}99$ nmol/L è la scelta M07, fissata. In Emax $n=1$. Il fit stima con vincoli $D_{sv}$, $P_{ref}$ e, in PD1, $\eta$. La partizione modificata viene studiata con una stima separata, a parità di criteri e parametri metabolici per ciascuna variante. [Modello](mathematical_model.md) · [Hall 2024, Methods e Tab. 1](https://doi.org/10.1002/oby.24027)

## Stima e scelta del modello

Le partenze nominali sono $D_{sv}=250$, $P_{ref}=800$ kcal/giorno e, per PD1, $\Delta k_{ref}=46$ kcal/(kg·giorno). Tre partenze aggiuntive sono generate con seed 26009 per ciascun fit. Tutte le 20 partenze convergono e ogni minimo è riprodotto. La tabella include le due valutazioni a parametri M07 fissi. La riga con partizione modificata applica gli stessi valori PD a un metabolismo alternativo, mentre la previsione storica M07 usa la partizione originale.

| Partizione e candidato | $D_{sv}$ (kcal/giorno) | $P_{ref}$ (kcal/giorno) | $\Delta k_{ref}$ (kcal/kg/giorno) | $n$ | RMSE STEP 1 (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Originale, M07 fisso | 500,00 | 800,00 | 46,00 | 1 | 0,792 |
| Originale, PD0/Emax scelto | 412,17 | 1600,00 | 0 | 1 | 0,356 |
| Originale, PD1/Emax | 416,78 | 1449,96 | 10,46 | 1 | 0,333 |
| Modificata, parametri M07 fissi | 500,00 | 800,00 | 46,00 | 1 | 0,616 |
| Modificata, PD0/Emax | 398,26 | 1600,00 | 0 | 1 | 0,564 |
| Modificata, PD1/Emax | 415,01 | 1094,08 | 35,09 | 1 | 0,339 |
| Modificata, PD1/Hill | 404,23 | 873,81 | 49,27 | 0,641 | 0,163 |

Nella partizione originale, PD1 migliora l’RMSE di 0,023 pp (6,4%) rispetto a PD0. La soglia fissata era 0,20 pp e 10%. Il fit selezionato PD0 migliora l’errore rispetto a M07 in semaglutide (0,921 → 0,488 pp) e placebo (0,638 → 0,121 pp), ma $P_{ref}$ raggiunge il limite superiore di progetto. La scelta è quindi un riferimento parsimonioso condizionato ai bound. Con partizione modificata PD1 passa i criteri e Hill è idoneo al fit, ma il miglioramento ulteriore di 0,176 pp resta sotto la soglia assoluta e $\eta$ raggiunge 0,95. La riduzione del guadagno stimata dipende dalla partizione, che rimane una sensibilità alternativa. Il fit e la diagnostica sono congelati nel commit `d771da3`, prima di eseguire la verifica M09. [Configurazione e tentativi](../results/metrics/calibration.json) · [Grafico di calibrazione](../results/figures/calibration.png) · [Parametri](../results/figures/parameter_comparison.png)

Nel candidato PD1/Emax originale i valori singolari nelle coordinate scalate sono circa 38,87, 11,06 e 3,02 (condizionamento 12,86). Il coseno tra le sensibilità di $P_{ref}$ e $\eta$ è 0,977. La diagnostica a cinque coordinate aggiungendo $n$ e $EC_{50}$ porta il condizionamento a circa 218 per la partizione originale e 275 per la modificata. Nella modificata, il coseno tra $P_{ref}$ e $EC_{50}$ è circa −0,993. Tenere $EC_{50}$ fisso limita la compensazione tra ampiezza e profilo di esposizione. Queste grandezze sono sensibilità locali, con scale dichiarate nel protocollo. I residui longitudinali e il bound attivo non sostengono intervalli di confidenza inferenziali basati sul Jacobiano.

## Verifica retrospettiva

La configurazione congelata è applicata con i basali di 107,2 kg per STEP 4 (FAS congiunto, Tab. 1) e 105,6 kg per l’Extension (ex semaglutide, Tab. 1). Nei due bracci STEP 4 si mantiene il deficit efficace stimato. Nell’Extension lo si azzera alla fine della fase iniziale. La prosecuzione e sospensione condividono tutti gli stati di fine run-in. Le metriche in pp usano le traiettorie osservate. I riferimenti clinici in kg derivano da stime *treatment policy* STEP 4 (Tab. 2) e dalla variazione appaiata ExAS dell’Extension (Tab. S1). [STEP 4](https://doi.org/10.1001/jama.2021.3224) · [Extension](https://doi.org/10.1111/dom.14725)

| Scenario | Δ kg M07 | Δ kg M09 PD0 | Δ kg PD1/Emax originale | Δ kg clinica | RMSE nativo M07 → M09 (pp) | RMSE dal cambio M07 → M09 (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| STEP 4, prosecuzione | −8,87 | −6,65 | −7,21 | −7,10 | 2,00 → 1,31 | 0,49 → 0,76 |
| STEP 4, sospensione | +4,21 | +6,69 | +6,36 | +6,10 | 2,59 → 2,56 | 0,68 → 1,54 |
| STEP 1 Extension | +17,15 | +16,74 | +16,99 | +12,00 | 4,68 → 4,73 | 4,08 → 3,74 |

In STEP 4 il peso predetto alla randomizzazione passa da 98,44 kg (M07) a 96,64 kg (M09), vicino ai 96,10 kg del FAS congiunto. L’errore sull’endpoint in kg si riduce in entrambi i bracci, mentre l’errore longitudinale del cambiamento dalla randomizzazione aumenta. Dopo la sospensione M09 prevede +6,92% del peso alla settimana 20 contro +6,9% stimati. Recupera il 63,3% della perdita simulata e raggiunge metà in circa 21,0 settimane. La curva osservata si avvicina a metà soltanto all’ultima visita e il superamento dipende dalla precisione grafica. Per l’Extension, M09 recupera il 97,2% della perdita simulata e raggiunge metà in 9,7 settimane, rispetto a circa il 68% e 25,5 settimane dalla curva di gruppo interpolata. Lo scarto finale resta +4,74 kg sulle differenze appaiate e +4,15 pp sulla traiettoria ancorata. Le metriche e i residui riportano MAE, bias, massimo errore, scostamenti all’endpoint e differenze da M07 su entrambe le scale. [Residui](../results/metrics/clinical_validation_residuals.csv) · [Metriche](../results/metrics/clinical_validation.json) · [Grafico di verifica](../results/figures/clinical_validation.png)

## Interpretazione e limiti

Con PD0 il washout rimuove progressivamente l’inibizione dell’apporto. Il feedback del peso già attivo alimenta la compensazione, anche con guadagno costante. Rimuovere istantaneamente il termine farmacodinamico accelererebbe il recupero nelle prime sette settimane di circa 1,05 kg in STEP 4 e 1,07 kg nell’Extension, a stato iniziale identico. L’effetto a fine fase sarebbe circa 0,06 e 0,05 kg. Nella configurazione PD1/Emax originale stimata, far risalire il guadagno rispetto a congelarlo al livello della sospensione aggiunge circa 0,37 kg in STEP 4 e 0,14 kg nell’Extension. Il confronto M07 dava 2,48 e 1,08 kg. L’importanza quantitativa attribuita al ripristino del guadagno è quindi sensibile alla parametrizzazione e non è identificata causalmente dai pesi medi.

Nell’Extension la previsione PD0 con il termine di stile di vita mantenuto scende da 16,74 a 13,22 kg recuperati. La fine del counseling è documentata, mentre la persistenza delle abitudini resta ignota. L’ipotesi di trasferire un deficit efficace comune da STEP 1 e azzerarlo a gradino contribuisce all’interpretazione dello scarto. Dopo la sospensione mancano serie concomitanti di apporto, spesa e composizione per separare sistema nervoso, adattamento metabolico e comportamento. STEP 4 è un confronto esterno primario senza rifit e con esiti già esaminati in M07. L’Extension condivide la coorte di origine con STEP 1. STEP 1 ha informato il modello fenomenologico di Hall e la PK tipica FDA. La procedura è una verifica retrospettiva di traiettorie medie, senza inferenza prospettica o individuale. [Limiti](limitations.md)

Per M10 restano i profili di likelihood con un modello d’errore motivato, la sensibilità ai limiti di $P_{ref}$ e al profilo dello stile di vita, la stabilità e robustezza durante e dopo il trattamento e la propagazione delle incertezze. Il benchmark M07 e la configurazione M09 restano punti di confronto.
