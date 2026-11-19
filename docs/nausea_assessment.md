# M08 · Tollerabilità gastrointestinale e identificabilità

## Evidenza disponibile

Wharton et al. analizzano a posteriori i trial STEP. La Fig. 2A–D aggrega i bracci 2,4 mg e placebo di STEP 1–3. STEP 2 arruola adulti con diabete tipo 2. STEP 3 include adulti senza diabete e un intervento comportamentale intensivo con dieta iniziale a basso contenuto calorico. La Fig. 2E–H presenta STEP 4 separatamente, con titolazione aperta e randomizzazione limitata a chi raggiunge e tollera 2,4 mg. Queste popolazioni e i loro trattamenti di supporto differiscono. L’analisi delle reazioni avverse include una finestra *on-treatment* di 49 giorni dall’ultima dose di prodotto sperimentale. [Wharton, §§2.1–2.2 e Fig. 2](https://doi.org/10.1111/dom.14551) · [STEP 2, Methods](https://doi.org/10.1016/S0140-6736(21)00213-0) · [STEP 3, Methods](https://doi.org/10.1001/jama.2021.1831) · [STEP 4, Methods](https://doi.org/10.1001/jama.2021.3224)

| Misura | Evidenza sulla nausea | Uso e limiti |
| --- | --- | --- |
| Incidenza cumulativa nel periodo | STEP 1, Tab. 3, almeno un episodio in 577/1306 (44,2%) con semaglutide e 114/655 (17,4%) con placebo. Wharton, Tab. S2, stime aggregate aggiustate 43,9% e 16,1%, rispettivamente. | Proporzione di persone con almeno un evento osservato. La stima aggregata non è il rapporto grezzo e introduce la popolazione con diabete. |
| Densità degli episodi | STEP 1, Tab. 3, 62,6 e 17,6 episodi per 100 anni-persona. Wharton, Tab. S2, 64,5 e 16,2 per il pooling. | Conta anche episodi ripetuti. Il denominatore è il tempo osservato, non il tempo individuale nello stato asintomatico. |
| Prevalenza temporale | STEP 1, Fig. S8A, prevalenza crescente fino alla titolazione e poi in calo. Wharton Fig. 2A mostra il corrispondente andamento aggregato. Fig. 2E mostra STEP 4, con calo durante il mantenimento e dopo il passaggio a placebo. | Fra persone osservabili, quota con sintomo nel tempo. Le classi di severità in Fig. S8 non sono misure di intensità individuale continue. I denominatori cambiano nel tempo. |
| Insorgenza | Wharton, Fig. 1A e Fig. S2A, tempo al primo evento **gastrointestinale**. Tab. S2, STEP 4, almeno un episodio di nausea nel run-in nel 46,8%, con esordio nel periodo randomizzato nel 14,0% dei continuatori e 4,9% dei passati a placebo. | Le curve di primo evento combinano disturbi diversi. Le percentuali per periodo non danno la probabilità condizionale di una transizione da asintomatico a sintomatico al tempo $t$. |
| Durata e risoluzione | STEP 1, Fig. S8A, mediana 8 giorni con semaglutide e 6 con placebo. Wharton, Fig. 2A, 8 e 7 giorni nel pooling. Fig. 2E, STEP 4, 15 giorni nel run-in e 8/5 giorni dopo randomizzazione. STEP 3, eFig. 8A e Results, 5 giorni in entrambi i bracci. | Durata per episodio, condizionata alla registrazione di un evento. La mediana non fornisce una distribuzione di risoluzione né una sua dipendenza da esposizione, titolazione o episodio. |

Nel supplemento di Wharton, la Tab. S1 descrive le popolazioni, le Tab. S2–S3 distinguono le frequenze dai tassi e la Fig. S2 separa i bracci di STEP 2. La Tab. S4 stratifica gli esiti ponderali per presenza di eventi. Il supplemento STEP 4 eTab. 8 conferma frequenze e tassi nel run-in. [Wharton, File S1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9293236.1/DOM-24-94-s001.docx) · [STEP 1, Tab. 3 e Appendix Fig. S8A](https://doi.org/10.1056/NEJMoa2032183) · [STEP 3, eFig. 8](https://doi.org/10.1001/jama.2021.1831) · [STEP 4, eTab. 8](https://doi.org/10.1001/jama.2021.3224)

## Equazione candidata e informazione mancante

Nell’ipotesi del progetto, $N$ è una frazione e $\lambda(C)$, $\mu$ sono tassi in giorno⁻¹. Il bilancio $\dot N=\lambda(C)(1-N)-\mu N$ osserva la differenza tra due flussi. Sul tratto $0<N<1$, per ogni $\mu$ compatibile con la positività si può scegliere

$$
\lambda_\mu(t)=\frac{\dot N(t)+\mu N(t)}{1-N(t)}
$$

e riprodurre la stessa prevalenza. In particolare, aggiungere $\delta>0$ al tasso di risoluzione e $\delta N(t)/(1-N(t))$ a quello di insorgenza lascia invariato $\dot N$. Questo dimostra la non unicità dei flussi a partire dalla sola prevalenza se il profilo di insorgenza è libero. Con $\lambda$ vincolato a una funzione univoca di $C$, la trasformazione è direttamente ammissibile se $C(t)$ è iniettiva sul tratto osservato. Misure esatte sincronizzate a livelli di $C$ ripetuti potrebbero imporre vincoli ulteriori. Questo argomento non dimostra la non identificabilità di ogni parametrizzazione restrittiva in un esperimento ideale.

Assumendo durata esponenziale omogenea e non censurata, la mediana $m$ darebbe $\mu=\ln(2)/m$. Con $m=8$ giorni si otterrebbero 0,087 giorno⁻¹. Si tratta di un valore illustrativo, derivato da un’ipotesi non verificabile con la mediana. Per le curve pubblicate mancano esposizione abbinata, tempi individuali a rischio, esordi, risoluzioni, recidive e censura necessari a verificare quella legge. La densità di episodi integrata su un periodo fornisce un vincolo aggregato, con denominatori e finestre variabili. Il calo della prevalenza durante dosi di mantenimento ripetute è compatibile con diversa tollerabilità nel tempo o selezione dei partecipanti. Per attribuirlo alla sola concentrazione servono osservazioni coerenti di esposizione e di storia degli eventi.

## Collegamento all’apporto e decisione

La mediazione post hoc di Wharton alla settimana 68 stima in STEP 1 −0,45 pp (IC 95% −0,73 a −0,18) mediati da eventi gastrointestinali e −0,69 pp (IC 95% −0,98 a −0,39) nel raggruppamento nausea, vomito o diarrea. I mediatori indicano presenza di eventi. L’esito è una variazione ponderale tra bracci e non misura l’apporto associato a un episodio, la persistenza del sintomo o un coefficiente in kcal/giorno. [Wharton, §3.5 e Fig. 4A–B](https://doi.org/10.1111/dom.14551)

**Decisione M08.** La valutazione metodologica è conclusa. I dati aggregati disponibili non sostengono una stima separata e verificabile dei due tassi nella popolazione obiettivo né un termine energetico specifico per la nausea. La calibrazione M09 usa il sistema PK/PD–Hall di M07 senza uno stato aggiuntivo. Servirebbero tempi individuali di esordio e risoluzione con rischi osservabili, esposizione e diari d’apporto sincronizzati, stratificati per popolazione e schema di trattamento.
