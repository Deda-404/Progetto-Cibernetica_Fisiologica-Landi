# M15 · Quando il peso può chiudere l'anello?

La retroazione più semplice da difendere è P sul peso. È realizzabile con la sola uscita prevista nel problema. L'NMPC serve a misurare cosa cambia con un predittore e accesso ideale agli stati. Il confronto non assegna al secondo un vantaggio informativo gratuito. Mancano una ricostruzione verificata e misure dei compartimenti. [Protocollo M15](control_design_protocol.md) · [Letteratura](control_literature_review.md) · [Esiti M16](technical_report_m16.md)

![Anelli del sistema e posizione degli ingressi](../results/m15/architecture.png)

## Dal modello continuo all'esperimento

Prima dell'evento settimanale $t_j$ si legge $x_j=x(t_j^-)$, con $x=(A_d,A_c^*,F,\Delta L,G,\Delta ECF,AT)^T$. Le prime due quantità sono mg equivalenti, seguono tre masse in kg, uno scostamento di fluido in L e termogenesi in kcal/giorno. Inizializzazione basale con PK nulla e metabolismo in equilibrio, poi run-in del gruppo fino allo stato $x_s$. Il peso pre-evento $W_s=h(x_s)$ rimane il riferimento esterno. Il basale fisiologico $W_0$ rimane distinto.

$$
\dot A_d=-k_a A_d,\qquad \dot A_c^*=k_a A_d-k_e A_c^*,\qquad C=\gamma A_c^*,\quad k_e=CL_{app}/V_{app}.
$$

$\gamma=10^6/(V_{app}M)$ in nmol/L per mg con massa molare $M$ in g/mol. $z=C/(EC_{50}+C)$, $P(C)=P_{ref}z/z_{ref}$. L'ingresso al metabolismo è $EI=EI_0-D_{sv}-P(C)-k_0(W-W_0)$. Il modello Hall integra le ultime cinque componenti con le equazioni e le conversioni del [modello M09](mathematical_model.md) e restituisce

$$
h(x)=W_0+F-F_0+\Delta L+(1+w_G)(G-G_0)+\rho_{ECF}\Delta ECF .
$$

Il termine $w_G$ rappresenta acqua legata e $\rho_{ECF}$ converte L in kg. [Hall 2011, webappendix pp. 2–4, eq. 1–15](https://doi.org/10.1016/S0140-6736(11)60812-X), [Hall 2024, Methods e Tab. 1](https://doi.org/10.1002/oby.24027), [FDA, §4.1.1 Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=). Le formule di accoppiamento sono del progetto. Le scale derivano dal [registro M04–M10](parameter_registry.md). I valori esatti di $\theta$ sono caricati da [M07](../results/predictions/weight_regain_frozen.json) e dalla [selezione M09](../results/metrics/calibration.json). PD0 ha $k_0=95$ kcal/(kg·giorno) costante, $D_{sv}\simeq412,17$ e $P_{ref}\simeq1600$ kcal/giorno stimati su STEP 1. Quest'ultimo raggiunge il tetto della stima, con conseguenze sulla trasferibilità. $D_{sv}$ è un ingresso esogeno, l'attività un coefficiente perturbabile e il rumore agisce sulla misura. La farmacodinamica ha effetto sull'apporto anche quando il comando torna nullo.

$$
x^+_j=x_j+D_*u_je_d,\qquad x_{j+1}=\Phi_7(x^+_j;d_j,\theta),\qquad y_j=h(x_j)+v_j .
$$

$e_d$ è il primo versore. $D_*$ è la scala nominale di [STEP 4, Methods ed eFig. 1](https://doi.org/10.1001/jama.2021.3224). $\Phi_7$ usa il DOP853 preesistente. Il campionamento interno del solver è post-salto, quindi si sottrae solo l'incremento del deposito per esportare lo stato pre-evento. $C$ e $W$ sono continui. La simulazione controlla finitezza, domini PK e metabolico, apporto, dispendio e vincoli d'ingresso. Il feedback fisiologico resta chiuso in ogni prova, anche con calendario prefissato.

## Criterio e scelta

Per $H$ campioni, $e_i=(W_i-W_s)/(2\,\text{kg})$ e $u_{-1}=1$ all'origine, si minimizza sulla griglia

$$
J_H=\sum_{i=0}^{H-1}\left[e_{i+1}^2+r u_i^2+0.25(u_i-u_{i-1})^2\right]+2e_H^2 .
$$

Tutti i termini sono adimensionali. Il quadrato penalizza anche perdite ulteriori. Il termine d'ingresso penalizza ampiezze elevate più della stessa somma distribuita, quello incrementale scoraggia salti. Aumentare $r$ può ridurre il comando, ma livelli discreti generano tratti invariati. Includere anche l'AUC avrebbe contato due volte una risorsa quasi collineare. Infatti, sommando le equazioni PK e integrando, con $Q=A_d+A_c^*$,

$$
\mathrm{AUC}_{[a,b]}=\frac{\gamma}{k_e}\left[Q(a^-)+D_*\sum_{a\le t_j<b}u_j-Q(b^-)\right].
$$

L'identità è una derivazione del progetto, controllata anche con quadratura. L'unità è nmol·giorno/L. Pari ingresso implica pari AUC solo a parità di PK, stato PK iniziale e quantità residua finale. Tempi di esposizione ed effetto saturante possono differire.

| Famiglia | Dati e calcolo | Vincoli e interpretazione | Risposta attesa e limiti |
|---|---|---|---|
| Stop | Nessuna misura, assegnazione diretta | Zero ammissibile, massima semplicità | Nessun adattamento, persiste il washout |
| Rampe e Flat | Indice settimanale, formula esplicita | Vincoli per costruzione, leggibili | Insensibili al rumore, ignorano gli scarti |
| P | Un peso e una saturazione per settimana | $u=\mathrm{clip}(e/4,0,1)$, segno positivo perché la PD riduce EI | Reagisce agli scarti con ritardo. Rumore trasmesso, possibili riattivazioni |
| OL | Stato nominale, 27 traiettorie su 48 settimane condivise fra pesi | Ottimo sul solo insieme finito, leggibile come piano fisso | Sensibile agli errori di modello, nessun aggiornamento |
| NMPC | Stato ideale ogni 4 settimane, 9+9+3 piani su 8 settimane ciascuno | Ottimo locale nel tempo ed esaustivo sulla griglia, esegue il primo blocco | Corregge lo stato iniziale di predizione, resta esposto a parametri errati e miopia |

La pendenza di P deriva da una saturazione di progetto a +8 kg, senza adattamento ai trial. Nessun windup in assenza di integratore. L'enumerazione evita una scelta del punto iniziale per l'ottimizzazione continua. Un solutore continuo tramite SciPy o CasADi diventerebbe interessante con più gradi di libertà. L'alfabeto include zero, quindi per i soli vincoli di ingresso esiste sempre il piano nullo. Non ne segue né validità del dominio fisiologico per qualsiasi stato né fattibilità ricorsiva con vincoli terminali sul peso. Nessuna certificazione di MPC robusto. [Criteri e fallback](control_design_protocol.md)

## Linearizzazione e informazione disponibile

Dall'invariante $H_F=\Delta L-c_F\log(F/F_0)$ di [M10 §4](technical_report_m10.md) si elimina $\Delta L$ imponendo $H_F=0$. Il salto non sposta la foglia. Il modo neutro fuori foglia è irraggiungibile dall'ingresso e impedisce stabilizzazione asintotica dell'intero spazio verso una foglia assegnata. Si lavora in coordinate ridotte scalate con $S=\mathrm{diag}(2.4,5,50,0.5,1,200)$ nell'ordine degli stati conservati, come in [M10](../analysis/linearization.py). Con $z_r=S^{-1}x_r$ si ottengono $A_c=\partial\dot z_r/\partial z_r$ al pre-evento, $B_c=0$ per il comando tra gli impulsi, $C_j=\partial(h/2)/\partial z_r$ per il peso espresso in kg, $D=0$. La seconda riga opzionale differenzia $C/C_{ref}$.

$$
A_j=\partial F_r/\partial z_r,\quad B_j=A_j S^{-1}D_*e_d,\quad
A_{P,j}=A_j+0.25 B_j C_j .
$$

Il termine positivo vale per il ramo P interno, con riferimento fissato. In saturazione la pendenza è nulla, alla soglia si considerano i due lati. La derivata della mappa include il salto e la propagazione, quindi in generale non basta esponenziare il Jacobiano pre-evento. Per la raggiungibilità senza vincoli si parte da matrice vuota e si itera $R_{j+1}=[A_jR_j,B_j]$. Per osservazione con ingressi noti si impilano $C_j\Phi_j$ con $\Phi_0=I,\ \Phi_{j+1}=A_j\Phi_j$ su dodici settimane. Il rango non considera la unilateralità al bordo o i blocchi NMPC. Lo stato noto ha matrice di lettura identità. Singolari e autovalori completi sono in [local.json](../results/m15/local.json).

![Spettri locali e singolari di osservazione](../results/m15/local.png)

| Finestra 0–12 | κ raggiungibilità | κ peso | κ peso + C | max ρ congelato libero | max ρ ramo P interno |
|---|---:|---:|---:|---:|---:|
| STEP4 Stop | 9,14·10¹⁰ | 1,49·10⁸ | 3,39·10⁵ | 0,9332 | 0,8523 |
| STEP4 P | 3,78·10¹⁰ | 1,86·10⁸ | 3,40·10⁵ | 0,9326 | 0,8523 |
| Extension Stop | 1,93·10¹¹ | 1,23·10⁸ | 3,10·10⁵ | 0,9332 | 0,8487 |
| Extension P | 3,94·10¹⁰ | 2,13·10⁸ | 3,10·10⁵ | 0,9318 | 0,8539 |

Le colonne P su Stop sono derivate ipotetiche a stato congelato. I sistemi ridotti congelati risultano Schur e quindi stabilizzabili anche con guadagno nullo. La norma 2 del prodotto dei dodici Jacobiani del ramo P effettivo (lato saturo in zero) vale però 2,106 in STEP4 e 2,405 in Extension. È possibile amplificazione transitoria nelle coordinate scalate. Nessuna prova di contrazione uniforme, stabilità globale o stabilità dell'NMPC. Il vincolo di stop restituisce il sistema alla dinamica libera studiata in M10.

Dimezzando il passo scalato da $10^{-4}$ a $5\cdot10^{-5}$ la differenza massima di elemento fra le matrici è inferiore a $10^{-7}$. La più piccola direzione di raggiungibilità è estremamente sensibile. Con soglia relativa $10^{-8}$ il rango effettivo è 5 su 6 sia per raggiungibilità sia per osservazione dal peso. A $10^{-6}$ la raggiungibilità scende a 4 per Extension Stop. Le due uscite portano il rango osservativo a 6 a entrambe le soglie, ma la condizione resta elevata. Lo stato ideale ha κ=1. Sono diagnostiche numeriche dipendenti dalle scale, insufficienti per affermare perdita strutturale di rango. Distinto è il problema dei parametri ignoti. La simmetria PK/PD di [M14 §D](technical_report_m14.md) mantiene il peso invariato anche al variare della scala di concentrazione. In assenza di misure PK seriali e di un modello d'errore verificato si esclude un EKF operativo. L'alternativa P non richiede stima degli stati nascosti.
