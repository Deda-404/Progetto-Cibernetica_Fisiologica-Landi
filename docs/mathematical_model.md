# Modello matematico

Il modello metabolico usa giorno, kg e kcal. La farmacocinetica usa giorno, mg e L. Le energie originali del Lancet sono convertite con $1\ \mathrm{kcal}=4.184\ \mathrm{kJ}$. Simboli e riferimenti bibliografici sono nel [registro dei parametri](parameter_registry.md).

## Bilancio linearizzato

Lo stato è $x=W-W_0$ in kg. L’ingresso $u=\Delta EI$ è la variazione di apporto dalla condizione di mantenimento, in kcal/giorno. Le uscite sono $W=W_0+x$ e $BMI=W/H^2$, con altezza $H$ costante in metri. All’inizio $x=0$.

$$
\rho\dot x = u - \varepsilon x,\qquad
x^*=u/\varepsilon,\qquad
\tau=\rho/\varepsilon .
$$

I termini del bilancio ridotto hanno unità kcal/giorno. $\varepsilon x$ è il termine efficace associato alla variazione di peso. Il dispendio fisico totale è un’uscita del modello non lineare. Il polo $-1/\tau$ è negativo per i parametri positivi della fonte.

Per un ingresso costante a partire da $t_a$, $x(t)=x^*+[x(t_a)-x^*]\exp[-(t-t_a)/\tau]$. Il solver riparte a ogni gradino dell’ingresso, mantenendo continuo lo stato. Il modello lineare nasce dopo il rilassamento di glicogeno, ECF e termogenesi e con una pendenza locale di partizione $\alpha=10.4\ \mathrm{kg}/F_0$ (Lancet, webappendix, eq. 10–15). Per l’esperimento illustrativo si usano invece i coefficienti medi riportati in AJCN, p. 67.

## Bilancio non lineare

Si segue l’appendice del Lancet, eq. 1–9. Il vettore $z=(F,\Delta L,G,\Delta ECF,AT)$ comprende massa grassa, variazione di tessuto magro, glicogeno, variazione di volume extracellulare e termogenesi adattativa. Le unità sono rispettivamente kg, kg, kg, L, kcal/giorno. Lo stato iniziale è $(F_0,0,G_0,0,0)$. L’ingresso è $(EI,CI,\Delta Na)$ in kcal/giorno, kcal/giorno e mg/giorno. Il parametro di attività $\delta$ ha unità kcal/kg/giorno e rimane costante nelle simulazioni attuali.

$$
\begin{aligned}
W &= W_0+(F-F_0)+\Delta L+(1+\lambda_G)(G-G_0)+d_{ECF}\Delta ECF,\\
J_G &= CI-CI_0(G/G_0)^2,\qquad \dot G=J_G/\rho_G,\\
\Delta\dot{ECF} &= \big[\Delta Na-\xi_{Na}\Delta ECF-\xi_{CI}(1-CI/CI_0)\big]/[Na],\\
\dot{AT} &= \big[\beta_{AT}(EI-EI_0)-AT\big]/\tau_{AT}.
\end{aligned}
$$

Qui $d_{ECF}=1$ kg/L approssima la densità del fluido e $\lambda_G$ descrive la massa d’acqua legata al glicogeno. $J_G$ è in kcal/giorno. I tre termini del numeratore di $\Delta\dot{ECF}$ sono in mg/giorno e il denominatore è in mg/L. $\dot{AT}$ è in kcal/giorno².

La ripartizione usa $p=C/(C+F)$ con $C=C_{\mathrm{Forbes}}\rho_L/\rho_F$ e $C_{\mathrm{Forbes}}=10.4\ \mathrm{kg}$ nella formulazione originale. Definiti $s=p\eta_L/\rho_L+(1-p)\eta_F/\rho_F$ e $EE_b=EI_0+\gamma_F(F-F_0)+\gamma_L\Delta L+\delta(W-W_0)+\beta_{TEF}(EI-EI_0)+AT$, si ottiene

$$
EE=\frac{EE_b+s(EI-J_G)}{1+s},\qquad
J_T=EI-EE-J_G,\qquad
\dot F=(1-p)J_T/\rho_F,\qquad
\Delta\dot L=pJ_T/\rho_L .
$$

$s$ è adimensionale e $EE_b, EE, J_T$ sono in kcal/giorno. Sottrarre le quantità di riferimento permette di eliminare la costante $K$ dell’appendice imponendo $EE_0=EI_0$ all’equilibrio, prima dell’intervento. Le uscite includono $W$, $F$, la massa priva di grasso $W-F$ e $EE$. Il valore $W-F$ include ECF e glicogeno con acqua associata ed è distinto dal compartimento tissutale $L$. Il bilancio verificato è $\rho_F\dot F+\rho_L\Delta\dot L+\rho_G\dot G=EI-EE$.

## Feedback dell’appetito

Nel modello fenomenologico di Hall (2024), $u=-P(t)-k x$. Quando il peso scende, il contributo $-kx$ è positivo e attenua la riduzione iniziale dell’apporto. $P$ è in kcal/giorno e $k$ in kcal/kg/giorno. La rampa sale da $P_0$ a $P_{\max}$ in $T$ giorni, poi rimane costante. Per la forma ridotta si ricava

$$
\rho \dot x=-P(t)-(\varepsilon+k)x,\qquad
x^*=-P_{\max}/(\varepsilon+k),\qquad
\tau=\rho/(\varepsilon+k).
$$

Nella ricostruzione non lineare $EI=EI_0-P(t)-k(W-W_0)$ alimenta le eq. 1–9 di Hall 2011. Si ricavano $\alpha=C_{\mathrm{Forbes}}/F_0$ e $\delta$ invertendo le eq. 12–13 sui coefficienti originali arrotondati, quindi $F_0$ ed $EI_0$ usando il PAL e l’eq. 8. La quota energetica dei carboidrati è costante al 50% e il sodio resta al livello basale. Il confronto con l’ipotesi $CI=CI_0$ misura la sensibilità agli ingressi dietetici.

Per la parametrizzazione modificata si conservano gli stati basali e l’attività. Si moltiplica $C_{\mathrm{Forbes}}$ per $\alpha(\rho_{\mathrm{mod}})/\alpha(\rho_{\mathrm{orig}})=2.756$ usando le due densità della Tab. 1. La pendenza maggiore aumenta la quota di tessuto magro coinvolta a parità di variazione di grasso. Il valore risultante di $\varepsilon$ è 23,99 kcal/(kg·giorno), coerente con il 24 tabulato. Si usano anche i nuovi $P_0$, $P_{\max}$ e $k$ pubblicati. Due confronti di sensibilità isolano il cambio di $C_{\mathrm{Forbes}}$ con il feedback originale e sostituiscono il moltiplicatore inferito con il valore nominale 3. [Hall 2024, Results e Tab. 1](https://doi.org/10.1002/oby.24027).

## Farmacocinetica sottocutanea

Il modello isolato comprende un deposito e un compartimento sistemico, entrambi con cinetica di primo ordine. Il vettore di stato è $(A_d,A_c^*)$, in mg equivalenti di dose. $A_d$ rappresenta la quantità nel deposito e $A_c^*=A_c/F_{\mathrm{bio}}$ la quantità sistemica normalizzata per la biodisponibilità. Con volume e clearance apparenti, $V_{\mathrm{app}}=V/F_{\mathrm{bio}}$ e $CL_{\mathrm{app}}=CL/F_{\mathrm{bio}}$, si ottiene

$$
\begin{aligned}
\dot A_d &=-k_a A_d,\\
\dot A_c^* &= k_a A_d-k_e A_c^*,\qquad
k_e = CL_{\mathrm{app}}/V_{\mathrm{app}},\\
C_p&=A_c^*/V_{\mathrm{app}}.
\end{aligned}
$$

$k_a$ e $k_e$ sono in giorno⁻¹, $CL_{\mathrm{app}}$ in L/giorno, $V_{\mathrm{app}}$ in L e $C_p$ in mg/L. Gli stati sono nulli prima della prima dose. Al tempo $t_j$ la dose sottocutanea $D_j$ produce $A_d(t_j^+)=A_d(t_j^-)+D_j$ e $A_c^*(t_j^+)=A_c^*(t_j^-)$. Il solver riparte a ogni somministrazione e restituisce il valore del deposito subito dopo l’evento se il tempo è campionato. La concentrazione è continua. La sospensione si ottiene omettendo gli eventi successivi. L’assorbimento del deposito residuo continua. [Revisione FDA, §4.1.1 e Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=).

### Verifica analitica

Per una singola dose $D$ al tempo zero, $A_d(t)=D e^{-k_a t}$. La quantità centrale è

$$
A_c^*(t) =
\begin{cases}
\dfrac{D k_a}{k_a-k_e}\left(e^{-k_e t}-e^{-k_a t}\right), & k_a\ne k_e,\\[5pt]
D k_a t e^{-k_a t}, & k_a=k_e .
\end{cases}
$$

Si sommano le risposte traslate per verificare una sequenza di dosi con un calcolo indipendente dal solver. Tra eventi, $d(A_d+A_c^*)/dt=-CL_{\mathrm{app}}C_p$. Integrando fino all’eliminazione si ricava $\mathrm{AUC}_{0,\infty}=D/CL_{\mathrm{app}}$. Allo stato periodico con intervallo $\Delta t$ fra dosi uguali, il saldo per intervallo dà $\overline{C}_{ss}=D/(CL_{\mathrm{app}}\Delta t)$. I poli sono $-k_a$ e $-k_e$. Con i valori di riferimento, $k_a>k_e$ e la fase terminale ha emivita $\ln 2/k_e$.

### Esperimento di prosecuzione e sospensione

Lo schema nominale di STEP 4 è simulato per 68 settimane. Dopo 20 settimane comuni, la prosecuzione mantiene gli eventi settimanali e la sospensione omette il primo evento al giorno 140. L’ultima dose del ramo sospensione avviene al giorno 133. I grafici mostrano le prime 32 settimane e un dettaglio semilogaritmico dell’eliminazione. L’uscita alimenterà la farmacodinamica in una fase successiva. [Rubino et al., STEP 4, Methods e Supplement 1](https://doi.org/10.1001/jama.2021.3224).
