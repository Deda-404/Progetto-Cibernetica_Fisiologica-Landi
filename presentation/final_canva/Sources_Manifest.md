# Fonti delle slide

Base scientifica Git `89c7fd1535aff96afb885780bc00af72411f8eae`. I risultati M02–M16 si riferiscono ai dati aggregati e alle simulazioni versionate. Le nuove figure riorganizzano gli archivi o ripetono le configurazioni M09 congelate. La mappa PD valuta la legge implementata sul dominio di concentrazione nominale. Ogni punto osservato deriva da una riga disponibile.

Le unità del progetto sono giorni, kg, kcal, mg e L. Il tempo dei grafici clinici è espresso in settimane da 7 giorni. Le percentuali ponderali M09 partono dalla settimana 0 del protocollo, i residui STEP 4 M13 usano la settimana 20 e i residui sono in punti percentuali. Per le conversioni e per le definizioni delle visite, si vedano [provenienza dei dati](../../data/processed/README.md), [registro dei parametri](../../docs/parameter_registry.md) e [protocollo](../../docs/identification_protocol.md).

## Fonti per slide

### 01 · Modellazione e controllo della dinamica ponderale durante e dopo il trattamento con semaglutide

- Repository. [`report/exam/01.tex`](../../report/exam/01.tex).
- Nota di interpretazione. Il modello accoppia esposizione, soppressione dell’apporto e retroazione dell’appetito. Il controllore è un esperimento accademico.

### 02 · Percorso del progetto

- Repository. [`report/relazione_finale.tex`](../../report/relazione_finale.tex).
- Nota di interpretazione. Seguire le frecce lungo le tre righe. Le quantità misurate nei trial e quelle simulate rispondono a domande diverse.

### 03 · La sospensione cambia gli ingressi

- Wilding et al. (2021), STEP 1, Methods. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Rubino et al. (2021), STEP 4, Methods. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, §§ 2.1–2.4. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`docs/project_proposal.md`](../../docs/project_proposal.md), [`report/m12/01_introduzione.tex`](../../report/m12/01_introduzione.tex), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py).
- Nota di interpretazione. Il regime nominale è sottocutaneo, con mantenimento a 2,4 mg. La popolazione obiettivo della proposta era più stretta della popolazione effettiva dei trial. Lo stato metabolico al cambio non è osservato nelle curve STEP.

### 04 · Cinque domande sul recupero ponderale

- Repository. [`report/exam/01.tex`](../../report/exam/01.tex).
- Nota di interpretazione. Nella terza riga distinguere esplicitamente le due finestre. Per il controllo tenere fisso lo stato iniziale entro ciascun profilo.

### 05 · Metodo e ruolo degli studi

- Wilding et al. (2021), STEP 1, Fig. 1B. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Rubino et al. (2021), STEP 4, Fig. 2C e Tab. 2. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, Fig. 1A e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`docs/identification_protocol.md`](../../docs/identification_protocol.md), [`docs/final_audit.md`](../../docs/final_audit.md), [`data/processed/README.md`](../../data/processed/README.md), [`results/predictions/README.md`](../../results/predictions/README.md).
- Nota di interpretazione. Le medie digitalizzate sono letture di visite, con incertezza grafica distinta dalla dispersione clinica. Le stime treatment policy o gli endpoint appaiati restano separati dalle medie usate nei residui.

### 06 · Hall 2011 e il limite lineare

- Hall et al. (2011), Webappendix, eq. 10–15. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall e Chow (2011), p. 67, dopo eq. 4. [10.3945/ajcn.111.014399](https://doi.org/10.3945/ajcn.111.014399)
- Repository. [`src/cibernetica/metabolism.py`](../../src/cibernetica/metabolism.py), [`simulations/hall_linear.py`](../../simulations/hall_linear.py), [`results/metrics/hall_linear.json`](../../results/metrics/hall_linear.json), [`docs/mathematical_model.md`](../../docs/mathematical_model.md).
- Equazioni. [`eq-6-1.svg`](assets/eq-6-1.svg), [`eq-6-2.svg`](assets/eq-6-2.svg).
- Nota di interpretazione. La soluzione per ingresso costante è w(t)=w*+[w(0)−w*] exp(−t/τ). Le tre quantità ρẇ, ΔEI ed εw hanno unità kcal/giorno. Nella letteratura i coefficienti variano con la composizione e il punto di lavoro.

### 07 · Bilancio energetico e composizione corporea

- Hall et al. (2011), Webappendix, pp. 1–4, eq. 1–10. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Repository. [`src/cibernetica/hall_nonlinear.py`](../../src/cibernetica/hall_nonlinear.py), [`docs/mathematical_model.md`](../../docs/mathematical_model.md), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`report/m12/03_modello.tex`](../../report/m12/03_modello.tex).
- Equazioni. [`eq-7-1.svg`](assets/eq-7-1.svg), [`eq-7-2.svg`](assets/eq-7-2.svg).
- Nota di interpretazione. Densità originali di grasso, tessuto magro e glicogeno pari a 39 500, 7600 e 17 600 kJ/kg, divise per 4,184 per ottenere kcal/kg. dECF=1 kg/L è l’approssimazione del progetto. La quota di carboidrati è assunta al 50% e la variazione del sodio è posta a zero. W−F include componenti diverse dal solo tessuto magro.

### 08 · Hall 2024 e retroazione dell’appetito

- Hall (2024), Methods, Results, Tab. 1 e Fig. 1G–H. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`src/cibernetica/appetite.py`](../../src/cibernetica/appetite.py), [`simulations/hall_appetite.py`](../../simulations/hall_appetite.py), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Equazioni. [`eq-8-1.svg`](assets/eq-8-1.svg).
- Nota di interpretazione. P è una soppressione fenomenologica complessiva. k della rampa di Hall e il k₀ di riferimento senza farmaco sono quantità distinte. Il fattore 2,756 deriva dalle densità arrotondate della Tab. 1 e mantiene la massa grassa basale in M03. La Tab. 1 locale riporta 2,5 mg nell’intestazione, mentre Methods, Results e Fig. 1G–H descrivono 2,4 mg.

### 09 · Riproduzione dei risultati di Hall

- Hall et al. (2011), Fig. 3. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Tab. 1 e Fig. 1G–H. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`results/metrics/hall_lancet.json`](../../results/metrics/hall_lancet.json), [`results/metrics/hall_figure_1gh.json`](../../results/metrics/hall_figure_1gh.json), [`results/metrics/hall_figure_1gh_residuals.csv`](../../results/metrics/hall_figure_1gh_residuals.csv), [`data/processed/README.md`](../../data/processed/README.md), [`results/figures/hall_lancet.png`](../../results/figures/hall_lancet.png), [`results/figures/hall_figure_1gh.png`](../../results/figures/hall_figure_1gh.png).
- Risorse. [`hall_lancet.png`](assets/hall_lancet.png), [`hall_figure_1gh.png`](assets/hall_figure_1gh.png).
- Nota di interpretazione. Ordine di grandezza dell’incertezza di lettura: ±0,3 pp per il peso simulato pubblicato, ±0,4 pp per grasso e marcatori clinici, ±10 kcal/giorno per i flussi. RMSE su grasso, apporto e dispendio: 0,279 pp, 17,19 e 11,56 kcal/giorno. La ricostruzione conserva un bias positivo anche sulla griglia di arrotondamento.

### 10 · Farmacocinetica della semaglutide

- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4 e nota alla Fig. 4.1.6. [Documento](https://www.fda.gov/media/166020/download)
- Repository. [`src/cibernetica/pk.py`](../../src/cibernetica/pk.py), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`simulations/semaglutide_pk.py`](../../simulations/semaglutide_pk.py), [`results/metrics/semaglutide_pk.json`](../../results/metrics/semaglutide_pk.json).
- Equazioni. [`eq-12-1.svg`](assets/eq-12-1.svg).
- Nota di interpretazione. M = 4113,6 g/mol. Il fattore 10⁶ converte mg/L in nmol/L. Per dose singola e t ≥ 0, Aᶜ*=D kₐ (exp(−kₑt)−exp(−kₐt))/(kₐ−kₑ). Nel limite kₐ=kₑ resta D kₐ t exp(−kₐt).

### 11 · Farmacodinamica dipendente dall’esposizione

- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Friedrichsen et al. (2021), Methods e Fig. 2–3. [10.1111/dom.14280](https://doi.org/10.1111/dom.14280)
- Strathe et al. (2023), §§ 2.2–3.3. [10.1111/dom.15211](https://doi.org/10.1111/dom.15211)
- Repository. [`src/cibernetica/pd.py`](../../src/cibernetica/pd.py), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py), [`identification/config.py`](../../identification/config.py), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`report/m12/02_fondamenti.tex`](../../report/m12/02_fondamenti.tex).
- Risorse. [`pd_effect.png`](assets/pd_effect.png).
- Equazioni. [`eq-14-1.svg`](assets/eq-14-1.svg).
- Nota di interpretazione. Friedrichsen et al. riportano −35% di apporto in un pasto ad libitum dopo 20 settimane in 72 adulti. Il risultato sostiene il segno, senza fornire un valore giornaliero di P o una EC₅₀ clinica. Strathe et al. motivano l’uso dell’esposizione, con una struttura diversa.

### 12 · Architettura del modello integrato

- Hall et al. (2011), Webappendix, eq. 1–9. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`src/cibernetica/model.py`](../../src/cibernetica/model.py), [`src/cibernetica/pd.py`](../../src/cibernetica/pd.py), [`docs/block_diagrams/schema_m11.tex`](../../docs/block_diagrams/schema_m11.tex), [`docs/mathematical_model.md`](../../docs/mathematical_model.md).
- Nota di interpretazione. Nel nodo di somma EI=EI₀−Dsv−P(C)−k(C)(W−W₀). P e Dsv sono in kcal/giorno. Il guadagno k trasforma una differenza in kg in un flusso energetico. M06 accoppia i blocchi, M09 seleziona PD0/Emax.

### 13 · Sistema ibrido e condizioni di salto

- Rubino et al. (2021), STEP 4, Methods, Procedures. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, § 2.1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`src/cibernetica/model.py`](../../src/cibernetica/model.py), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py), [`docs/mathematical_model.md`](../../docs/mathematical_model.md), [`docs/system_analysis_protocol.md`](../../docs/system_analysis_protocol.md), [`tests/test_integrated_model.py`](../../tests/test_integrated_model.py).
- Equazioni. [`eq-16-1.svg`](assets/eq-16-1.svg).
- Nota di interpretazione. Il salto è una traslazione con Jacobiano identità. La legge fra eventi integra gli stessi stati in prosecuzione e sospensione. Il termine Dsv del riferimento M09 è costante finché il supporto è attivo.

### 14 · Identificazione e selezione del riferimento

- Wilding et al. (2021), STEP 1, Fig. 1B, medie on-treatment. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`identification/fit.py`](../../identification/fit.py), [`identification/objective.py`](../../identification/objective.py), [`identification/config.py`](../../identification/config.py), [`docs/identification_protocol.md`](../../docs/identification_protocol.md), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md).
- Risorse. [`model_candidates.png`](assets/model_candidates.png).
- Nota di interpretazione. Ottimizzazione trust-region reflective, quattro partenze, seed 26009, massimo 70 valutazioni per partenza. Con partizione modificata, PD1/Hill porta l’RMSE a 0,163 pp contro 0,339 di PD1/Emax. Il miglioramento assoluto rimane sotto soglia e la modulazione raggiunge il limite. Il protocollo controlla anche convergenza, rango, condizionamento e coseni.

### 15 · STEP 1 durante il trattamento

- Wilding et al. (2021), STEP 1, Methods e Fig. 1B, p. 994. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Repository. [`results/m12/figures/step1_weight.pdf`](../../results/m12/figures/step1_weight.pdf), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`data/processed/step_1.csv`](../../data/processed/step_1.csv), [`data/processed/README.md`](../../data/processed/README.md), [`report/m12/05_risultati.tex`](../../report/m12/05_risultati.tex).
- Risorse. [`step1_weight.png`](assets/step1_weight.png).
- Nota di interpretazione. Residuo = simulato meno osservato in punti percentuali. A 68 settimane ci sono 1059 osservazioni nel braccio semaglutide e 499 nel placebo. Incertezza di digitalizzazione ±0,20 pp. L’analisi primaria treatment policy ha una definizione diversa.

### 16 · STEP 4 tra prosecuzione e sospensione

- Rubino et al. (2021), STEP 4, Methods, Fig. 2C p. 1421 e Tab. 2 p. 1420. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Repository. [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`results/metrics/clinical_validation_residuals.csv`](../../results/metrics/clinical_validation_residuals.csv), [`data/processed/step_4.csv`](../../data/processed/step_4.csv), [`data/processed/README.md`](../../data/processed/README.md), [`delivery/simulator.py`](../../delivery/simulator.py).
- Risorse. [`step4_weight.png`](assets/step4_weight.png).
- Nota di interpretazione. 902 iniziano il run-in, 803 randomizzati: 535 proseguono, 268 passano a placebo. L’RMSE ancorato della sospensione passa da 0,68 a 1,54 pp. Le medie in-trial digitalizzate hanno incertezza indicativa ±0,25 pp, separate dagli endpoint treatment policy.

### 17 · STEP 1 Extension e recupero prolungato

- Wilding et al. (2022), Extension, §§ 2.1–2.4, Fig. 1A e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`data/processed/step_1_extension.csv`](../../data/processed/step_1_extension.csv), [`data/processed/README.md`](../../data/processed/README.md), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md), [`delivery/simulator.py`](../../delivery/simulator.py).
- Risorse. [`extension_weight.png`](assets/extension_weight.png).
- Nota di interpretazione. ExAS n=327, 228 ex semaglutide e 99 ex placebo. L’endpoint in kg usa 197 differenze appaiate ex semaglutide. L’asse grafico resta riferito alla randomizzazione STEP 1 e i marcatori sono digitalizzati (±0,20 pp).

### 18 · Il washout rallenta il primo recupero

- Rubino et al. (2021), STEP 4, Fig. 2C. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Repository. [`results/m13/visits.csv`](../../results/m13/visits.csv), [`docs/technical_report_m13.md`](../../docs/technical_report_m13.md).
- Risorse. [`results/m13/figures/02_finestra.png`](../../results/m13/figures/02_finestra.png).
- Nota di interpretazione. Confrontare le pendenze iniziali. I 1,54 pp di M09 sono riferiti alla settimana zero. Qui il denominatore è il peso al cambio.

### 19 · Equilibrio e stabilità sulla foglia di Forbes

- Hall et al. (2011), Webappendix, eq. 3–4 e 10–15. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Methods. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`analysis/stability.py`](../../analysis/stability.py), [`analysis/periodic_stability.py`](../../analysis/periodic_stability.py), [`analysis/linearization.py`](../../analysis/linearization.py), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`results/figures/periodic_stability.png`](../../results/figures/periodic_stability.png), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md).
- Risorse. [`periodic_stability.png`](assets/periodic_stability.png).
- Equazioni. [`eq-17-1.svg`](assets/eq-17-1.svg).
- Nota di interpretazione. L’invariante deriva da ΔL̇=(C_F/F)Ḟ per F>0 e si conserva anche nei salti. A C costante il ramo ridotto ha w*=−(Dsv+P)/(ε+k). L’equilibrio con C positiva imposta è un riferimento analitico, mentre con dosi periodiche l’oggetto è un’orbita.

### 20 · Sensibilità, identificabilità e incertezza

- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4, intervalli marginali PK. [Documento](https://www.fda.gov/media/166020/download)
- Wilding et al. (2022), Extension, Tab. S1, differenze appaiate. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`analysis/sensitivity.py`](../../analysis/sensitivity.py), [`analysis/identifiability.py`](../../analysis/identifiability.py), [`analysis/uncertainty.py`](../../analysis/uncertainty.py), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json).
- Risorse. [`sensitivity_detail.png`](assets/sensitivity_detail.png), [`identifiability_detail.png`](assets/identifiability_detail.png), [`uncertainty_detail.png`](assets/uncertainty_detail.png).
- Nota di interpretazione. Variare k₀ del 10% muove l’ottimo della soppressione di circa 111 kcal/giorno. Allargare il solo tetto a guadagno nominale lo sposta di 0,43. Sono ammissibili 256 propagazioni nei due protocolli e due centri. I quantili non hanno un livello di copertura clinica e i driver dipendenti non sono indici Sobol indipendenti.

### 21 · Pesi identici con concentrazioni diverse

- Repository. [`docs/technical_report_m14.md`](../../docs/technical_report_m14.md), [`report/exam/06.tex`](../../report/exam/06.tex).
- Nota di interpretazione. Sostituire nella frazione z e semplificare s. La prova riguarda quattro parametri liberi. Nella stima storica PK e K erano fissati.

### 22 · Quanto persiste il vantaggio iniziale?

- Repository. [`docs/technical_report_m16.md`](../../docs/technical_report_m16.md), [`results/m16/metrics.csv`](../../results/m16/metrics.csv), [`docs/control_validation_protocol.md`](../../docs/control_validation_protocol.md).
- Nota di interpretazione. Leggere la linea del tempo da sinistra a destra. Lo stop nell’Extension dà 16,59 kg a 48 settimane e 16,74 a 52.

### 23 · Due anelli con riferimenti diversi

- Repository. [`docs/technical_report_m15.md`](../../docs/technical_report_m15.md), [`results/m15/local.json`](../../results/m15/local.json).
- Nota di interpretazione. A dodici settimane la raggiungibilità senza vincoli ha rango numerico 5 su 6 alla stessa soglia. Il test locale non prova perdita strutturale di rango.

### 24 · Un proporzionale sul peso misurato

- Repository. [`docs/technical_report_m15.md`](../../docs/technical_report_m15.md), [`results/m15/local.json`](../../results/m15/local.json).
- Nota di interpretazione. Nel tratto interno la pendenza è 1/8 per kg. In saturazione è nulla. Alla soglia distinguere le due derivate laterali.

### 25 · Piano ottimo ad anello aperto

- Repository. [`docs/technical_report_m15.md`](../../docs/technical_report_m15.md), [`results/m15/local.json`](../../results/m15/local.json).
- Nota di interpretazione. Contare i livelli per blocco. La ricerca è esaustiva nel piccolo insieme discreto. Altri profili temporali restano fuori.

### 26 · NMPC a insieme finito

- Repository. [`docs/technical_report_m15.md`](../../docs/technical_report_m15.md), [`results/m15/local.json`](../../results/m15/local.json).
- Nota di interpretazione. Distinguere passo del solutore, campione settimanale e periodo di aggiornamento di quattro settimane. Se mancano candidati validi il ripiego è zero.

### 27 · Un costo comune su orizzonti diversi

- Repository. [`docs/technical_report_m15.md`](../../docs/technical_report_m15.md), [`results/m15/local.json`](../../results/m15/local.json).
- Nota di interpretazione. La somma va da i uguale a zero a H meno uno. L’ultimo errore e con indice H compare anche nel termine terminale.

### 28 · Recupero simulato a 48 settimane

- Repository. [`docs/technical_report_m16.md`](../../docs/technical_report_m16.md), [`results/m16/metrics.csv`](../../results/m16/metrics.csv), [`docs/control_validation_protocol.md`](../../docs/control_validation_protocol.md).
- Nota di interpretazione. La rampa R12 distribuisce la riduzione su dodici settimane. Il segno negativo indica un peso inferiore al riferimento. Calcolare le differenze prima degli arrotondamenti.

### 29 · Il vantaggio si riduce dopo lo stop comune

- Repository. [`docs/technical_report_m16.md`](../../docs/technical_report_m16.md), [`results/m16/metrics.csv`](../../results/m16/metrics.csv), [`docs/control_validation_protocol.md`](../../docs/control_validation_protocol.md), [`results/m16/traces.csv`](../../results/m16/traces.csv).
- Risorse. [`tail.png`](assets/tail.png).
- Nota di interpretazione. Confrontare i marcatori a 12 e 48 settimane. Comando nullo non significa concentrazione immediatamente nulla. Il grafico non stabilisce un nuovo equilibrio.

### 30 · Il confronto dipende dagli obiettivi

- Repository. [`docs/technical_report_m16.md`](../../docs/technical_report_m16.md), [`results/m16/metrics.csv`](../../results/m16/metrics.csv), [`docs/control_validation_protocol.md`](../../docs/control_validation_protocol.md).
- Nota di interpretazione. Sommare le due equazioni PK per eliminare l’assorbimento. A parità di massa iniziale e finale, la somma delle dosi determina l’AUC totale.

### 31 · Due scenari in cui NMPC coincide con Stop

- Repository. [`docs/technical_report_m16.md`](../../docs/technical_report_m16.md), [`results/m16/metrics.csv`](../../results/m16/metrics.csv), [`docs/control_validation_protocol.md`](../../docs/control_validation_protocol.md).
- Risorse. [`results/m16/counterexamples.png`](../../results/m16/counterexamples.png).
- Nota di interpretazione. La differenza tra uscite è la differenza dei pesi basali meno quella delle masse grasse basali, a glicogeno basale comune. Gli stress separati riguardano struttura, rumore e quantità centrale.

### 32 · Eventi avversi durante il trattamento

- Wilding et al. (2021), STEP 1, Tab. 3 e Fig. S8. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Wharton et al. (2022), §§ 3.2–3.5, Fig. 1, 2, 4 e Tab. S2. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Newcombe (1998), Metodo 10. [10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I](https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8%3C873::AID-SIM779%3E3.0.CO;2-I)
- Repository. [`data/processed/m12_adverse_events.csv`](../../data/processed/m12_adverse_events.csv), [`results/m12/adverse_events.json`](../../results/m12/adverse_events.json), [`results/m12/figures/gi_duration.pdf`](../../results/m12/figures/gi_duration.pdf), [`docs/nausea_assessment.md`](../../docs/nausea_assessment.md), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Risorse. [`step1_events.png`](assets/step1_events.png), [`gi_duration.png`](assets/gi_duration.png).
- Nota di interpretazione. STEP 1 nausea: 62,6 contro 17,6 episodi per 100 anni-persona. Mediana stipsi 35 contro 25 giorni. Finestra on-treatment con dose recente entro 49 giorni secondo Tab. 3. IC puntuale Newcombe metodo 10, senza correzione per molteplicità. Wharton include STEP 1 nel pooling di STEP 1–3.

### 33 · Eventi dopo il passaggio a placebo

- Rubino et al. (2021), STEP 4, Methods, Tab. 3 e nota b. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wharton et al. (2022), § 3.6 e Fig. 2E–H. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Wilding et al. (2022), Extension, § 2.2. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- McGowan et al. (2024), STEP 10, Methods, Results e Tab. 3. [10.1016/S2213-8587(24)00182-7](https://doi.org/10.1016/S2213-8587(24)00182-7)
- Repository. [`data/processed/m12_adverse_events.csv`](../../data/processed/m12_adverse_events.csv), [`results/m12/adverse_events.json`](../../results/m12/adverse_events.json), [`docs/m12_evidence.md`](../../docs/m12_evidence.md), [`report/m12/05_risultati.tex`](../../report/m12/05_risultati.tex).
- Risorse. [`step4_events.png`](assets/step4_events.png).
- Nota di interpretazione. La Tab. 3 riporta la fase randomizzata e una finestra legata al prodotto assegnato. Methods descrive raccolta fino a settimana 75. Lo 0 osservato per pancreatite in entrambi i bracci non stima un rischio nullo. STEP 10 fornisce casi selezionati senza tassi separati per washout e follow-up tardivo.

### 34 · Che cosa dimostra il confronto?

- Wilding et al. (2022), Extension, Methods §2. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`report/exam/09.tex`](../../report/exam/09.tex), [`report/exam/10.tex`](../../report/exam/10.tex).
- Nota di interpretazione. L’errore a 52 settimane non è una banda di incertezza sulla differenza fra politiche a 48 settimane.

### 35 · Come verificare la persistenza dell’effetto

- Repository. [`report/exam/10.tex`](../../report/exam/10.tex).
- Nota di interpretazione. Tenere distinta una futura prova su coorte indipendente dal confronto retrospettivo già svolto.

### 36 · Grazie per l’attenzione

- Repository. [`report/exam/10.tex`](../../report/exam/10.tex).
- Nota di interpretazione. Per le domande ripartire dalla simmetria parametrica, dal confronto a 12 e 48 settimane o dai due controesempi.

## Derivazione grafica

- Hall, titolazione PK, pannelli del sistema integrato e stabilità periodica riprendono i raster di `results/figures`. Le tre diagnostiche M10 usano direttamente le serie nel JSON archiviato. Il diamante nel grafico d’incertezza indica l’endpoint clinico appaiato dell’Extension riportato in Tab. S1.
- La calibrazione, le durate e la sequenza washout/peso derivano dai PDF M12. I grafici per STEP 4 ed Extension riproducono il simulatore archiviato senza rifit e sovrappongono i marcatori digitalizzati.
- I residui provengono da `clinical_validation_residuals.csv`. Le frequenze derivano da persone con almeno un evento divise per persone del braccio. Le mediane GI provengono dalla Fig. S8 STEP 1.
- Il grafico Stop meno NMPC deriva dai campioni nominali di M16. Si rigenera con `python -m presentation.final_canva.source.tail`. I pannelli M13 e M16 usano direttamente le figure congelate.
- I biomarcatori mantengono unità e natura delle medie. I denominatori e le dispersioni rimangono in `m12_extension_markers.csv`.
- I grafici vettoriali ridisegnati e le formule sono disponibili anche come SVG. Le slide usano PNG incorporati per compatibilità. Schemi e tabelle quantitative rimangono elementi editabili in PowerPoint.
