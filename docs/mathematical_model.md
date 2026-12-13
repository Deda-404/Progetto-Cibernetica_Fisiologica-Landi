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

Lo schema nominale di STEP 4 è simulato per 68 settimane. Dopo 20 settimane comuni, la prosecuzione mantiene gli eventi settimanali e la sospensione omette il primo evento al giorno 140. L’ultima dose del ramo sospensione avviene al giorno 133. I grafici PK isolati mostrano le prime 32 settimane e un dettaglio semilogaritmico dell’eliminazione. [Rubino et al., STEP 4, Methods e Supplement 1](https://doi.org/10.1001/jama.2021.3224).

## Farmacodinamica e configurazioni

Si valuta la concentrazione istantanea $C$ in nmol/L. La curva Emax normalizzata è $E=C/(EC_{50}+C)$, caso $n=1$ della famiglia di Hill $E=C^n/(EC_{50}^n+C^n)$, con $EC_{50}>0$ in nmol/L e $n>0$ adimensionale. Il calcolo usa la logistica di $n(\log C-\log EC_{50})$ per $C>0$ ed estende il valore esatto $E=0$ all’origine.

Si definisce $C_{\mathrm{ref}}$ come la media periodica della PK di M04 nello schema nominale di mantenimento. Detto $E_{\mathrm{ref}}=E(C_{\mathrm{ref}})$, le due ipotesi del progetto sono

$$
P(C)=P_{\mathrm{ref}}\frac{E(C)}{E_{\mathrm{ref}}},
\qquad
k(C)=k_0-\Delta k_{\mathrm{ref}}\frac{E(C)}{E_{\mathrm{ref}}}.
$$

$P_{\mathrm{ref}}$ è in kcal/giorno. $k_0$ e $\Delta k_{\mathrm{ref}}$ sono in kcal/(kg·giorno). L’asintoto della soppressione è $P_\infty=P_{\mathrm{ref}}/E_{\mathrm{ref}}$. Il codice richiede $0\le\Delta k_{\mathrm{ref}}/E_{\mathrm{ref}}\le k_0$, così il guadagno resta non negativo a ogni esposizione. Per $C=0$ si ottengono $P=0$ e $k=k_0$. La saturazione di $P$ e $k$ segue quella di $E$.

**PD0** fissa $\Delta k_{\mathrm{ref}}=0$. **PD1** esplora una riduzione del guadagno con $\Delta k_{\mathrm{ref}}>0$. Entrambe sono confrontate con $n=1$ e $n=2$. **PD2** prevederebbe un compartimento con $\dot C_e=k_{e0}(C-C_e)$. Lo stato non entra nelle simulazioni perché le fonti non isolano un ritardo dell’appetito rispetto alla concentrazione. L’accumulo del farmaco e la dinamica del peso introducono già ritardi osservabili. I coefficienti di Hall scalano un confronto teorico con l’intervento complessivo alla dose studiata. La scelta di $EC_{50}$, $n$ e della dipendenza di $k$ dalla concentrazione è esplorativa. [Hall 2024](https://doi.org/10.1002/oby.24027), [Strathe et al. 2023, §2.3](https://doi.org/10.1111/dom.15211).

## Sistema ibrido in anello chiuso

[Schema a blocchi in SVG](block_diagrams/integrated_model.svg)

~~~mermaid
flowchart LR
    D["Dosi discrete (tⱼ, Dⱼ)"] --> PK["Deposito e compartimento centrale"]
    PK -->|Concentrazione plasmatica| PD["Emax / Hill"]
    PD -->|Soppressione P e guadagno k| EI["Apporto energetico"]
    SV["Deficit esterno dello stile di vita"] --> EI
    EI --> H["Hall lineare o non lineare"]
    H -->|Variazione del peso| EI
    H --> OUT["Peso e, nel ramo non lineare, composizione e dispendio"]
~~~

- **Stato.** $(A_d,A_c^*,x)$ nel ramo lineare, con $x=W-W_0$. Nel ramo non lineare è $(A_d,A_c^*,F,\Delta L,G,\Delta ECF,AT)$.
- **Ingressi.** Sequenza degli eventi $(t_j,D_j)$ e deficit esogeno $D_{\mathrm{sv}}$ in kcal/giorno. Nelle simulazioni $D_{\mathrm{sv}}$ è costante e parte al tempo zero. Il ramo non lineare usa una quota costante di carboidrati e variazione di sodio nulla.
- **Uscite.** $C,E,P,k,\Delta EI,W$ in entrambi i rami. Apporto totale, dispendio, massa grassa e massa priva di grasso richiedono gli stati del ramo non lineare.
- **Parametri.** $k_a,CL_{\mathrm{app}},V_{\mathrm{app}}$ per la PK. $C_{\mathrm{ref}},EC_{50},n,P_{\mathrm{ref}},k_0,\Delta k_{\mathrm{ref}}$ per la PD. $\rho,\varepsilon,W_0$ o la baseline e i coefficienti di Hall per il metabolismo. Il coefficiente di Forbes viene cambiato fra simulazioni, a PD invariata.
- **Condizioni iniziali ed eventi.** Si parte dall’equilibrio metabolico senza farmaco né deficit esterno, con PK nulla. Un evento somma $D_j$ ad $A_d$. Il centrale, la concentrazione, l’effetto e gli stati metabolici sono continui. Il codice condivide il gestore degli eventi con M04.

Nel ramo lineare

$$
\rho\dot x=-D_{\mathrm{sv}}-P(C)-[\varepsilon+k(C)]x.
$$

Nel ramo non lineare $EI=EI_0-D_{\mathrm{sv}}-P(C)-k(C)(W-W_0)$ alimenta le eq. 1–9 di Hall. Lo scenario principale assegna tutta la scala fenomenologica di Hall al ramo dipendente da $C$ e pone $D_{\mathrm{sv}}=0$. L’alternativa alloca 500 kcal/giorno alla dieta e 800 kcal/giorno a $P_{\mathrm{ref}}$, conservando 1300 kcal/giorno complessivi al riferimento. Il valore 500 è l’obiettivo di counseling del protocollo STEP. Il deficit perpetuo è un’ipotesi. [STEP 1, Methods](https://doi.org/10.1056/NEJMoa2032183), [STEP 4, Methods](https://doi.org/10.1001/jama.2021.3224).

### Equilibri e somministrazioni periodiche

Con $C$ fissata esternamente e $D_{\mathrm{sv}}$ costante, il ramo ridotto ha equilibrio $x^*=-(D_{\mathrm{sv}}+P(C))/(\varepsilon+k(C))$ e polo $\lambda=-(\varepsilon+k(C))/\rho<0$. La soluzione è $x(t)=x^*+[x(0)-x^*]e^{\lambda t}$. Senza dose e deficit si ritrova il basale $x^*=0$. Nel ramo non lineare, un equilibrio richiede $EI=EE$, $AT=\beta_{AT}(EI-EI_0)$, $G=G_0\sqrt{CI/CI_0}$ e $\Delta ECF=[\Delta Na-\xi_{CI}(1-CI/CI_0)]/\xi_{Na}$. La partizione lega $F$ e $\Delta L$ mediante $\Delta L=C_{\mathrm{Forbes}}\log(F/F_0)$ lungo la traiettoria inizializzata al basale. L’equilibrio basale è verificato numericamente anche per la partizione modificata.

Con dosi settimanali, la PK converge a un profilo periodico e il ramo lineare è forzato da coefficienti periodici. Nella mappa settimanale dello stato di peso, a PK fissata nel suo regime periodico, il moltiplicatore delle perturbazioni è $\exp[-\int_0^7(\varepsilon+k(C(s)))/\rho\,ds]$, compreso fra zero e uno. L’equilibrio con $C=C_{\mathrm{ref}}$ è un riferimento analitico. La media settimanale di un effetto saturante dipende dall’intero profilo di concentrazione.

## Sospensione e recupero ponderale

La transizione avviene alla prima dose programmata dopo la fase iniziale, a settimana 20 in STEP 4 o 68 nell’Extension. Le settimane valgono sette giorni. Si trasferisce lo stato integrato completo di deposito, compartimento centrale, massa grassa, tessuto magro, glicogeno, fluidi e termogenesi adattativa. Proseguendo, la somministrazione all’inizio della fase agisce solo sul deposito. Dopo sospensione la PK segue il sistema omogeneo con gli stessi tassi e condizioni iniziali non nulle. PD1 collega il ripristino del guadagno alla caduta della stessa concentrazione che modula la soppressione dell’apporto. Con PD0 il guadagno resta fisso. [STEP 4, Methods ed eFig. 1](https://doi.org/10.1001/jama.2021.3224) · [STEP 1 Extension, §§2.1–2.3](https://doi.org/10.1111/dom.14725).

Nella configurazione M07, $D_{\mathrm{sv}}=500$ kcal/giorno durante la fase iniziale e in entrambi i bracci STEP 4 dopo la randomizzazione. Per S07-C l’azzeramento di questo ingresso produce un salto di +500 kcal/giorno nell’apporto a settimana 68 con stati e concentrazione continui. È una rappresentazione prescrittiva della cessazione del supporto strutturato. L’apporto compensatorio modellato resta $-k(C)(W-W_0)$ e la termogenesi adattativa evolve in base alle stesse equazioni di Hall/Lancet. L’esposizione, l’apporto e la composizione dopo sospensione sono uscite del modello. [STEP 4, Procedures](https://doi.org/10.1001/jama.2021.3224) · [STEP 1 Extension, Trial design](https://doi.org/10.1111/dom.14725) · [Hall 2011, Webappendix eq. 1–9](https://doi.org/10.1016/S0140-6736(11)60812-X).

Sia $W_s$ il peso al cambio di fase e $W_f$ quello all’ultima visita. Si calcolano $\Delta W=W_f-W_s$ in kg, $100\Delta W/W_0$ in punti percentuali del basale, $100\Delta W/W_s$ in percentuale dal cambio di fase e $100\Delta W/(W_0-W_s)$ come percentuale della perdita recuperata quando $W_s<W_0$. Valori negativi indicano ulteriore perdita. La velocità media è $\Delta W$ divisa per le settimane di fase. Il tempo di metà recupero è il primo attraversamento di $W_s+(W_0-W_s)/2$, interpolato tra campioni. Per le medie osservate viene interpolato tra le visite e descrive esclusivamente la curva di gruppo.

Il residuo nativo alla visita $i$ è la variazione percentuale simulata dal basale meno la corrispondente media osservata. Il residuo del cambiamento dopo il passaggio di fase sottrae a quel residuo il valore al passaggio. Queste due serie sono in punti percentuali del peso a settimana 0. L’RMSE e il MAE danno uguale peso alle visite post-passaggio disponibili e non includono la visita di riferimento. Gli esiti tabulati in percentuale rispetto a $W_s$ o in kg sono confronti separati. [Registro di acquisizione](../data/processed/README.md).

## Identificazione sui due bracci STEP 1

Posto $h(C)=C^n/(EC_{50}^n+C^n)$, si usa la riparametrizzazione $P(C)=P_{ref}h(C)/h(C_{ref})$ e $k(C)=k_0[1-\eta h(C)]$. In PD0, $\eta=0$. In PD1 il limite $0\le\eta\le0{,}95$ implica $k(C)\ge0{,}05 k_0$ per ogni $C\ge0$. Il guadagno decrementa al riferimento di $\Delta k_{ref}=\eta k_0h(C_{ref})$. Le somme degli ingressi PK a dose non negativa e la dinamica con transizioni non negative mantengono $C\ge0$. Si stima un deficit efficace costante condiviso dai due bracci. Nel placebo $C=0$, $P=0$ e $k=k_0$. Le forme dipendenti da concentrazione e la parametrizzazione hanno origine in M05–M06. Il guadagno basale è ancorato a Hall (2024), Methods. [Hall 2024](https://doi.org/10.1002/oby.24027)

Per ciascun braccio $a$ e visita post-basale $i$, $r_{ai}=100[W_a(t_i)/W_{0a}-1]-y_{ai}$. Il criterio $J(\theta)=\sum_{a,i} r_{ai}^2$ usa 22 residui in punti percentuali, con pari peso per visita. Si confrontano i candidati sulle stesse visite e sulla stessa partizione. Le colonne del Jacobiano sono le derivate rispetto alle coordinate scalate definite nel [protocollo](identification_protocol.md); SVD e coseni misurano le sensibilità locali e la collinearità su quelle scale. Le soglie di selezione sono criteri di screening del progetto. Per la valutazione del bilancio candidato della nausea e la sua non identificabilità dai soli flussi netti, si veda [M08](nausea_assessment.md).

## Riduzione di Forbes e stabilità M10

Poiché entrambe le masse tissutali condividono $J_T$ e $p/(1-p)=C_{Forbes}\rho_L/(F\rho_F)$, $\Delta\dot L=(C_{Forbes}/F)\dot F$ anche a flusso nullo. Si conserva $H=\Delta L-C_{Forbes}\log(F/F_0)$ per $F>0$. La stessa legge vale attraverso un evento, che agisce soltanto sul deposito. Il modello su $(F,G,\Delta ECF,AT)$ si ottiene sostituendo $\Delta L=H+C_{Forbes}\log(F/F_0)$ e mantenendo $H$ fissato. In coordinate comprendenti $H$ il campo continuo ha una riga di Jacobiano nulla e la mappa periodica ha l’ultima riga identica alla corrispondente riga dell’identità. Il modo associato è neutro. La contrazione delle rimanenti coordinate descrive la stabilità locale sulla singola foglia. [Hall 2011, Webappendix eq. 3–4 e 10](https://doi.org/10.1016/S0140-6736(11)60812-X)

Per $C$ fissata la funzione di trasferimento da perturbazione additiva dell’apporto a $w$ è $G(s)=1/(\rho s+\varepsilon+k(C))$. Con dosi prescritte si costruisce la mappa pre-dose $\Pi(x)=\Phi_7(x+2{,}4e_d)$, dove $\Phi_7$ è il flusso tra somministrazioni. La derivata della mappa di salto è $I$. La monodromia risulta dalla derivata del flusso sul ciclo, dopo il salto. La monodromia ridotta include PK e quattro stati metabolici e il confronto lineare usa la derivata scalare integrale del feedback periodico. Il caso Hill $n<1$ richiede di trattare il confine $C=0$ tramite il blocco metabolico ridotto e la cascata, dato che la pendenza rispetto a $C$ diverge. [Rapporto M10](technical_report_m10.md)

## M15 · Controllo esterno agli eventi

Si conserva il campo M09. Per $t_j$ pre-evento, $x_{j+1}=\Phi_7(x_j+D_*u_je_d;d_j,\theta)$ e $y_j=W(x_j)+v_j$. Il moltiplicatore normalizzato $u_j$ è fissato dal calendario oppure ricalcolato dal controllore. Il feedback endogeno usa sempre $W-W_0$, quello esterno valuta $W-W_s$ rispetto al cambio simulato. La [derivazione M15](technical_report_m15.md) comprende la linearizzazione ridotta, l'identità di bilancio per AUC e il confronto con l'osservazione ipotetica di concentrazione. Le scale e i pesi di controllo sono [scelte illustrative](control_design_protocol.md).
