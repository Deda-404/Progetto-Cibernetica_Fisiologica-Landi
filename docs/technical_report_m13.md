# M13 · Persistenza farmacologica e recupero ponderale dopo semaglutide

## Sintesi scientifica

Quanto migliora la previsione del recupero precoce se l’effetto sull’apporto decade con l’esposizione residua? In STEP 4, dopo il passaggio a placebo, il modello A con washout ha ridotto l’RMSE di **1,177 punti percentuali** rispetto all’azzeramento immediato della farmacodinamica (B). Il vantaggio supera la soglia descrittiva di 0,50 pp fissata prima delle simulazioni e conserva il segno negli scenari esaminati. Entrambi anticipano il recupero. A settimana 28, A prevede +2,93% contro una lettura di +1,59%. A fine fase la differenza fra le previsioni si riduce a 0,06 kg. Il confronto retrospettivo sostiene l’utilità descrittiva del washout nella finestra iniziale. La sovrastima a un anno nell’Extension resta di 4,74 kg.

![Prime otto settimane](../results/m13/figures/02_finestra.png)

## Technical abstract

We compared two frozen hybrid models of weight regain after weekly semaglutide withdrawal. Both inherited the same pharmacokinetic and metabolic states. Model A retained concentration-dependent intake suppression, whereas counterfactual model B removed it at the first omitted dose. Both used the original STEP 1 calibration. The prespecified amended endpoint was the root mean square error of percentage weight change from randomization at weeks 24 and 28 in the STEP 4 placebo-switch arm. Digitized observed means yielded errors of 1.132 and 2.309 percentage points, respectively. The advantage of A persisted under shared reading perturbations, sampling-error scenarios and one-at-a-time parameter changes. Both models overpredicted early regain. Across seven visits the errors were 1.566 and 2.085 percentage points. In the STEP 1 extension, A predicted 16.74 kg regained versus 12.00 kg in 197 paired observations. These retrospective group-level comparisons support retaining residual drug action for short-term prediction. Aggregate, correlated outcomes and changes in behavioral support limit mechanistic attribution.

## Protocolli e comparabilità

Il commit [cddf986](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/commit/cddf986036ce81d80b8d6787934718a4340854a8) registra l’emendamento, i dati, la soglia, gli scenari e la regola di decisione. M07, M09 e Phase 0 avevano già esaminato diverse osservazioni STEP e previsioni controfattuali. La calibrazione originaria comprende 11 medie *on-treatment* per braccio di STEP 1. M13 usa il candidato congelato PD0/Emax con partizione originale. Il controllo dinamico di una valutazione dell’obiettivo ha rilevato solo il CSV STEP 1 e 22 residui. [STEP 1, Fig. 1B, p. 994, DOI 10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183) · [Registro del protocollo](research_log.md#emendamento-autorizzato-e-protocollo-congelato-prima-delle-simulazioni)

**STEP 4.** Su 902 adulti entrati nel run-in, 803 hanno raggiunto la randomizzazione dopo 20 settimane e la tolleranza della dose di mantenimento. I 535 continuatori e i 268 partecipanti passati a placebo mantengono il supporto sullo stile di vita. Il modello inizializza entrambi a 107,2 kg e arriva a 96,64 kg contro 96,1 kg complessivi e 95,4 kg nel braccio placebo. Lo stato interno viene trasferito integralmente. La stessa integrazione con trattamento attivo alimenta le due serie di controllo, coincidenti per costruzione. Calendario nominale con dosi a intervalli di sette giorni a partire dal giorno zero, ultima dose attiva a settimana 19 e prima omissione a 20. Lo schema individuale effettivo resta sconosciuto. [Rubino et al., Methods, Fig. 1, Tab. 1 ed eTab. 2 del Supplement 1 p. 10, DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)

**Osservazioni.** Per i partecipanti disponibili alla visita si considera la media delle variazioni individuali $100(W_i(t)-W_i(20))/W_i(20)$. Il protocollo specifica la formula per la visita finale e assegna come basale l’ultima misura idonea alla randomizzazione o precedente, con sostituzione tramite media complessiva in assenza di misure nel run-in. La figura FDA specifica il riferimento a 20 per tutta la curva osservata *in-trial*. Si applica lo stesso operatore al singolo profilo simulato di gruppo. La corrispondenza riguarda tempo, scala e denominatore. La distribuzione congiunta di pesi e variazioni individuali, l’aderenza e le variazioni dei partecipanti osservati restano ignote. [Protocollo NN9536-4376, pp. 48–49, §10.3.1](https://cdn.clinicaltrials.gov/large-docs/87/NCT03548987/Prot_000.pdf#page=51) · [FDA, NDA 215256, p. 135, fig. 40, CSR 14.2.8](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=145)

**Stime.** Il punto 68* è escluso dalle visite. Il *treatment policy estimand* considera interruzioni e trattamenti di salvataggio, con ANCOVA e imputazione multipla. Il *trial product estimand* ipotizza aderenza e assenza di salvataggio, con modello per misure ripetute. La simulazione segue il calendario prescritto. Il confronto a 68 misura anche la sensibilità alla scelta della stima clinica. I kg provengono dalle variazioni assolute tabulate. [Rubino et al., Tab. 2 p. 1420 ed eTab. 1 e 5, eFig. 2 e 4, DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)

**Extension.** L’ExAS ex semaglutide comprende 228 partecipanti selezionati da STEP 1. Il profilo parte da 105,6 kg e arriva a 88,39 kg a settimana 68, contro 87,5 kg osservati. Ultima dose nominale a 67, omissione e cessazione del counseling a 68. L’azzeramento del deficit efficace è un’ipotesi del progetto. Le quattro visite post-cambio a 75, 80, 104 e 120 settimane coinvolgono 209, 174, 171 e 197 persone. Il confronto longitudinale sottrae la lettura a 68 dalla curva percentuale riferita a settimana 0, con incertezza grafica fino a ±0,40 pp sulla differenza e con la stessa misura di riferimento a settimana 68. L’analisi esplorativa è priva di estimand dichiarato. A 120 settimane la Tab. S1 fornisce +12,0 kg con DS 8,4 su 197 differenze appaiate. L’intervallo di 52 settimane e l’unità coincidono con la simulazione. La selezione dei 197 limita la comparabilità. [Wilding et al., §§2.1–2.4, Tab. 1–2, Fig. 1A e Tab. S1, DOI 10.1111/dom.14725](https://doi.org/10.1111/dom.14725)

## Dinamica e origini del modello

![Schema](../results/m13/figures/10_architettura.png)

Lo stato ibrido comprende deposito e quantità centrale apparente in mg, grasso, variazione magra e glicogeno in kg, variazione del fluido extracellulare in L e termogenesi adattativa in kcal/giorno. Gli ingressi sono le dosi discrete e il deficit efficace associato allo stile di vita. L’uscita osservabile qui è il peso. Le altre uscite sono simulazioni. La descrizione metabolica e le conversioni sono documentate nelle [equazioni del progetto](mathematical_model.md) e nel [registro dei parametri](parameter_registry.md). [Hall et al., Webappendix, eq. 1–9, DOI 10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)

- **PK.** Solo il deposito aumenta di una dose all’iniezione. Tra eventi, $A_d'=-k_a A_d$ e $A_c'=k_a A_d-(CL_{app}/V_{app})A_c$, entrambi in mg/giorno. $C=10^6 A_c/(V_{app} M)$ in nmol/L. Con $k_a=0,7944$ giorno⁻¹, $CL_{app}=1,0968$ L/giorno, $V_{app}=10,6$ L e $M=4113,6$ g/mol, le costanti temporali sono 1,26 e 9,66 giorni. Emivita terminale 6,70 giorni. I valori derivano dal profilo tipico FDA e dalla conversione oraria ×24. [FDA, rif. 5098541, §4.1.1, Tab. 4.1.4 e Fig. 4.1.6](https://www.fda.gov/media/166020/download?attachment=)
- **PD.** Il progetto definisce $E(C)=C/(EC_{50}+C)$ e $P(C)=P_{ref}E(C)/E(C_{ref})$. La scala scelta è $EC_{50}=0,75 C_{ref}$ con $C_{ref}=75,99$ nmol/L derivato dall’esposizione media nominale. La stima su STEP 1 raggiunge il limite di 1600 kcal/giorno al riferimento. La saturazione produce persistenza senza aggiungere una costante temporale PD. A applica questa legge. B azzera la soppressione alla prima dose omessa mantenendo entrambi gli stati PK. B è un controfattuale di ablazione. [Stima M09](technical_report_m08_m09.md) · [Configurazioni esatte](../results/m13/metrics.json)
- **Feedback.** $EI=EI_0-D_{sv}-P-k_0(W-W_0)$, in kcal/giorno. Il guadagno fisso di 95 kcal/(kg·giorno) fa aumentare l’apporto quando il peso scende. Il deficit stimato è 412,17 kcal/giorno. I meccanismi di bilancio e composizione rispondono più lentamente della PK. La costante lenta locale dopo il washout in STEP 4 è circa 102 giorni nell’analisi M10. [Hall 2024, Methods, risposta dell’appetito e modello linearizzato, DOI 10.1002/oby.24027](https://doi.org/10.1002/oby.24027) · [Analisi sistemistica M10](technical_report_m10.md)

La concentrazione simulata in STEP 4 passa da 58,26 alla prima omissione a 0,37 nmol/L dopo sette settimane. La soppressione in A scende da 1415,38 a 17,94 kcal/giorno. In B vale zero dall’omissione. A sette settimane le previsioni di recupero sono +2,52 e +3,57 kg. In quel momento manca una visita sperimentale. Il tempo simulato per recuperare metà della perdita è 21,0 contro 17,2 settimane. [Concentrazione](../results/m13/figures/04_pk.png) · [Soppressione](../results/m13/figures/05_pd.png)

## Risultati e incertezza

I residui sono le previsioni meno le osservazioni. RMSE, MAE e bias usano le medie non ponderate, rispettivamente dei quadrati con radice finale, dei valori assoluti e dei residui con segno. Le visite di ancoraggio sono escluse. Ogni voce è in pp. L’ultima colonna si riferisce all’ultima visita della finestra.

| Scenario | Modello | Visite | RMSE | MAE | Bias | Errore finale |
|---|---|---:|---:|---:|---:|---:|
| STEP 4, placebo 24–28 | A | 2 | 1,132 | 1,108 | +1,108 | +1,342 |
| STEP 4, placebo 24–28 | B | 2 | 2,309 | 2,309 | +2,309 | +2,347 |
| STEP 4, placebo 24–68 | A | 7 | 1,566 | 1,454 | +1,454 | +0,430 |
| STEP 4, placebo 24–68 | B | 7 | 2,085 | 1,975 | +1,975 | +0,492 |
| STEP 4, prosecuzione 24–68 | A e B | 7 | 0,984 | 0,812 | +0,754 | +1,318 |
| Extension 75–120 | A | 4 | 3,741 | 3,705 | +3,705 | +4,149 |
| Extension 75–120 | B | 4 | 4,176 | 4,174 | +4,174 | +4,192 |

A 24 settimane la media digitalizzata è +0,58% (267 partecipanti), contro +1,45% in A e +2,85% in B. A 28 è +1,59% (265), contro +2,93% e +3,94%. Il residuo massimo di A è +2,05 pp alla settimana 44, quello di B è +2,57 pp a 36. L’RMSE nelle ultime tre visite scende a 1,46 e 1,58 pp. La differenza tra i modelli diminuisce col tempo. Le previsioni di A riproducono i recuperi di Phase 0 (+6,69 kg e +16,74 kg). Le lettere dei modelli sono invertite rispetto a Phase 0. Lo scarto storico di 1,54 pp di M09 usava la Fig. 2C riferita alla settimana 0 e sottraeva il residuo a 20. L’RMSE M13 su sette visite impiega direttamente il denominatore della randomizzazione. [Dati FDA](../data/processed/m13_step4_fda40.csv) · [Visite e residui](../results/m13/visits.csv) · [Finestre e pendenze](../results/m13/metrics.json)

| Contrasto in kg | Riferimento | A | B | Errore A | Errore B |
|---|---:|---:|---:|---:|---:|
| Placebo 20–68, treatment policy | +6,10 | +6,69 | +6,75 | +0,59 | +0,65 |
| Placebo 20–68, trial product | +5,60 | +6,69 | +6,75 | +1,09 | +1,15 |
| Prosecuzione 20–68, treatment policy | −7,10 | −6,65 | −6,65 | +0,45 | +0,45 |
| Prosecuzione 20–68, trial product | −8,00 | −6,65 | −6,65 | +1,35 | +1,35 |
| Extension 68–120, appaiato | +12,00 | +16,74 | +16,78 | +4,74 | +4,78 |

Le stime pubblicate sono arrotondate a un decimale. Il passaggio da un estimand all’altro sposta il riferimento placebo di 0,50 kg, più dei circa 0,06 kg che separano i modelli. I due recuperi a un anno nell’Extension differiscono di circa 0,05 kg prima degli arrotondamenti. La persistenza comportamentale dopo la fine del supporto, la composizione corporea e la selezione al follow-up possono incidere sullo scarto. [Rubino et al., Tab. 2 ed eTab. 5 p. 13, DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224) · [Wilding et al., Tab. S1, DOI 10.1111/dom.14725](https://doi.org/10.1111/dom.14725)

**Robustezza del vantaggio RMSE(B) − RMSE(A).** Con ±0,25 pp di incertezza grafica per punto l’inviluppo è 1,115–1,214 pp arrotondando verso l’esterno. Con le semilarghezze ampliate a 0,75 e 0,95 pp, derivate dalla lettura prudenziale delle barre di un errore standard, è 0,935–1,226 pp. Le due visite condividono i partecipanti e l’ancora. La covarianza è ignota. Il rettangolo esplora anche spostamenti concordi, senza attribuire probabilità. Il segno della differenza delle somme quadratiche è verificato ai vertici perché la differenza è affine nelle osservazioni condivise. La griglia sulla differenza di RMSE aggiunge un margine pari a due volte il massimo scarto quadratico medio dal nodo più vicino. La soglia di 0,50 pp riguarda la risoluzione della lettura. L’inferenza clinica richiederebbe dati ulteriori.

| Cambiamento illustrativo | Vantaggio A con riduzione (pp) | Con aumento (pp) |
|---|---:|---:|
| Assorbimento ±10% | 1,191 | 1,166 |
| Clearance apparente ±10% | 1,432 | 0,978 |
| Volume apparente ±10% | 1,037 | 1,313 |
| EC50 ±10% | 1,215 | 1,145 |
| Soppressione al riferimento −10% | 1,059 | Al limite superiore |
| Peso iniziale ±5% | 1,239 | 1,121 |

Ogni scenario ripete il run-in. Il massimo scarto tra vantaggio nominale e prove sulle tolleranze è circa 2 × 10⁻⁹ pp, entro 0,001 pp. Gli scenari sono univariati. Due valori di peso forniscono al massimo due direzioni indipendenti di sensibilità locale. Non consentono di stimare separatamente tutti i fattori PK, PD e comportamentali. Anche il limite lineare lega deficit e soppressione tramite la loro somma, e guadagno e pendenza del dispendio tramite un’altra somma. La verifica dà supporto comparativo ad A, con incertezza strutturale residua. [Sensibilità](../results/m13/figures/08_sensibilita.png) · [Analisi M10](technical_report_m10.md)

## Contributo e lavoro successivo

Hall usa una rampa durante l’escalation e una successiva saturazione temporale. Bosch et al., *Quantification of the effect of GLP-1R agonists on body weight using in vitro efficacy information: An extension of the Hall body composition model*, incorporano intervento comportamentale, attività, esposizione libera normalizzata per potenza in vitro e tolleranza con EC50 variabile. Il codice mrgSolve del supplemento S10 esplicita GLP50 e GLPeff. M13 usa concentrazione totale e scala fissa. La specificità del progetto è il confronto appaiato con ablazione a parità di stato e di calibrazione. Questi precedenti limitano qualsiasi rivendicazione di priorità sull’accoppiamento Hall–GLP-1. [Hall, Methods e Fig. 1G–H, DOI 10.1002/oby.24027](https://doi.org/10.1002/oby.24027) · [Bosch et al., Fig. 1, eq. 5–7b e Data S1 §S10, DOI 10.1002/psp4.13183](https://doi.org/10.1002/psp4.13183)

Strathe et al. hanno già studiato componenti rapide e ritardate dell’effetto sul peso e valutato la previsione in STEP 4. Friedrichsen et al. misurano l’apporto durante il trattamento. La PK di popolazione di Overgaard et al. include anche distribuzione periferica. Questi lavori motivano la distinzione tra esposizione, risposta d’appetito e adattamento metabolico. La curva di soppressione dopo l’ultima dose resta simulata. [Strathe et al., §§2.2–2.3 e 3.2–3.3, DOI 10.1111/dom.15211](https://doi.org/10.1111/dom.15211) · [Friedrichsen et al., Fig. 2A, DOI 10.1111/dom.14280](https://doi.org/10.1111/dom.14280) · [Overgaard et al., modello strutturale e Tab. 1, DOI 10.1007/s13300-019-0581-y](https://pmc.ncbi.nlm.nih.gov/articles/PMC6437231/)

**Proposta M14.** Confrontare in simulazione strategie di sospensione a orizzonte comune, con una data limite per l’ultimo ingresso, bilancio di dose ed esposizione residua espliciti. Valutare se l’ordinamento delle strategie resiste a ipotesi differenti sul supporto comportamentale. L’errore persistente nell’Extension rende fragile un confronto basato sul solo peso finale. Prima di attribuire le differenze al farmaco servirebbero misure longitudinali di esposizione, apporto, attività e composizione. Gli eventi avversi durante il trattamento e dopo il passaggio a placebo restano oggetto dell’[analisi osservazionale M12](m12_evidence.md). La validazione della loro dinamica resta aperta.

## Riproduzione e materiali

Dalla radice del repository, nell’ambiente Python del progetto con le dipendenze di `requirements-app.txt`, eseguire `python -m validation.m13 --output build/m13-replay` e `python -m pytest -q`. Il primo comando scrive due CSV, un JSON con configurazioni, hash e versioni e dieci grafici sia PNG sia SVG. Il file delle traiettorie conserva entrambi i lati del cambio di fase per mostrare il salto del solo ingresso PD in B. I PDF delle fonti rimangono locali.

[Traiettorie giornaliere](../results/m13/trajectories.csv) · [STEP 4 completo](../results/m13/figures/01_step4.png) · [Confronto A/B](../results/m13/figures/03_confronto.png) · [Residui](../results/m13/figures/06_residui.png) · [Metriche](../results/m13/figures/07_metriche.png) · [Extension](../results/m13/figures/09_extension.png) · [Tutti i grafici](../results/m13/figures)
