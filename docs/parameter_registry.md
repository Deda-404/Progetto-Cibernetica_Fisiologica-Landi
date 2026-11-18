# Registro dei parametri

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
| $CI/EI,\Delta Na$ | 0,50, 0 mg/giorno | Ipotesi di ricostruzione per Fig. 1G. I dati disponibili non specificano questi ingressi. |

Nella Tab. 1 del PDF locale di Hall 2024 l’intestazione delle due colonne riporta 2,5 mg, mentre Methods/Results e Fig. 1G–H descrivono 2,4 mg. La simulazione usa i coefficienti della colonna con partizione di base. Il profilo $P(t)$ è espresso in kcal/giorno; la futura sequenza di somministrazioni sarà presa dai protocolli clinici.

I parametri PK e PD verranno registrati con popolazione di riferimento, convenzione di biodisponibilità e incertezza. I guadagni e le magnitudini di Hall 2024 sono fit fenomenologici e richiedono un’ipotesi di collegamento all’esposizione.
