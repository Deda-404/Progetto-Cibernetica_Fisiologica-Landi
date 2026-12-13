# M14 · Perché il modello sovrastima il recupero?

**Decisione proposta al checkpoint del 7 dicembre 2026.** Conservare H0 e misurare meglio gli ingressi. Il washout migliora la dinamica iniziale nei casi esaminati. La previsione a un anno rimane troppo alta. Dai soli pesi non si può assegnare la discrepanza a una singola causa. Una simmetria esatta della legge PK/PD e la quasi sovrapposizione delle sensibilità di attività e appetito spiegano parte del problema. Rimandare le strategie di controllo e qualsiasi nuova stima.

## A · Audit e residui

Base `d6ba8c26788102e4cb59c9defe96a2eedcd97b11`, merge della [PR 11](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/pull/11). Albero identico a `fe1fa20`. La [CI della base](https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi/actions/runs/47669972749) è passata. [M09](technical_report_m08_m09.md) aveva usato STEP 1, seed 26009, PD0/Emax e partizione originale. Verificati SHA-256 normalizzati LF di M07, calibrazione M09, quattro CSV M13 e [archivio M10](../results/metrics/system_analysis.json) già verificato nell’[audit M11](audit_m11.md). I 22 residui STEP 1 ricalcolati senza ottimizzazione coincidono entro 10⁻⁷ pp, RMSE 0,355858 pp. Questo controlla la soluzione archiviata, senza ripetere la ricerca del minimo. Le due configurazioni nominali e tutti i 23 file del replay [M13](technical_report_m13.md) coincidono byte per byte.

| Dati di gruppo | A, washout | B, ablazione PD | Interpretazione |
|---|---:|---:|---|
| STEP 4, RMSE 24 e 28 | 1,132 pp | 2,309 pp | Vantaggio 1,177 pp. Denominatore individuale alla randomizzazione, approssimato con il profilo di gruppo |
| STEP 4, RMSE su 7 visite | 1,566 pp | 2,085 pp | Residuo A da +0,873 a 24 fino a +2,050 a 44 e +0,430 a 68 |
| Prosecuzione, RMSE su 7 visite | 0,984 pp | 0,984 pp | Controllo condiviso per costruzione |
| Extension, RMSE su 4 visite | 3,741 pp | 4,176 pp | A già a +3,037 pp alla prima visita dopo lo stop e +4,149 alla fine |
| Extension, recupero 68–120 | 16,736 kg | 16,782 kg | +12,0 kg osservati, DS 8,4 kg su 197 differenze appaiate |

![Scarti delle previsioni e perturbazioni congiunte](../results/m14/01_residuals.png)

[Residui per visita](../results/m13/visits.csv) e [metriche complete](../results/m13/metrics.json). In STEP 4 il riferimento è la curva osservata in-trial, escluso 68*. Il recupero A a 68 è 6,69 kg contro 6,1 kg treatment policy e 5,6 kg trial product. Il primo include gli eventi intercorrenti, il secondo ipotizza continuità di trattamento senza salvataggio. Nell’Extension si sottraggono le ordinate della Fig. 1A a 68 dalle successive, sempre in percentuale del peso a settimana 0. Cambiano i presenti. Il confronto in kg usa esclusivamente la Tab. S1. Il modello parte dai 228 ex semaglutide dell’ExAS e non ricostruisce i 197 appaiati. Il cambio del supporto, la composizione iniziale e la selezione restano confusi. Nessuna conversione da percentuali aggregate in kg.

## B · Ricerca e trasferibilità delle fonti

Ricerca mirata del 6–7 dicembre su PubMed, PMC, siti degli editori, registro UE, FDA e supplementi disponibili. Combinazioni di *semaglutide*, *withdrawal*, *discontinuation*, *weight regain*, *energy intake*, *metabolic adaptation*, *PK/PD identifiability*, numeri STEP e nomi degli autori. Dalle revisioni si è risaliti ai trial. Priorità a dati longitudinali dopo sospensione, distinguendo formulazioni orali e altri agonisti dalla semaglutide sottocutanea. Ricognizione documentata, senza pretesa di esaustività PRISMA. Sono disponibili aggregati pubblici. Non sono stati ottenuti microdati. Le formule sotto sono quelle effettivamente usate o considerate trasferibili.

| Fonte primaria e posizione | Disegno, materiale e decisione di trasferimento |
|---|---|
| [Hall et al., 2011, Quantification of the effect of energy imbalance on bodyweight, 10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X), webappendix pp. 2–4, eq. 1–15 | Bilancio meccanicistico, equazioni e coefficienti riproducibili. Include già AT e partizione di Forbes. Esperimenti di bilancio, senza osservazione diretta del washout STEP. |
| [Hall, 2024, Physiology of the weight-loss plateau…, 10.1002/oby.24027](https://doi.org/10.1002/oby.24027), Methods, Fig. 1G–H | Modello con ΔEI = −P(t) − kΔW. Feedback trasferito, rampa sostituita dalla PK/PD del progetto. Usa STEP 1, quindi confronto dipendente e in trattamento. |
| [Bosch et al., 2024, Quantification of the effect of GLP-1R agonists…, 10.1002/psp4.13183](https://doi.org/10.1002/psp4.13183), Fig. 1, eq. 5–7b, Data S1 §S10 | Modello pubblicato con codice mrgSolve. GLP50 varia come base + SSEC50·t/(T50+t). Effetto moltiplicativo su nutrienti, esposizione libera normalizzata per potenza. Riproducibile in quella parametrizzazione. Nessuna equivalenza diretta con il nostro EC50 totale. Possibile riuso di studi di sviluppo GLP-1. |
| [Strathe et al., A model-based approach to predict individual weight loss…, 10.1111/dom.15211](https://doi.org/10.1111/dom.15211), §§2.2–2.3, 3.2–3.3, Fig. 3 | Relazione esposizione–risposta con dinamiche rapide e ritardate. Previsioni individuali valutate anche su STEP 3/4/5, con misure in trattamento. Sovrapposizione STEP e assenza dei dati individuali impediscono una replica indipendente. Nessuna costante post-stop importata. |
| [Overgaard et al., Population Pharmacokinetics of Semaglutide…, 10.1007/s13300-019-0581-y](https://doi.org/10.1007/s13300-019-0581-y), Methods e Tab. 1 | Nove studi di farmacologia clinica, sani e diabete tipo 2. PK a due compartimenti, assorbimento ed eliminazione di primo ordine. Trasferibile la struttura come alternativa, non i parametri tal quali nel monocompartimentale. |
| [FDA, rif. 5098541, §4.1.1 Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=) | Stime regolatorie e intervalli marginali della PK apparente utilizzati in M04/M10. Covarianza non ricavata dagli estremi. Nessuna coorte aggiuntiva di recupero. |
| [Friedrichsen et al., The effect of semaglutide 2.4 mg once weekly…, 10.1111/dom.14280](https://doi.org/10.1111/dom.14280), Methods e Fig. 2A | RCT in adulti con obesità. Pasto ad libitum a 20 settimane, appetito e svuotamento gastrico. Misura in laboratorio utile per progettare campionamenti. Nessuna estrapolazione a kcal/giorno dopo sospensione. |
| [Wilding et al., Once-Weekly Semaglutide…, 10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183), Fig. 1B p. 994 | STEP 1, RCT senza diabete, 1961 randomizzati. Undici medie on-treatment per braccio usate per la stima. L’Extension proviene dalla stessa popolazione. |
| [Rubino et al., STEP 4, 10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224), Fig. 1, Tab. 2, eTab. 2 e 5, [FDA Fig. 40 p. 135](https://www.accessdata.fda.gov/drugsatfda_docs/nda/2021/215256Orig1s000MedR.pdf#page=145) | RCT di sospensione, 803 randomizzati dopo run-in, 268 a placebo. Supporto mantenuto. Medie digitalizzate ±0,25 pp, selezione per tolleranza. [Protocollo §10.3.1](https://cdn.clinicaltrials.gov/large-docs/87/NCT03548987/Prot_000.pdf#page=51). |
| [Wilding et al., STEP 1 Extension, 10.1111/dom.14725](https://doi.org/10.1111/dom.14725), §§2.1–2.4, Fig. 1A, Tab. 2 e S1 | Estensione osservazionale selezionata, stop congiunto di farmaco e supporto strutturato. L’errore ha motivato H1–H5. Incertezza grafica della differenza fino a ±0,40 pp, riferimento condiviso. |
| [Garvey et al., STEP 5, 10.1038/s41591-022-02026-4](https://doi.org/10.1038/s41591-022-02026-4), Methods e Fig. 2 | RCT, 304 adulti, 104 settimane di trattamento. Verifica possibile del plateau. Il breve follow-up di sicurezza non offre un anno di recupero. Trial distinto già esaminato in M12 e usato da Strathe. |
| [McGowan et al., STEP 10, 10.1016/S2213-8587(24)00182-7](https://doi.org/10.1016/S2213-8587(24)00182-7), [testo](https://helda.helsinki.fi/server/api/core/bitstreams/e1eb8258-ae98-4191-8ce4-28c811c34abf/content), Procedures, Fig. 2A, Tab. 2, [registro UE](https://www.clinicaltrialsregister.eu/ctr-search/trial/2020-002939-29/results) | RCT distinto, 207 adulti con prediabete. Dopo 52 settimane, sostegno secondo prassi locale. Medie osservate dalla settimana 0 a 52/66/80, n = 129/127/125 nel gruppo attivo, 66/63/62 nel controllo. A 80, −7,9% e −1,3%. Utile per trasporto esplorativo, senza differenze individuali appaiate dal cambio. |
| [Jensen et al., S-LiTE, 10.1016/j.eclinm.2024.102475](https://doi.org/10.1016/j.eclinm.2024.102475), Methods e Findings | Follow-up di RCT, 109 presenti dopo un anno. Esercizio e liraglutide dopo dieta iniziale. Contrasto comportamentale informativo, selezione al follow-up e molecola diversa. Nessun trasferimento PK. |
| [Jensterle et al., 10.3389/fendo.2024.1366940](https://doi.org/10.3389/fendo.2024.1366940), Methods e Results | Studio osservazionale distinto, 25 donne con PCOS, 1 mg per 16 settimane, metformina mantenuta, controllo a due anni. Nessun controllo randomizzato o equivalente del regime STEP. |
| [Polidori et al., 10.1002/oby.21653](https://doi.org/10.1002/oby.21653), Methods e Results · [Sumithran et al., 10.1056/NEJMoa1105816](https://doi.org/10.1056/NEJMoa1105816), Methods e Fig. 1 | Compenso inferito da perdita energetica con canagliflozin e persistenza di adattamenti ormonali dopo dieta. Popolazioni distinte, utili a motivare H2. Nessuna stima trasferibile del ritardo dopo semaglutide. |
| [Martins et al., 10.1093/ajcn/nqaa086](https://doi.org/10.1093/ajcn/nqaa086), Methods e Results | Coorte di 171 donne dopo dieta, dispendio a riposo a peso stabilizzato. Impone di controllare lo stato energetico prima di attribuire lo scarto ad AT. Nessun parametro post-GLP-1. |
| [West et al., BMJ, 10.1136/bmj-2025-085304](https://doi.org/10.1136/bmj-2025-085304), Tab. 1 · [Kow et al., 10.1002/edm2.70325](https://doi.org/10.1002/edm2.70325), Methods e Fig. 1 | Sintesi di studi già pubblicati e ricostruzione longitudinale da aggregati. Utili per rintracciare coorti, rischio di doppio conteggio. La proiezione oltre il follow-up resta modellistica. |

## C · Ipotesi e rischio di sovradattamento

| Ipotesi | Meccanismo e vincoli | Distinguibilità, rischio e decisione |
|---|---|---|
| H0 | Sette stati, PD0, due coefficienti stimati storicamente, zero liberi qui. D costante in STEP 4, rimosso nell’Extension | Riferimento riproducibile. Errore precoce e tardivo sistematico. Mantenere. |
| H1 | Dopo lo stop, D(t) = D₀ u(t), 0 ≤ u ≤ 1. Ingresso esterno prescritto oppure misurato. Eventuale u = r exp(−t/τ), due incognite con r fra 0 e 1 e τ positivo | Supporto e adesione sono distinti. D si somma alla soppressione e alla compensazione. Alto rischio se ricostruito dai pesi. Verificare prima un profilo esterno con misure di dieta e attività. |
| H2 | Polidori, Sumithran e Hall motivano il feedback. Possibile τₐ da/dt = −kΔW − a, a al posto di −kΔW. Un nuovo stato, un tempo positivo | Un secondo feedback sommato conterebbe due volte la compensazione. Servono fame e apporto seriali, anche prima dello stop per inizializzare a. Alto rischio di confondere H1 e H5. Rinviare. |
| H3 | Hall include già dAT/dt = (0,14 ΔEI − AT)/14 in giorni. Un’eventuale diversa costante positiva sostituirebbe quella esistente, un parametro | Con attività e apporto ignoti il peso non isola AT. Una risposta più negativa riduce il dispendio e può aggravare la sovrastima. Richiedere calorimetria a peso stabilizzato e composizione. Evitare un secondo stato AT. |
| H4 | Condizionare x₀ su massa grassa e peso misurati, mediare le uscite individuali con pesi campionari definiti a priori. Zero parametri dinamici nuovi | Plausibile selezione nell’ExAS. Servono DXA, dati appaiati e motivi di perdita al follow-up. Priorità di audit. Pesi adattati agli esiti introdurrebbero bias. |
| H5 | Alternativa esplorativa τₑ dz/dt = P(C) − z, P* = (1−f)P + fz. Un nuovo stato, due parametri, τₑ positivo e 0 ≤ f ≤ 1 | Ispirata a dinamiche di esposizione–risposta, formulazione del progetto. Ridondanza con washout e H2. Senza PK e pasti ravvicinati durante salita e discesa il rischio è elevato. Rinviare. |

I precedenti [scenari M10 §11](technical_report_m10.md) delimitano la plausibilità di H1 e H4. Nell’Extension la cessazione immediata dà 16,736 kg, una rampa di 4 o 12 settimane dà 16,723 o 16,687 kg, metà deficit costante 14,979 kg e mantenimento completo 13,223 kg. Anche l’ultimo scenario supera la media appaiata di 1,223 kg. Questo confronto non stima l’adesione. I quattro assetti BMI/composizione di M10 danno 16,63–16,76 kg, senza riprodurre la selezione clinica. Si tratta di scenari preesistenti, senza ricerca del profilo che annulli il residuo.

## D · Struttura ibrida e identificabilità

Le [equazioni complete](mathematical_model.md) e il [registro](parameter_registry.md) fissano origine, dimensioni e conversioni. Lo stato x = (Aᵈ, Aᶜ, F, ΔL, G, ΔECF, AT) parte da (0, 0, F₀, 0, G₀, 0, 0). Deposito e quantità centrale apparente in mg, tessuti e glicogeno in kg, fluido in L, AT in kcal/giorno. Peso iniziale 107,2 o 105,6 kg, G₀ = 0,5 kg. Gli altri valori iniziali sono nelle [configurazioni nominali M13](../results/m13/metrics.json). Il peso restituito da Hall include tessuti, fluido e acqua legata al glicogeno.

A ogni iniezione x⁺ = x⁻ + dose·e₁ e il Jacobiano del salto rispetto allo stato è I. Alla prima omissione, settimane 20 o 68, lo stato è continuo. Fra eventi, in giorni,

- dAᵈ/dt = −ka Aᵈ, dAᶜ/dt = ka Aᵈ − (CL/V)Aᶜ, C = 10⁶ Aᶜ/(4113,6 V) nmol/L. Le costanti 1/ka e V/CL valgono 1,26 e 9,66 giorni. [FDA, §4.1.1, Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=) e [conversione M04](mathematical_model.md#farmacocinetica-sottocutanea).
- h(C,K) = C/(C+K), K = EC50. P = Pᵣ h(C,K)/h(Cᵣ,K), Cᵣ fisso. EI = EI₀ − D(t) − P − k(W−W₀) in kcal/giorno. K = 0,75 Cᵣ è una scelta M07. D₀ = 412,166 e Pᵣ = 1600 kcal/giorno sono stime M09, la seconda al tetto. k = 95 kcal/(kg·giorno). La legge PD è del progetto.
- Il vettore metabolico segue Hall 2011 eq. 1–9 con carboidrati proporzionali all’apporto e variazione sodica nulla. La riduzione usa ΔL = 10,4 log(F/F₀) in kg sulla foglia iniziale. Il Jacobiano continuo ridotto 6×6 è triangolare a blocchi, con PK autonoma e accoppiamento verso il metabolismo. [M10 §§2–5](technical_report_m10.md).

Jacobiani post-evento a 0, 56 e 336 o 364 giorni calcolati con differenze centrate, unilaterali al bordo PK. Dimezzando il passo scalato da 10⁻⁴ a 5·10⁻⁵, la massima variazione di un elemento nelle unità del codice resta sotto 7·10⁻⁷. A fine Extension gli autovalori locali sono circa −1,385, −0,970, −0,794, −0,103, −0,073 e −0,00967 giorno⁻¹. Il tempo lento passa da circa 97 a 103 giorni. Sono linearizzazioni istantanee. La stabilità periodica richiede la mappa fra dosi studiata in M10.

### Simmetria esatta per la sola uscita ponderale

Nel ramo PD0 con Cᵣ fisso, siano simultaneamente ignoti CL, V, K e Pᵣ. Per s positivo porre

$$
(CL',V',K',P_r')=(s CL,s V,K/s,P_r h(C_r,K/s)/h(C_r,K)).
$$

CL/V è invariato, le quantità in mg e i salti sono invariati, C′ = C/s. Vale h(C/s,K/s) = h(C,K). Anche Pᵣ′/h(Cᵣ,K′) resta invariato. Quindi P, EI, stati metabolici e peso coincidono per ogni calendario comune e uguali condizioni iniziali. La simmetria dimostra la **non identificabilità congiunta di queste quattro quantità dal solo peso** se sono libere e il dominio ammette la trasformazione. Per s ≤ 1 si rispetta il tetto. Con s = 0,95, verifica illustrativa separata dal disegno globale, C aumenta del 5,26% e lo scarto massimo di peso nelle due fasi post-stop è 1,43·10⁻¹³ kg arrotondato per eccesso. La calibrazione storica fissava PK e K. Questa dimostrazione non riguarda la loro stima separata con dati di concentrazione.

### Informazione disponibile alle visite

![Matrice delle derivate, spettro e confondibilità](../results/m14/02_identifiability.png)

Le nove colonne sono derivate rispetto a variazioni relative, cioè θⱼ ∂y/∂θⱼ, senza ponderazioni di precisione inventate. Ordine D, Pᵣ, K, Forbes, ka, CL, V, k, attività. Nelle derivate settimanali [M10](../analysis/sensitivity.py) si usa il passo fine 0,005 e il lato ammissibile al tetto. Con R = W(t)−W(stop), y = 100R/B, si differenzia come 100(dR−R dB/B)/B. In STEP 4 B è lo stato alla settimana 20 e varia. Nell’Extension B = W₀ resta fisso. Il peso iniziale è perturbato separatamente nel disegno globale. Un test ricontrolla direttamente la colonna D.

| Disegno | Dimensione | Diagnosi |
|---|---|---|
| Primario | 2×9 | Almeno 7 direzioni invisibili. Valori singolari 4,797 e 1,257 |
| STEP 4 | 7×9 | Almeno 2 direzioni invisibili |
| Extension | 4×9 | Almeno 5 direzioni invisibili |
| Congiunto | 11×9 | σ da 30,849 a 5,77·10⁻⁸. Rapporto numerico 5,35·10⁸ |
| Congiunto fissando V, poi l’intera PK | 11×8 e 11×6 | κ circa 1,12·10⁶ e 7,38·10⁴ |
| Solo D e Pᵣ, resto noto | 11×2 | κ circa 6,05. È un disegno condizionato, senza nuova stima |

La direzione teorica nulla nelle coordinate relative è (0, 3/7, −1, 0, 0, 1, 1, 0, 0). Il valore singolare residuo è compatibile con le differenze finite. Il rapporto teorico completo è infinito. Alle soglie illustrative 10⁻², 10⁻³, 10⁻⁴ di σ massimo restano 4, 5, 7 direzioni. Il coseno k–attività è +0,9937, quello Pᵣ–CL è −0,9639. Questi indicatori dipendono dalle scale e dal campionamento, senza inferenza strutturale dalla SVD. Impilare coorti diverse presuppone parametri condivisi e mostra un limite anche in tale scenario favorevole.

[Sezioni del costo STEP 1](../results/m14/diagnostics.json). Somma dei quadrati in pp² a coordinate rimanenti fisse. A D₀ ±60 il costo è 6,407 e 6,408 contro 2,786 nominale. A Pᵣ = 1440 e 1520 vale 12,430 e 5,204. I profili con riottimizzazione storici sono discussi in [M10 §8](technical_report_m10.md). Nessuna riottimizzazione qui. Mancano covarianze longitudinali e una verosimiglianza giustificata. Si escludono intervalli da likelihood, AIC, BIC e test di significatività.

## E · Robustezza globale esplorativa

[Disegno completo](../results/m14/scenarios.csv) e [riepilogo](../results/m14/diagnostics.json). Sequenza Sobol scrambled a nove dimensioni con seed M10 26110. Ogni colonna di ingresso del CSV è una coordinata unitaria u. Si mappa linearmente fra gli estremi con la funzione M10 [map_scenario](../analysis/uncertainty.py) e le sostituzioni esplicite in [settings](../analysis/m14.py). Peso iniziale ±5% con equilibrio ricostruito ed EC50 ±10% riprendono M13. Pᵣ varia da 1440 a 1600, quindi il centro del disegno è inferiore al nominale. Il deficit varia di ±60 kcal/giorno, il guadagno e l’attività di ±10%, Forbes di ±15% come in [M10](system_analysis_protocol.md). Queste ampiezze di stress mantengono positività e bound e consentono il confronto con esperimenti precedenti. Non descrivono frequenze cliniche.

La [FDA, Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=) dà gli estremi marginali di ka 0,023–0,043 h⁻¹, CL 0,045–0,047 L/h e V 10,0–11,2 L. Si moltiplicano i primi due per 24. CL e V condividono la stessa coordinata, dipendenza scelta in M10. D e Pᵣ sono separati qui per evitare il superamento del tetto e sondare la sensibilità fuori dalla correlazione M10. I due protocolli ricevono le stesse perturbazioni relative di peso. Ogni scenario ripete il run-in. Nessun punto eliminato, nessun filtro basato sulla bontà di adattamento a STEP 1. Il disegno non rappresenta un insieme di stime equiprobabili o necessariamente compatibili con la calibrazione.

| Prefisso | Vantaggio A, pp, q05 / mediana / q95 | Recupero A Extension, kg, q05 / mediana / q95 |
|---|---|---|
| 16 | 1,021 / 1,092 / 1,215 | 15,187 / 16,260 / 16,846 |
| 32 | 1,026 / 1,092 / 1,202 | 15,035 / 16,117 / 17,418 |
| 64 | 1,011 / 1,099 / 1,214 | 14,936 / 16,049 / 17,425 |

Su 64 punti il vantaggio va da 0,984 a 1,247 pp. Il recupero A varia da 5,852 a 6,762 kg in STEP 4 e da 14,275 a 18,166 kg nell’Extension. Il q95 dell’Extension cambia di 0,572 kg fra 16 e 32 punti. Fra 32 e 64 i tre quantili cambiano di meno di 0,10 kg. Stabilità empirica parziale, senza garanzia sugli estremi. Ripetendo su ogni punto il rettangolo M13 di ±0,75 e ±0,95 pp sulle due medie comuni, la differenza di SSE resta positiva ai vertici (minimo 1,546 pp²). L’inviluppo del vantaggio con margine di griglia è 0,718–1,298 pp arrotondato verso l’esterno. Vale per questi scenari e per la precisione assunta, senza significato di intervallo di confidenza.

I ranghi di Spearman del vantaggio sono +0,526 con Pᵣ e −0,462 con k. Nell’Extension k è associato al recupero con −0,793. Otto simulazioni supplementari esplorano due quadrati fattoriali con gli altri driver a metà. La differenza doppia y₁₁−y₁₀−y₀₁+y₀₀ vale −0,0033 pp per D×k e −0,0072 pp per Pᵣ×K sul vantaggio, −0,150 e −0,002 kg sul recupero Extension. Sono interazioni locali al disegno. Non sono indici di varianza Sobol. Nessuna conclusione fuori dai punti simulati.

## F · Dati e protocollo da approvare

La storia Git identifica `72e228c` per il confronto M07, `d771da3` per la calibrazione M09, `0814842` per le analisi M10, `4a777d7` per la [ricognizione M12](m12_evidence.md) e `cddf986` per il congelamento M13. STEP 1 ha contribuito a sviluppo e stima. STEP 4 ed Extension, inizialmente separati dalla stima, hanno poi contribuito alla valutazione e alla formulazione delle ipotesi. STEP 5 e 10 erano già noti in M12. Le ricerche nella storia di docs, README e dati elaborati non hanno trovato un precedente uso di S-LiTE e della coorte PCOS. Sono ora esaminati e non direttamente confrontabili. Nessuna coorte idonea ancora cieca identificata. Il PDF STEP 10 conservato localmente ha SHA-256 `d244c60e57c94d280f293d0a7d70f49b15c8e9334b12e5aaba2daa5d2132640e`.

1. **Trasporto esplorativo separato.** Prima di predire STEP 10, fissare profilo del supporto da documentazione esterna e condizioni iniziali da Tab. 1. Due letture indipendenti della Fig. 2A, coordinate, differenza tra lettori, barre e n. Confrontare per braccio le medie osservate a 66 e 80 settimane relative a settimana 0, riportare anche lo scarto a 52. RMSE in pp e bias. Nessuna sottrazione fra una stima imputata a 52 e la media osservata a 80. Nessuna selezione di parametri su questi dati. Se il sostegno rimane indeterminato, mostrare scenari separati senza scegliere il più vicino.
2. **Nuova verifica.** Riservare prima dell’accesso agli esiti una coorte esterna o siti distinti, con sostegno standardizzato e registrato, calendario effettivo, farmaci concomitanti, perdite al follow-up e motivazioni. Distinguere gruppi con diversa continuità del supporto, idealmente assegnata casualmente in uno studio autorizzato. Proposta di raccolta a 0, 1, 2, 4, 8, 12, 24 e 52 settimane dall’omissione. Misurare concentrazione e pasti soprattutto nelle prime otto settimane, peso, appetito e attività seriali, calorimetria e composizione al cambio, a 12, 24 e 52. Stimare l’ingresso comportamentale con una fonte indipendente dal peso di verifica. Separare apporto totale, compensazione e attività per evitare doppi conteggi.
3. **Regola futura.** Congelare versioni e gestione delle interruzioni prima dello sblocco. Confrontare medie di variazioni individuali dal cambio, stessa popolazione per modello e osservazione. Proposta primaria futura di RMSE a 12, 24 e 52 settimane, secondari a 4 e 8, bias e variazione appaiata in kg a 52. Fissare prima della raccolta un margine basato su ripetibilità strumentale, rilevanza concordata e precisione attesa da un pilota esterno. Richiedere vantaggio tardivo oltre tale margine, assenza di peggioramento precoce oltre il margine prestabilito e robustezza ai mancanti. Incertezza da ricampionamento per partecipante conservando la serie, solo con dati individuali e disegno adeguato. In mancanza dei requisiti, esito inconclusivo. Nessun cambiamento agli endpoint M13.

## G · Gerarchia minima proposta

![Ipotesi e disegno](../results/m14/03_hypotheses.png)

| Candidato | Stati / nuovi parametri liberi | Stima e confronto futuri |
|---|---|---|
| H0, eventualmente stratificato H4 | 7 / 0 | Bloccare M09. Verificare prima l’effetto della composizione misurata e della selezione nelle coorti disponibili. |
| H1 esterno | 7 / 0 | Sostituire soltanto l’ingresso dopo il cambio con D₀u(t) fornito indipendentemente. Confrontare con H0 su coorte riservata e sui segnali di apporto. |
| H1 parametrico, subordinato | 7 / 2 | Solo se l’andamento è sostenuto dai dati, stimare r e τ su una coorte comportamentale separata. Vincoli in C, verifica predittiva in F, rifiuto se i profili restano piatti. |
| H2 o H5 alternativi | 8 / 1 oppure 8 / 2 | Solo dopo evidenza temporale indipendente. Stimare da apporto e fame per H2, da esposizione e apporto per H5, con PK misurata. Confrontare la traiettoria dei mediatori e il peso su dati riservati. |
| H3 sostitutivo | 7 / 1 | Solo da calorimetria indipendente, verificare su dispendio e peso. Nessun nuovo stato di termogenesi. |

La modifica minima da valutare è H1 esterno, preceduta dall’audit H4. Un comportamento osservabile rende falsificabile l’attribuzione. H2, H3 e H5 rimangono alternative teoriche. Nessun candidato è stato implementato nel modello nominale.

## H · Contributo e limiti

Hall, Bosch e Strathe precedono il progetto su feedback, accoppiamento e ritardi. [Janzén et al., Parameter Identifiability of Fundamental Pharmacodynamic Models, introduzione ed esempi PK/PD, 10.3389/fphys.2016.00590](https://doi.org/10.3389/fphys.2016.00590) documentano il problema generale di identificabilità. Il contributo verificabile qui è esplicitare la simmetria per la normalizzazione M09, collegarla alla direzione quasi nulla osservata nelle visite STEP e mostrare perché il vantaggio iniziale non risolve lo scarto tardivo. Non si rivendica priorità teorica. H1 misurato aggiungerebbe un confronto sperimentale, H4 quantificherebbe il trasporto tra campioni. Una nuova dinamica avrebbe valore solo con predizioni distinte su segnali ausiliari. Nessuna indicazione terapeutica o conclusione sugli eventi avversi.

## I · Decisioni riservate al titolare

Richiesta di autorizzazione separata per l’eventuale verifica STEP 10 e per H1 con ingresso esterno, previa definizione della fonte. Restano sospesi nuovi stati, qualsiasi ricalibrazione, scelte di parametri dai residui e cambi di endpoint. Il passaggio a controllo o validazione di estensioni richiede una nuova decisione e dati adeguati.

### Riproduzione

Con le [dipendenze del progetto](../requirements-app.txt), dalla radice, eseguire in ordine i comandi seguenti. Il primo controlla separatamente M13. Il secondo rifà le 72 simulazioni e le diagnosi. Il terzo genera le tre tavole.

~~~sh
python -m validation.m13 --output build/m14-baseline
python -m analysis.m14 --output build/m14-replay
python -m scripts.m14_figures --output build/m14-replay
python -m pytest -q --durations=5
~~~

Il flag facoltativo `--reuse-design` del secondo comando richiede il CSV già presente nella cartella di uscita e salta la simulazione dei punti. Conservare le versioni [M13](../results/m13/metrics.json) per confrontare byte e grafici. I test di regressione e le repliche numeriche sono distinti dalla verifica clinica.
