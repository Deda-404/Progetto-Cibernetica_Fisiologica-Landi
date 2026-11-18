# Modello matematico

Il codice usa giorno, kg e kcal. Le energie originali del Lancet sono convertite con $1\ \mathrm{kcal}=4.184\ \mathrm{kJ}$. Simboli e riferimenti bibliografici sono nel [registro dei parametri](parameter_registry.md).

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

La ripartizione usa $p=C/(C+F)$ con $C=(10.4\ \mathrm{kg})\rho_L/\rho_F$. Definiti $s=p\eta_L/\rho_L+(1-p)\eta_F/\rho_F$ e $EE_b=EI_0+\gamma_F(F-F_0)+\gamma_L\Delta L+\delta(W-W_0)+\beta_{TEF}(EI-EI_0)+AT$, si ottiene

$$
EE=\frac{EE_b+s(EI-J_G)}{1+s},\qquad
J_T=EI-EE-J_G,\qquad
\dot F=(1-p)J_T/\rho_F,\qquad
\Delta\dot L=pJ_T/\rho_L .
$$

$s$ è adimensionale e $EE_b, EE, J_T$ sono in kcal/giorno. Sottrarre le quantità a riposo permette di eliminare la costante $K$ dell’appendice imponendo $EE(0)=EI_0$. Le uscite includono $W$, $F$, la massa priva di grasso $W-F$ e $EE$. Il valore $W-F$ include ECF e glicogeno con acqua associata ed è distinto dal compartimento tissutale $L$. Il bilancio verificato è $\rho_F\dot F+\rho_L\Delta\dot L+\rho_G\dot G=EI-EE$.

## Feedback dell’appetito

Nel modello fenomenologico di Hall (2024), $u=-P(t)-k x$. Quando il peso scende, il contributo $-kx$ è positivo e attenua la riduzione iniziale dell’apporto. $P$ è in kcal/giorno e $k$ in kcal/kg/giorno. La rampa sale da $P_0$ a $P_{\max}$ in $T$ giorni, poi rimane costante. Per la forma ridotta si ricava

$$
\rho \dot x=-P(t)-(\varepsilon+k)x,\qquad
x^*=-P_{\max}/(\varepsilon+k),\qquad
\tau=\rho/(\varepsilon+k).
$$

La forma ridotta riproduce il caso della Tab. 1. Nella ricostruzione non lineare $EI=EI_0-P(t)-k(W-W_0)$ alimenta le eq. 1–9 di Hall 2011 con una quota di carboidrati costante. Per inizializzare il modello si invertono le eq. 12–13 a partire da $\rho,\varepsilon$ arrotondati. Si ricavano $\alpha$ e $\delta$, poi $F_0=10.4\ \mathrm{kg}/\alpha$ ed $EI_0$ usando il PAL e l’eq. 8. Le future mappe concentrazione–effetto dovranno essere confrontate con questa parametrizzazione.
