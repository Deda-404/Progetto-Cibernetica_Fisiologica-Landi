# Registro dei parametri

**M13.** La [configurazione nominale](../results/m13/metrics.json) riprende PD0/Emax e la partizione originale di M09, con soppressione stimata al limite di 1600 kcal/giorno. B disattiva l’effetto alla prima dose omessa senza modificare la PK. Le perturbazioni di PK, PD e peso iniziale sono [scenari illustrativi prestabiliti](research_log.md#emendamento-autorizzato-e-protocollo-congelato-prima-delle-simulazioni). Nessun parametro aggiuntivo è stato stimato.

Fonti e DOI nel [registro bibliografico](scientific_references.md). I valori sono pubblicati o derivati, salvo indicazione esplicita di scelta illustrativa.

| Simbolo | Valore, unità | Provenienza e applicazione |
| --- | --- | --- |
| $\rho,\ \varepsilon$ | 9100 kcal/kg, 22 kcal/(kg·giorno) | Hall e Chow, AJCN 2011, p. 67, testo dopo eq. 4. Coefficienti medi per il primo esperimento. |
| $\rho,\ \varepsilon$ | Funzioni di $F_0,\delta$ | Hall et al., Lancet 2011, webappendix p. 4 eq. 12–13. Conversione da kJ a kcal nel codice. |
| $C_{\mathrm{Forbes}}$ | 10,4 kg | Lancet, webappendix p. 4, testo dopo eq. 10. $C$ nella partizione energetica è moltiplicato per $\rho_L/\rho_F$, webappendix p. 2. |
| $\rho_F,\rho_L,\rho_G$ | 39 500, 7600, 17 600 kJ/kg | Lancet, webappendix pp. 1–2, eq. 1 e 3. |
| $\gamma_F,\gamma_L$ | 13, 92 kJ/(kg·giorno) | Lancet, webappendix p. 2, eq. 5. |
| $\eta_F,\eta_L$ | 750, 960 kJ/kg | Lancet, webappendix p. 2, eq. 5. |
| $\beta_{\mathrm{AT}},\beta_{\mathrm{TEF}}$ | 0,14, 0,10 | Lancet, webappendix p. 3, eq. 6–7. |
| $\tau_{\mathrm{AT}}$ | 14 giorni | Lancet, webappendix p. 3, eq. 7. |
| $G_0,\lambda_G$ | 0,5 kg, 2,7 kg acqua/kg glicogeno | Lancet, webappendix p. 1, testo attorno all’eq. 1. |
| $[Na],\xi_{Na},\xi_{CI}$ | 3220 mg/L, 3000 mg/(L·giorno), 4000 mg/giorno | Lancet, webappendix p. 1, eq. 2. Il primo valore è convertito da mg/mL. |
| $d_{\mathrm{ECF}}$ | 1 kg/L | Approssimazione del progetto per convertire variazioni di volume in variazioni di massa. |
| $W_0,H,\Delta EI$ | 105 kg, 1,72 m, −300 kcal/giorno | Scelte illustrative della simulazione lineare. Fase di rimozione al giorno 180, orizzonte 900 giorni. |
| $W_0,F_0,EI_0,PAL$ | 100 kg, 27,2 kg, 12 651 kJ/giorno, 1,5 | Lancet, Fig. 3. $F_0$ deriva dal 27,2% di massa grassa. Si ricava $\delta$ da eq. 8 usando $RMR=EI_0/PAL$. |
| $\Delta EI_1,\Delta EI_2$ | −5014, −1784 kJ/giorno | Lancet, Fig. 3, variazioni mostrate per le fasi 0–180 e 180–365. Si usano le variazioni, che differiscono di 1 kJ/giorno dai valori assoluti arrotondati. |
| $CI/EI,\Delta Na$ | 0,50, 0 mg/giorno | Scelte del progetto per ricostruire le informazioni dietetiche mancanti nella Fig. 3. Nessun fit. |
| $k_{\mathrm{base}}$ | 95 kcal/(kg·giorno) | Hall 2024, Methods, condizione senza intervento. Riportato per sviluppi successivi. |
| $k,P_0,P_{\max},T$ | 49 kcal/(kg·giorno), 610 e 1300 kcal/giorno, 112 giorni | Hall 2024, Results e Tab. 1, partizione energetica di base per semaglutide. $T$ deriva da 16 settimane. |
| $\rho,\ \varepsilon$ | 10 800 kcal/kg, 19 kcal/(kg·giorno) | Hall 2024, Tab. 1, stessa colonna. $\rho$ convertita da 10,8 kcal/g. |
| $W_0,PAL$ | 105,4 kg, 1,65 | Peso medio del braccio semaglutide di STEP 1, Tab. 1, e PAL medio assunto da Hall 2024, Methods. |
| $F_0,\delta,EI_0$ | 45,39 kg, 7,81 kcal/(kg·giorno), 2802 kcal/giorno | Ricostruiti invertendo le eq. 12–13 e usando eq. 8 del Lancet con $\rho,\varepsilon$ tabulati da Hall 2024. Stime di ricostruzione basate su valori arrotondati. |
| $CI/EI,\Delta Na$ | 0,50, 0 mg/giorno | Ipotesi di ricostruzione per Fig. 1G–H. La sensibilità usa $CI=CI_0$ come alternativa a $CI/EI$ costante. |
| $k,P_0,P_{\max},T$ modificati | 31 kcal/(kg·giorno), 535 e 1040 kcal/giorno, 112 giorni | Hall 2024, Results e Tab. 1, partizione modificata. |
| $\rho_{\mathrm{mod}},\varepsilon_{\mathrm{mod}}$ | 8800 kcal/kg, 24 kcal/(kg·giorno) | Hall 2024, Tab. 1, partizione modificata. |
| $C_{\mathrm{Forbes,mod}}/C_{\mathrm{Forbes}}$ | 2,756 nel caso ricostruito, 3 nel controllo nominale | Il primo valore deriva dall’inversione dell’eq. 12 del Lancet sulle due densità riportate da Hall 2024 a $F_0$ fisso. Hall descrive una variazione di circa tre volte. Il coefficiente esatto della simulazione dell’autore rimane ignoto. |
| $\Delta\rho,\Delta\varepsilon$ | ±50 kcal/kg, ±0,5 kcal/(kg·giorno) | Griglia di sensibilità ricavata da metà dell’ultima cifra mostrata in Tab. 1. Ipotesi di arrotondamento convenzionale, senza stima statistica. |
| $W_{0,\mathrm{DXA}}$ | 98,3 kg | STEP 1, Supplementary Appendix, Tab. S1, sottogruppo DXA del braccio semaglutide. Usato solo nella verifica fra pannelli come peso di riferimento alternativo. |

Nella Tab. 1 del PDF locale di Hall 2024 l’intestazione delle due colonne riporta 2,5 mg, mentre Methods/Results e Fig. 1G–H descrivono 2,4 mg. I coefficienti delle due colonne appartengono al modello fenomenologico con $P(t)$ espresso in kcal/giorno. Gli eventi in mg del sottosistema PK derivano dal protocollo STEP 4.

## Farmacocinetica

La [revisione FDA, riferimento 5098541, §4.1.1, Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=) stima congiuntamente su STEP 1 e STEP TEENS i parametri di un modello a compartimento sistemico unico. Il profilo tipico fissa le covariate al riferimento del modello di popolazione (100 kg, donna, non ispanica, normoglicemica). Gli intervalli riportano l’incertezza dei parametri stimati nella fonte.

| Simbolo | Valore | Provenienza |
| --- | --- | --- |
| $k_a$ | 0,0331 h⁻¹ (IC 95% 0,023–0,043) = 0,7944 giorno⁻¹ | FDA Tab. 4.1.4, tasso di assorbimento sottocutaneo. |
| $CL_{\mathrm{app}}$ | 0,0457 L/h (0,045–0,047) = 1,0968 L/giorno | FDA Tab. 4.1.4, clearance apparente. |
| $V_{\mathrm{app}}$ | 10,6 L (10–11,2) | FDA Tab. 4.1.4, volume centrale apparente. |
| $k_e$ | 0,10347 giorno⁻¹ | Derivato come rapporto fra clearance e volume apparenti. |
| $M$ | 4113,6 g/mol | FDA §4.1.1, nota alla Fig. 4.1.6. Conversione $C_{\mathrm{nmol/L}}=10^6 C_{\mathrm{mg/L}}/M$. |
| $D_j,\Delta t$ | 0,25 → 0,5 → 1,0 → 1,7 → 2,4 mg, ogni 7 giorni | [STEP 4, Methods ed eFig. 1](https://doi.org/10.1001/jama.2021.3224). Quattro dosi per livello prima di 2,4 mg. La randomizzazione segue 20 settimane di run-in. |

Come confronto esterno, la [monografia canadese, §10.3 Tab. 7](https://pdf.hres.ca/dpd_pm/00075043.PDF) riporta 155 h di emivita, 119 nmol/L di picco allo stato stazionario e AUC di 14 698 nmol·h/L in 168 h. Sono dati riassuntivi di una coorte separata, trascritti in [data/processed](../data/processed/README.md). I guadagni e le magnitudini di Hall 2024 restano fit fenomenologici distinti dai parametri PK.

## Farmacodinamica e integrazione

| Simbolo | Valore e unità | Provenienza e ruolo |
| --- | --- | --- |
| $C_{\mathrm{ref}}$ | 75,99 nmol/L | Derivato come media periodica $D/(7\,CL_{\mathrm{app}})$ per lo schema nominale a 2,4 mg, convertito in nmol/L. |
| $EC_{50}/C_{\mathrm{ref}}$ | 0,75, pari a circa 56,99 nmol/L | Scelta esplorativa per confrontare forme con la stessa risposta al riferimento. Nessuna stima clinica di EC50 per il blocco dell’appetito. |
| $n$ | 1 oppure 2 | $n=1$ definisce Emax normalizzato. $n=2$ è una scelta esplorativa per un confronto con curva di Hill più ripida. |
| $P_{\mathrm{ref}}$ | 1300 kcal/giorno | Ancora illustrativa dalla scala di $P_{\max}$ di Hall 2024, Tab. 1, per la partizione originale. La scelta attribuisce al ramo dipendente da $C$ la scala dell’intervento complessivo e assume $D_{\mathrm{sv}}=0$. |
| $k_0,\,\Delta k_{\mathrm{ref}}$ | 95 e 0 o 46 kcal/(kg·giorno) | $k_0$ da Hall 2024, Methods. PD0 pone $\Delta k_{\mathrm{ref}}=0$. PD1 impone $k(C_{\mathrm{ref}})=49$ come confronto fenomenologico con Tab. 1. Questo ancoraggio non stima una risposta farmacodinamica. |
| $P_\infty,\,\Delta k_\infty$ | Emax/PD1: 2275 e 80,5. Hill/PD1: 2031,25 e 71,875 | Quantità derivate dividendo le ampiezze al riferimento per $E(C_{\mathrm{ref}})$. Unità di $P_{\mathrm{ref}}$ e $k_0$. Con PD0 la riduzione del guadagno è zero per entrambe le forme. |
| $D_{\mathrm{sv}},P_{\mathrm{ref}}$ nell’alternativa | 500 e 800 kcal/giorno | 500 è l’obiettivo di counseling in STEP 1/4, Methods. L’uso costante è ipotetico e 800 è il complemento a 1300 per evitare il doppio conteggio al riferimento. |
| $C_{\mathrm{Forbes}}$ nel ramo modificato | $2.756\times10.4$ kg | Moltiplicatore derivato in M03. Parametro anatomico di scenario costante nel tempo. Nel confronto integrato la PD rimane identica alla partizione originale. |

$EC_{50}$, $n$ e le ampiezze PD restano da identificare o vincolare con dati adeguati. L’ancoraggio al riferimento permette il confronto fra strutture a parità di soppressione, anche quando cambia l’asintoto. Il riferimento medio della PK serve alla scala dei parametri e la simulazione valuta $E$ sulla concentrazione istantanea.

## Inizializzazione e ingressi M07

| Quantità | Valore | Origine e ruolo |
| --- | --- | --- |
| $W_0$ STEP 4 | 107,2 kg | Pubblicato. Media congiunta di partenza dei partecipanti poi randomizzati, Tab. 1 p. 1418. Usata per un run-in comune ai due bracci. [STEP 4](https://doi.org/10.1001/jama.2021.3224) |
| $W_0$ Extension | 105,6 kg | Pubblicato. Media basale ex semaglutide ExAS, Tab. 1 p. 1555. [STEP 1 Extension](https://doi.org/10.1111/dom.14725) |
| Confini di fase | 20–68 e 68–120 settimane | Pubblicati. Randomizzazione STEP 4 e avvio della fase senza trattamento nell’Extension. [STEP 4, Methods](https://doi.org/10.1001/jama.2021.3224) · [STEP 1 Extension, §2.1](https://doi.org/10.1111/dom.14725) |
| $D_{\mathrm{sv}}$ | 500 kcal/giorno fino al termine del supporto strutturato, poi 0 | Obiettivo di counseling pubblicato e forma temporale scelta per simulazione. Il modello mantiene fisso il livello di attività di base 1,65, da Hall 2024, Methods. $EI_0$ viene derivato per ciascun peso basale con gli altri coefficienti del modello congelati. [STEP 4, Procedures](https://doi.org/10.1001/jama.2021.3224) · [Extension, §2.1](https://doi.org/10.1111/dom.14725) · [Hall 2024](https://doi.org/10.1002/oby.24027) |

Le varianti di partizione mantengono le stesse ampiezze PD, anche se Hall 2024 riporta nella Tab. 1 un fit diverso quando cambia la partizione. Nel benchmark questo consente di misurare la sensibilità al solo coefficiente di Forbes.

## Stima M09 su STEP 1

| Quantità | Iniziale nominale | PD0/Emax originale scelto | Categoria |
| --- | ---: | ---: | --- |
| $D_{sv}$ (kcal/giorno) | 250 | 412,17 | Stimato dal peso dei due bracci. Limite 500 dall’obiettivo del protocollo, [STEP 1, Methods p. 991](https://doi.org/10.1056/NEJMoa2032183). |
| $P_{ref}$ (kcal/giorno) | 800 | 1600,00 | Stimato al limite superiore di progetto. La scala iniziale deriva dall’allocazione M07 della scala fenomenologica, [Hall 2024, Tab. 1](https://doi.org/10.1002/oby.24027). |
| $k_0$ (kcal/kg/giorno) | 95 | 95 | Valore di riferimento fissato da [Hall 2024, Methods](https://doi.org/10.1002/oby.24027). |
| $\Delta k_{ref}$ (kcal/kg/giorno) | 0 in PD0, 46 in PD1 | 0 | Fissato in PD0. Stimato tramite $\eta=\Delta k_\infty/k_0$ in PD1, con limite 0,95. |
| $EC_{50}$ (nmol/L), $n$ | 56,99; 1 | 56,99; 1 | Scelte di forma e scala M07 fissate in Emax. $n$ libero solo nel candidato Hill con partizione modificata. |

La [tabella di stima](technical_report_m08_m09.md#stima-e-scelta-del-modello) riporta anche le alternative con entrambe le partizioni. Il [registro dei tentativi](../results/metrics/calibration.json) conserva valori non arrotondati, limiti attivi e tolleranze. Nessuna nuova stima clinica dei parametri PK o di composizione corporea.

## Intervalli e scale M10

M10 carica le configurazioni senza arrotondamento dagli archivi verificati. Le scale di differenziazione del deficit e della soppressione sono 500 e 1600 kcal/giorno, quella di $\eta$ è 1, quella di $EC_{50}$ è $C_{ref}$, quella di $n$ è 1. Per Forbes, PK, $k_0$ e attività si usa il valore nominale come scala. I livelli 1400, 1600, 1800 e 2000 kcal/giorno di tetto per $P_{ref}$ sono scenari M10, sottoposti allo screening energetico del [protocollo](system_analysis_protocol.md). Gli estremi PK per Sobol sono gli intervalli marginali pubblicati dalla FDA. Il disegno li percorre con dipendenze esplicite scelte per l’esperimento. Per le altre quantità sono usati intervalli di scenario e condizioni iniziali illustrative. [FDA, §4.1.1 Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=)
