# Dati derivati

## STEP 4, osservazioni M13

[`m13_step4_fda40.csv`](m13_step4_fda40.csv) conserva coordinate, numerosità e variazioni percentuali osservate *in-trial* rispetto alla settimana 20. Fonte [FDA, NDA 215256, Fig. 40, p. 135](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=145). Sono esclusi il punto stimato 68* e la scala destra in kg. La lettura dell’asse sinistro ha incertezza di circa ±0,25 punti percentuali. [Procedura e hash](../../docs/research_log.md#emendamento-autorizzato-e-protocollo-congelato-prima-delle-simulazioni)

Rettifica bibliografica relativa a `step_4.csv`. Il peso medio complessivo alla randomizzazione di 96,1 kg (DS 22,6) è in [Rubino et al., Supplement 1, eTable 2, p. 10, DOI 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224). Il rinvio storico a eTable 3 è errato. Il file storico resta invariato per riprodurre la baseline.

## Hall 2024, Figura 1G

`hall_2024_figure_1g.csv` contiene dieci letture della curva continua di **peso simulato** da Hall (2024), Fig. 1G, DOI [10.1002/oby.24027](https://doi.org/10.1002/oby.24027). I quadrati clinici sono stati esclusi. I valori servono al confronto di riproducibilità del modello.

La pagina 3 del PDF fornito è stata rasterizzata a 320 dpi con Poppler, ritagliando il pannello con `-x 555 -y 1920 -W 725 -H 420`. Nel ritaglio, gli estremi dell’asse orizzontale sono ai pixel 24 e 695 (0 e 24 mesi) e quelli verticali ai pixel 34 e 382 (0 e −40%). Alle ascisse selezionate si è letto il centro del tratto nero, verificando visivamente che appartenesse alla curva continua e fosse separato dai quadrati. I valori sono arrotondati a 0,1 punti percentuali. Lo spessore del tratto implica un’incertezza di lettura dell’ordine di ±0,3 punti percentuali. La conversione impiegata dal benchmark è 365/12 giorni per mese.

## Hall 2024, Figura 1G–H

- `hall_2024_figure_1gh_simulated.csv` aggiunge 15 letture della curva tratteggiata di massa grassa in 1G, 16 letture della curva tratto-punto di apporto e 15 letture della curva puntinata di dispendio in 1H. La colonna `change` esprime la variazione dal basale in percentuale per la massa grassa e in kcal/giorno per i flussi energetici. Per 1G si usano gli stessi assi del peso. Il ritaglio di 1H è `-x 1480 -y 1920 -W 750 -H 420` a 320 dpi. Gli assi di 1H sono x=39–710 px per 0–24 mesi e y=34,5–382,5 px per 0…−1200 kcal/giorno. Si sono scelti tratti distinguibili dalla legenda e dalle altre curve, escludendo la sovrapposizione finale. Lo spessore dei tratti e la scelta del centro implicano incertezza visiva dell’ordine di ±0,4 punti percentuali per la massa grassa e ±10 kcal/giorno per i flussi. Sono stime di lettura grafica.
- `hall_2024_figure_1g_observed.csv` contiene i centri dei quadrati del peso e il triangolo della massa grassa alla settimana 68. Le settimane sono quelle di STEP 1 compatibili con le ascisse dei marcatori. Le ordinate sono riferite alla variazione percentuale dal basale, con incertezza di lettura di circa ±0,4 punti percentuali. I marcatori sono osservazioni riportate da Hall. Per l’estimand e il campione esatto del marcatore DXA fa fede il dato primario disponibile, che può usare una definizione analitica diversa. Questi valori sono sovrapposti a fini descrittivi e non entrano nei residui contro le curve simulate né in un fit.

Ogni lettura conserva le coordinate del ritaglio, con origine in alto a sinistra. Per le nuove curve, mese = 24 × (x − x₀)/(x₂₄ − x₀). Il valore è il fondo scala (−40% o −1200 kcal/giorno) moltiplicato per (y − y₀)/(y_min − y₀). Le misure in percentuale sono arrotondate a un decimale e quelle di energia all’unità. [Hall 2024, Fig. 1G–H e relativa legenda](https://doi.org/10.1002/oby.24027).

## Riferimento osservazionale PK

`semaglutide_pk_observed_summary.csv` trascrive la monografia canadese di Wegovy, §10.3, Tab. 7, studio di farmacologia clinica a 2,4 mg sottocute con BMI 27,0–34,9 kg/m². I valori sono medie geometriche, tranne il tempo al picco che è una mediana. La tabella riguarda un’altra coorte e i valori sono riportati per confronto descrittivo. I parametri del modello provengono dalla revisione FDA STEP 1/STEP TEENS. [Monografia canadese, p. 21](https://pdf.hres.ca/dpd_pm/00075043.PDF).

## Traiettorie cliniche STEP

I CSV riportano dati aggregati di adulti con obesità o con sovrappeso e almeno una comorbidità correlata, senza diabete all’arruolamento. `week` è la settimana riportata dall’articolo. `reference_week` identifica il denominatore per percentuali e punti percentuali, o la settimana di riferimento per variazioni in kg. Una cella vuota indica un campo non applicabile o non acquisito. Nelle figure `n` è il numero che contribuisce alla media a quella visita. Nelle righe di estimand è la numerosità del braccio del full analysis set (FAS). Le colonne `sd` e `ci95_*` riportano la dispersione pubblicata quando trascritta.

| File | Popolazione, tempo e uso |
| --- | --- |
| [`step_1.csv`](step_1.csv) | FAS randomizzato allo screening completato, 1306 semaglutide e 655 placebo. Settimana 0 alla randomizzazione, 68 settimane di intervento. Fig. 1A e 1B p. 994, medie osservate rispettivamente *in-trial* e *on-treatment*. Tab. 1 p. 992 per il peso basale, Tab. 2 p. 996 per la stima *treatment policy* ed Appendix Tab. S2 p. 19 per *trial product*. La Fig. S4 offre anche la curva in kg *in-trial*. La scelta tra queste definizioni per la calibrazione compete a M09. [Articolo](https://doi.org/10.1056/NEJMoa2032183) · [Appendix](https://www.nejm.org/doi/suppl/10.1056/NEJMoa2032183/suppl_file/nejmoa2032183_appendix.pdf) |
| [`step_4.csv`](step_4.csv) | Dei 902 partecipanti al run-in, 803 raggiungono la randomizzazione a settimana 20 dopo aver raggiunto e tollerato 2,4 mg. FAS, 535 proseguono e 268 passano a placebo. Fig. 2C p. 1421, medie osservate *in-trial* da settimana 0 del run-in. Numerosità per visita dal pannello C. Pesi medi assoluti a settimana 0 o 20 da Tab. 1 p. 1418 ed eTab. 3. Tab. 2 p. 1420 ed eTab. 5 riportano le stime a settimana 68 riferite a settimana 20, in percentuale e kg. eFig. 2A ed eFig. 4 riportano il confronto finale. Le stime a settimana 68 riferite a settimana 0 sono in Results p. 1420. [Articolo e supplemento](https://doi.org/10.1001/jama.2021.3224) |
| [`step_1_extension.csv`](step_1_extension.csv) | ExAS esplorativo, 228 ex semaglutide e 99 ex placebo da un sottoinsieme di siti e di partecipanti che hanno completato 68 settimane di trattamento e hanno almeno una visita di estensione. Settimana 0 alla randomizzazione STEP 1, 68 al termine di farmaco/placebo e supporto strutturato, 120 alla fine. Fig. 1A p. 1557 osservata *in-trial*, Tab. 2 p. 1558 per le medie in kg a 0, 68, 120, §3.3 per la variazione finale dal basale. Tab. S1 per le variazioni appaiate: kg, percentuale sul peso a 68 o punti percentuali rispetto al peso a 0. A settimana 120 contribuiscono 197 e 93 persone. [Articolo](https://doi.org/10.1111/dom.14725) · [Appendix S1, PMC](https://pmc-oa-opendata.s3.amazonaws.com/PMC9542252.1/DOM-24-1553-s002.docx) |

Nei trial randomizzati *treatment policy* include gli eventi di interruzione e le terapie di salvataggio, con ANCOVA e imputazione multipla per l’endpoint di peso. *Trial product* riguarda il caso ipotetico di assunzione come previsto, in assenza di salvataggio, con modello a misure ripetute. Le medie digitalizzate derivano dai dati osservati disponibili alle singole visite. Per l’Extension, §2.4 specifica che le analisi descrittive dell’ExAS sono esplorative e prive di estimand dichiarato. In caso di visite telefoniche, i pesi autoriferiti erano esclusi dalla Fig. 1A. La coorte ExAS comprende partecipanti che hanno usato altre terapie per l’obesità durante il follow-up. [STEP 1, Statistical Analysis](https://doi.org/10.1056/NEJMoa2032183) · [STEP 4, Statistical Analysis](https://doi.org/10.1001/jama.2021.3224) · [Extension, §§2.3–2.4, 3.1](https://doi.org/10.1111/dom.14725)

### Digitalizzazione riproducibile

Pagine complete rasterizzate con `pdftoppm -r 195 -png` e coordinate in pixel riferite all’angolo superiore sinistro. Si legge il centro del marcatore sulla polilinea. Le settimane sono trascritte dalle ascisse etichettate. L’ordinata percentuale è `u_min * (y_px - y_zero) / (y_min - y_zero)`, arrotondata a un decimale.

| Pannello | Raster (px) | Ascisse, settimana iniziale → finale (px) | Ordinate, zero → fondo scala (px) | Incertezza grafica |
| --- | ---: | --- | --- | ---: |
| STEP 1 Fig. 1A | 1536 × 2048 | 0 → 68 (434 → 1222) | 0 → −18% (212 → 519) | ±0,20 pp |
| STEP 1 Fig. 1B | 1536 × 2048 | 0 → 68 (434 → 1222) | 0 → −18% (743 → 1050) | ±0,20 pp |
| STEP 4 Fig. 2C, area osservata | 1658 × 2145 | 0 → 68 (275 → 786) | 0 → −20% (941 → 1272,5) | ±0,25 pp |
| Extension Fig. 1A, asse di sinistra | 1613 × 2119 | 0 → 120 (248 → 734) | 0 → −18% (223,5 → 573) | ±0,20 pp |

L’incertezza indicativa ammette 3–4 pixel nella lettura del centro, inclusi spessore del marker e separazione dei bracci. Le barre pubblicate sono errori standard per STEP 1 e per l’Extension, e IC 95% per STEP 4. Le barre grafiche e le stime tratteggiate o separate dalle curve non fanno parte delle letture. Le stime e le dispersioni trascritte dalle tabelle restano in righe distinte. Nel benchmark, il confronto delle curve usa le sole differenze osservate in punti percentuali da settimana 0. I valori mancanti restano tali e le medie percentuali non vengono convertite in medie assolute in kg. I raster e i PDF sorgente restano locali.
