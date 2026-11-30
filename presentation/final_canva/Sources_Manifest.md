# Fonti delle slide

Base scientifica Git `796e5f6229376ea1d90e321296e584436ac8a5e3`. I risultati M02–M12 si riferiscono ai dati aggregati e alle simulazioni versionate. Le nuove figure riorganizzano gli archivi o ripetono le configurazioni M09 congelate. La mappa PD valuta la legge implementata sul dominio di concentrazione nominale. Ogni punto osservato deriva da una riga disponibile.

Le unità del progetto sono giorni, kg, kcal, mg e L. Il tempo dei grafici clinici è espresso in settimane da 7 giorni. Le percentuali ponderali partono dalla settimana 0 del protocollo e i residui sono in punti percentuali. Per le conversioni e per le definizioni delle visite, si vedano [provenienza dei dati](../../data/processed/README.md), [registro dei parametri](../../docs/parameter_registry.md) e [protocollo](../../docs/identification_protocol.md).

## Fonti per slide

### 01 · Modellazione dinamica degli effetti della semaglutide sul peso corporeo e analisi della sicurezza durante e dopo il trattamento

- Repository. [`report/m12/01_introduzione.tex`](../../report/m12/01_introduzione.tex), [`docs/project_proposal.md`](../../docs/project_proposal.md), [`docs/final_audit.md`](../../docs/final_audit.md).
- Nota di interpretazione. Contributo personale documentato: concezione della domanda, scelta della semaglutide e direzione scientifica. La relazione dichiara lo sviluppo software e documentale assistito da strumenti informatici, inclusa l’IA.

### 02 · Percorso del progetto

- Repository. [`docs/roadmap.md`](../../docs/roadmap.md), [`docs/research_log.md`](../../docs/research_log.md), [`docs/final_audit.md`](../../docs/final_audit.md).
- Nota di interpretazione. M02–M03 comprendono i benchmark di Hall. M04–M06 introducono PK, PD e accoppiamento. M07 congela le previsioni iniziali. M08 valuta la nausea. M09–M10 coprono stima e analisi sistemistica. M12 riunisce le quattro domande.

### 03 · La sospensione cambia gli ingressi

- Wilding et al. (2021), STEP 1, Methods. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Rubino et al. (2021), STEP 4, Methods. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, §§ 2.1–2.4. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`docs/project_proposal.md`](../../docs/project_proposal.md), [`report/m12/01_introduzione.tex`](../../report/m12/01_introduzione.tex), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py).
- Nota di interpretazione. Il regime nominale è sottocutaneo, con mantenimento a 2,4 mg. La popolazione obiettivo della proposta era più stretta della popolazione effettiva dei trial. Lo stato metabolico al cambio non è osservato nelle curve STEP.

### 04 · Quattro domande scientifiche

- Repository. [`report/m12/01_introduzione.tex`](../../report/m12/01_introduzione.tex), [`docs/research_log.md`](../../docs/research_log.md), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Nota di interpretazione. Le due domande sul peso usano un sistema dinamico e medie di gruppo. Le due sulla sicurezza usano dati aggregati descrittivi. La relazione formalizza i quattro quesiti dopo l’impostazione iniziale centrata sul recupero.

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

### 10 · Controlli numerici prima della stima

- Hall et al. (2011), Fig. 3 ed eq. 10–15 dell’appendice. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Fig. 1G–H. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4. [Documento](https://www.fda.gov/media/166020/download)
- Repository. [`results/metrics/hall_linear.json`](../../results/metrics/hall_linear.json), [`results/metrics/hall_lancet.json`](../../results/metrics/hall_lancet.json), [`results/metrics/hall_figure_1gh.json`](../../results/metrics/hall_figure_1gh.json), [`results/metrics/semaglutide_pk.json`](../../results/metrics/semaglutide_pk.json), [`results/figures/hall_linear.png`](../../results/figures/hall_linear.png), [`tests/test_pk.py`](../../tests/test_pk.py), [`tests/test_integrated_model.py`](../../tests/test_integrated_model.py).
- Risorse. [`hall_linear.png`](assets/hall_linear.png).
- Nota di interpretazione. Il gradino illustrativo del grafico è uno stimolo di verifica e il ramo lineare ha soluzione esatta per tratti. Gli errori Hall e PK hanno unità e riferimenti distinti.

### 11 · Architettura del modello integrato

- Hall et al. (2011), Webappendix, eq. 1–9. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`src/cibernetica/model.py`](../../src/cibernetica/model.py), [`src/cibernetica/pd.py`](../../src/cibernetica/pd.py), [`docs/block_diagrams/schema_m11.tex`](../../docs/block_diagrams/schema_m11.tex), [`docs/mathematical_model.md`](../../docs/mathematical_model.md).
- Nota di interpretazione. Nel nodo di somma EI=EI₀−Dsv−P(C)−k(C)(W−W₀). P e Dsv sono in kcal/giorno. Il guadagno k trasforma una differenza in kg in un flusso energetico. M06 accoppia i blocchi, M09 seleziona PD0/Emax.

### 12 · Farmacocinetica della semaglutide

- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4 e nota alla Fig. 4.1.6. [Documento](https://www.fda.gov/media/166020/download)
- Repository. [`src/cibernetica/pk.py`](../../src/cibernetica/pk.py), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`simulations/semaglutide_pk.py`](../../simulations/semaglutide_pk.py), [`results/metrics/semaglutide_pk.json`](../../results/metrics/semaglutide_pk.json).
- Equazioni. [`eq-12-1.svg`](assets/eq-12-1.svg).
- Nota di interpretazione. M = 4113,6 g/mol. Il fattore 10⁶ converte mg/L in nmol/L. Per dose singola e t ≥ 0, Aᶜ*=D kₐ (exp(−kₑt)−exp(−kₐt))/(kₐ−kₑ). Nel limite kₐ=kₑ resta D kₐ t exp(−kₐt).

### 13 · Titolazione e washout

- Rubino et al. (2021), STEP 4, Methods, Procedures. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4. [Documento](https://www.fda.gov/media/166020/download)
- Repository. [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py), [`results/figures/semaglutide_pk.png`](../../results/figures/semaglutide_pk.png), [`results/metrics/semaglutide_pk.json`](../../results/metrics/semaglutide_pk.json), [`data/processed/semaglutide_pk_observed_summary.csv`](../../data/processed/semaglutide_pk_observed_summary.csv), [`data/processed/README.md`](../../data/processed/README.md).
- Risorse. [`semaglutide_pk.png`](assets/semaglutide_pk.png).
- Nota di interpretazione. La PK tipica simulata ha concentrazione media periodica 75,99 nmol/L. Nella monografia canadese, in altra coorte, la media da AUC è 87,49 nmol/L. Il grafico in basso usa l’origine della prima dose omessa.

### 14 · Farmacodinamica dipendente dall’esposizione

- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Friedrichsen et al. (2021), Methods e Fig. 2–3. [10.1111/dom.14280](https://doi.org/10.1111/dom.14280)
- Strathe et al. (2023), §§ 2.2–3.3. [10.1111/dom.15211](https://doi.org/10.1111/dom.15211)
- Repository. [`src/cibernetica/pd.py`](../../src/cibernetica/pd.py), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py), [`identification/config.py`](../../identification/config.py), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`docs/parameter_registry.md`](../../docs/parameter_registry.md), [`report/m12/02_fondamenti.tex`](../../report/m12/02_fondamenti.tex).
- Risorse. [`pd_effect.png`](assets/pd_effect.png).
- Equazioni. [`eq-14-1.svg`](assets/eq-14-1.svg).
- Nota di interpretazione. Friedrichsen et al. riportano −35% di apporto in un pasto ad libitum dopo 20 settimane in 72 adulti. Il risultato sostiene il segno, senza fornire un valore giornaliero di P o una EC₅₀ clinica. Strathe et al. motivano l’uso dell’esposizione, con una struttura diversa.

### 15 · PD0 e PD1 nella dinamica integrata

- Hall (2024), Methods, guadagno basale. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`src/cibernetica/pd.py`](../../src/cibernetica/pd.py), [`results/metrics/integrated_pkpd.json`](../../results/metrics/integrated_pkpd.json), [`results/figures/integrated_pkpd.png`](../../results/figures/integrated_pkpd.png), [`simulations/integrated_pkpd.py`](../../simulations/integrated_pkpd.py), [`docs/identification_protocol.md`](../../docs/identification_protocol.md).
- Risorse. [`integrated_detail.png`](assets/integrated_detail.png).
- Equazioni. [`eq-15-1.svg`](assets/eq-15-1.svg).
- Nota di interpretazione. In M09 k₀ è 95 kcal/(kg·giorno), ancorato a Hall 2024. Il vincolo 0≤η≤0,95 preserva un guadagno positivo. I pannelli M06 illustrano la dinamica integrata e precedono la selezione M09.

### 16 · Sistema ibrido e condizioni di salto

- Rubino et al. (2021), STEP 4, Methods, Procedures. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, § 2.1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`src/cibernetica/model.py`](../../src/cibernetica/model.py), [`src/cibernetica/scenarios.py`](../../src/cibernetica/scenarios.py), [`docs/mathematical_model.md`](../../docs/mathematical_model.md), [`docs/system_analysis_protocol.md`](../../docs/system_analysis_protocol.md), [`tests/test_integrated_model.py`](../../tests/test_integrated_model.py).
- Equazioni. [`eq-16-1.svg`](assets/eq-16-1.svg).
- Nota di interpretazione. Il salto è una traslazione con Jacobiano identità. La legge fra eventi integra gli stessi stati in prosecuzione e sospensione. Il termine Dsv del riferimento M09 è costante finché il supporto è attivo.

### 17 · Equilibrio e stabilità sulla foglia di Forbes

- Hall et al. (2011), Webappendix, eq. 3–4 e 10–15. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall (2024), Methods. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`analysis/stability.py`](../../analysis/stability.py), [`analysis/periodic_stability.py`](../../analysis/periodic_stability.py), [`analysis/linearization.py`](../../analysis/linearization.py), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`results/figures/periodic_stability.png`](../../results/figures/periodic_stability.png), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md).
- Risorse. [`periodic_stability.png`](assets/periodic_stability.png).
- Equazioni. [`eq-17-1.svg`](assets/eq-17-1.svg).
- Nota di interpretazione. L’invariante deriva da ΔL̇=(C_F/F)Ḟ per F>0 e si conserva anche nei salti. A C costante il ramo ridotto ha w*=−(Dsv+P)/(ε+k). L’equilibrio con C positiva imposta è un riferimento analitico, mentre con dosi periodiche l’oggetto è un’orbita.

### 18 · Identificazione e selezione del riferimento

- Wilding et al. (2021), STEP 1, Fig. 1B, medie on-treatment. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Hall (2024), Methods e Tab. 1. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- Repository. [`identification/fit.py`](../../identification/fit.py), [`identification/objective.py`](../../identification/objective.py), [`identification/config.py`](../../identification/config.py), [`docs/identification_protocol.md`](../../docs/identification_protocol.md), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md).
- Risorse. [`model_candidates.png`](assets/model_candidates.png).
- Nota di interpretazione. Ottimizzazione trust-region reflective, quattro partenze, seed 26009, massimo 70 valutazioni per partenza. Con partizione modificata, PD1/Hill porta l’RMSE a 0,163 pp contro 0,339 di PD1/Emax. Il miglioramento assoluto rimane sotto soglia e la modulazione raggiunge il limite. Il protocollo controlla anche convergenza, rango, condizionamento e coseni.

### 19 · STEP 1 durante il trattamento

- Wilding et al. (2021), STEP 1, Methods e Fig. 1B, p. 994. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Repository. [`results/m12/figures/step1_weight.pdf`](../../results/m12/figures/step1_weight.pdf), [`results/metrics/calibration.json`](../../results/metrics/calibration.json), [`data/processed/step_1.csv`](../../data/processed/step_1.csv), [`data/processed/README.md`](../../data/processed/README.md), [`report/m12/05_risultati.tex`](../../report/m12/05_risultati.tex).
- Risorse. [`step1_weight.png`](assets/step1_weight.png).
- Nota di interpretazione. Residuo = simulato meno osservato in punti percentuali. A 68 settimane ci sono 1059 osservazioni nel braccio semaglutide e 499 nel placebo. Incertezza di digitalizzazione ±0,20 pp. L’analisi primaria treatment policy ha una definizione diversa.

### 20 · STEP 4 tra prosecuzione e sospensione

- Rubino et al. (2021), STEP 4, Methods, Fig. 2C p. 1421 e Tab. 2 p. 1420. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Repository. [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`results/metrics/clinical_validation_residuals.csv`](../../results/metrics/clinical_validation_residuals.csv), [`data/processed/step_4.csv`](../../data/processed/step_4.csv), [`data/processed/README.md`](../../data/processed/README.md), [`delivery/simulator.py`](../../delivery/simulator.py).
- Risorse. [`step4_weight.png`](assets/step4_weight.png).
- Nota di interpretazione. 902 iniziano il run-in, 803 randomizzati: 535 proseguono, 268 passano a placebo. L’RMSE ancorato della sospensione passa da 0,68 a 1,54 pp. Le medie in-trial digitalizzate hanno incertezza indicativa ±0,25 pp, separate dagli endpoint treatment policy.

### 21 · STEP 1 Extension e recupero prolungato

- Wilding et al. (2022), Extension, §§ 2.1–2.4, Fig. 1A e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`data/processed/step_1_extension.csv`](../../data/processed/step_1_extension.csv), [`data/processed/README.md`](../../data/processed/README.md), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md), [`delivery/simulator.py`](../../delivery/simulator.py).
- Risorse. [`extension_weight.png`](assets/extension_weight.png).
- Nota di interpretazione. ExAS n=327, 228 ex semaglutide e 99 ex placebo. L’endpoint in kg usa 197 differenze appaiate ex semaglutide. L’asse grafico resta riferito alla randomizzazione STEP 1 e i marcatori sono digitalizzati (±0,20 pp).

### 22 · Endpoint clinici e residui longitudinali

- Rubino et al. (2021), STEP 4, Fig. 2C e Tab. 2. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, Fig. 1A e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`results/metrics/clinical_validation_residuals.csv`](../../results/metrics/clinical_validation_residuals.csv), [`results/predictions/README.md`](../../results/predictions/README.md), [`report/m12/05_risultati.tex`](../../report/m12/05_risultati.tex).
- Risorse. [`withdrawal_residuals.png`](assets/withdrawal_residuals.png).
- Nota di interpretazione. Gli endpoint STEP 4 sono stime treatment policy dalla Tab. 2. Il risultato Extension è appaiato e non usa un estimand dichiarato. L’RMSE M09 calcola il disallineamento verso le medie osservate ancorate e ha unità pp. M07 è il benchmark congelato prima della digitalizzazione di verifica.

### 23 · Sensibilità, identificabilità e incertezza

- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4, intervalli marginali PK. [Documento](https://www.fda.gov/media/166020/download)
- Wilding et al. (2022), Extension, Tab. S1, differenze appaiate. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Repository. [`analysis/sensitivity.py`](../../analysis/sensitivity.py), [`analysis/identifiability.py`](../../analysis/identifiability.py), [`analysis/uncertainty.py`](../../analysis/uncertainty.py), [`docs/technical_report_m10.md`](../../docs/technical_report_m10.md), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json).
- Risorse. [`sensitivity_detail.png`](assets/sensitivity_detail.png), [`identifiability_detail.png`](assets/identifiability_detail.png), [`uncertainty_detail.png`](assets/uncertainty_detail.png).
- Nota di interpretazione. Variare k₀ del 10% muove l’ottimo della soppressione di circa 111 kcal/giorno. Allargare il solo tetto a guadagno nominale lo sposta di 0,43. Sono ammissibili 256 propagazioni nei due protocolli e due centri. I quantili non hanno un livello di copertura clinica e i driver dipendenti non sono indici Sobol indipendenti.

### 24 · Eventi avversi durante il trattamento

- Wilding et al. (2021), STEP 1, Tab. 3 e Fig. S8. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Wharton et al. (2022), §§ 3.2–3.5, Fig. 1, 2, 4 e Tab. S2. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Newcombe (1998), Metodo 10. [10.1002/(SICI)1097-0258(19980430)17:8<873::AID-SIM779>3.0.CO;2-I](https://doi.org/10.1002/(SICI)1097-0258(19980430)17:8%3C873::AID-SIM779%3E3.0.CO;2-I)
- Repository. [`data/processed/m12_adverse_events.csv`](../../data/processed/m12_adverse_events.csv), [`results/m12/adverse_events.json`](../../results/m12/adverse_events.json), [`results/m12/figures/gi_duration.pdf`](../../results/m12/figures/gi_duration.pdf), [`docs/nausea_assessment.md`](../../docs/nausea_assessment.md), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Risorse. [`step1_events.png`](assets/step1_events.png), [`gi_duration.png`](assets/gi_duration.png).
- Nota di interpretazione. STEP 1 nausea: 62,6 contro 17,6 episodi per 100 anni-persona. Mediana stipsi 35 contro 25 giorni. Finestra on-treatment con dose recente entro 49 giorni secondo Tab. 3. IC puntuale Newcombe metodo 10, senza correzione per molteplicità. Wharton include STEP 1 nel pooling di STEP 1–3.

### 25 · Eventi dopo il passaggio a placebo

- Rubino et al. (2021), STEP 4, Methods, Tab. 3 e nota b. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wharton et al. (2022), § 3.6 e Fig. 2E–H. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Wilding et al. (2022), Extension, § 2.2. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- McGowan et al. (2024), STEP 10, Methods, Results e Tab. 3. [10.1016/S2213-8587(24)00182-7](https://doi.org/10.1016/S2213-8587(24)00182-7)
- Repository. [`data/processed/m12_adverse_events.csv`](../../data/processed/m12_adverse_events.csv), [`results/m12/adverse_events.json`](../../results/m12/adverse_events.json), [`docs/m12_evidence.md`](../../docs/m12_evidence.md), [`report/m12/05_risultati.tex`](../../report/m12/05_risultati.tex).
- Risorse. [`step4_events.png`](assets/step4_events.png).
- Nota di interpretazione. La Tab. 3 riporta la fase randomizzata e una finestra legata al prodotto assegnato. Methods descrive raccolta fino a settimana 75. Lo 0 osservato per pancreatite in entrambi i bracci non stima un rischio nullo. STEP 10 fornisce casi selezionati senza tassi separati per washout e follow-up tardivo.

### 26 · Washout e biomarcatori cardiometabolici

- Wilding et al. (2022), Extension, §§ 2.2, 3.3–3.4 e Tab. 2. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- DailyMed, etichetta Wegovy, § 12.3. [Documento](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ee06186f-2aa3-4990-a760-757579d8f77b)
- Repository. [`results/m12/figures/withdrawal_timeline.pdf`](../../results/m12/figures/withdrawal_timeline.pdf), [`data/processed/m12_extension_markers.csv`](../../data/processed/m12_extension_markers.csv), [`results/metrics/system_analysis.json`](../../results/metrics/system_analysis.json), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Risorse. [`withdrawal_timeline.png`](assets/withdrawal_timeline.png).
- Nota di interpretazione. L’etichetta riporta circa 5–7 settimane di presenza in circolo dopo l’ultima dose SC da 2,4 mg. La fascia in figura è schematica. I biomarcatori sono misure cliniche e non sono uscite del modello. Le numerosità per esito e visita restano nel CSV.

### 27 · Limiti e riproducibilità

- Repository. [`docs/final_audit.md`](../../docs/final_audit.md), [`docs/limitations.md`](../../docs/limitations.md), [`docs/nausea_assessment.md`](../../docs/nausea_assessment.md), [`docs/getting_started.md`](../../docs/getting_started.md), [`report/m12/06_conclusioni.tex`](../../report/m12/06_conclusioni.tex).
- Nota di interpretazione. Le uscite interne sono simulazioni. La riproduzione pubblicata, i test numerici, il fit e la verifica retrospettiva rispondono a domande diverse. Un modulo nausea richiederebbe misure sufficienti a separare i tassi di esordio e risoluzione.

### 28 · Risposte alle quattro domande

- Wilding et al. (2021), STEP 1, Fig. 1B, Tab. 3 e Fig. S8. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Rubino et al. (2021), STEP 4, Fig. 2C, Tab. 2–3. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, Fig. 1A, Tab. 2 e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Wharton et al. (2022), Fig. 1–2. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Repository. [`report/m12/06_conclusioni.tex`](../../report/m12/06_conclusioni.tex), [`docs/final_audit.md`](../../docs/final_audit.md), [`results/metrics/clinical_validation.json`](../../results/metrics/clinical_validation.json), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Nota di interpretazione. Il contributo ingegneristico è l’accoppiamento di calendario, esposizione, apporto a retroazione e metabolismo, con verifica delle proprietà numeriche e confronto fra strutture. Le conclusioni rimangono riferite a scenari e dati di gruppo.

### 29 · Bibliografia scientifica essenziale

- Hall et al. (2011), Webappendix e Fig. 3. [10.1016/S0140-6736(11)60812-X](https://doi.org/10.1016/S0140-6736(11)60812-X)
- Hall e Chow (2011), p. 67. [10.3945/ajcn.111.014399](https://doi.org/10.3945/ajcn.111.014399)
- Hall (2024), Methods, Tab. 1 e Fig. 1G–H. [10.1002/oby.24027](https://doi.org/10.1002/oby.24027)
- FDA, NDA 215256, § 4.1.1, Tab. 4.1.4. [Documento](https://www.fda.gov/media/166020/download)
- Wilding et al. (2021), STEP 1, Fig. 1B, Tab. 3 e Fig. S8. [10.1056/NEJMoa2032183](https://doi.org/10.1056/NEJMoa2032183)
- Rubino et al. (2021), STEP 4, Fig. 2C e Tab. 2–3. [10.1001/jama.2021.3224](https://doi.org/10.1001/jama.2021.3224)
- Wilding et al. (2022), Extension, Fig. 1A, Tab. 2 e Tab. S1. [10.1111/dom.14725](https://doi.org/10.1111/dom.14725)
- Wharton et al. (2022), Fig. 1–2 e Tab. S2. [10.1111/dom.14551](https://doi.org/10.1111/dom.14551)
- Repository. [`report/references.bib`](../../report/references.bib), [`report/references_m12.bib`](../../report/references_m12.bib), [`docs/scientific_references.md`](../../docs/scientific_references.md), [`docs/m12_evidence.md`](../../docs/m12_evidence.md).
- Nota di interpretazione. La bibliografia completa resta nei due file BibTeX del repository. Gli identificatori regolatori senza DOI sono riportati con il localizzatore del documento.

### 30 · Grazie per l’attenzione

- Repository. [`report/m12/01_introduzione.tex`](../../report/m12/01_introduzione.tex), [`report/m12/06_conclusioni.tex`](../../report/m12/06_conclusioni.tex).
- Nota di interpretazione. In discussione conviene tenere distinti meccanismo simulato, accordo quantitativo, condizioni di identificazione e limiti della sorveglianza clinica.

## Derivazione grafica

- Hall, titolazione PK, pannelli del sistema integrato e stabilità periodica riprendono i raster di `results/figures`. Le tre diagnostiche M10 usano direttamente le serie nel JSON archiviato. Il diamante nel grafico d’incertezza indica l’endpoint clinico appaiato dell’Extension riportato in Tab. S1.
- La calibrazione, le durate e la sequenza washout/peso derivano dai PDF M12. I grafici per STEP 4 ed Extension riproducono il simulatore archiviato senza rifit e sovrappongono i marcatori digitalizzati.
- I residui provengono da `clinical_validation_residuals.csv`. Le frequenze derivano da persone con almeno un evento divise per persone del braccio. Le mediane GI provengono dalla Fig. S8 STEP 1.
- I biomarcatori mantengono unità e natura delle medie. I denominatori e le dispersioni rimangono in `m12_extension_markers.csv`.
- I grafici vettoriali ridisegnati e le formule sono disponibili anche come SVG. Le slide usano PNG incorporati per compatibilità. Schemi e tabelle quantitative rimangono elementi editabili in PowerPoint.
