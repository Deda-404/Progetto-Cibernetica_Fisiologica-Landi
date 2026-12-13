# Difesa orale · Il controllo del recupero ponderale

## Percorso alla lavagna

Partire dal doppio riferimento. Il corpo reagisce alla differenza dal basale $W_0$. Il controllore verifica la differenza dal peso simulato al cambio $W_s$. Se confondo i due, cambio l'obiettivo dell'esperimento. Mostrare lo [schema](../results/m15/architecture.png), ricavare il salto e la mappa, poi spiegare perché i risultati a dodici settimane e a quarantotto portano a interpretazioni diverse.

1. Disegnare deposito e compartimento centrale a monte di Hall. La PD sopprime l'apporto, il feedback dell'appetito lo rialza quando il peso è sotto il basale. Il termine esogeno di supporto è separato.
2. Scrivere $x_{k+1}=\Phi_7(x_k+D_*u_k e_d)$ e $y_k=h(x_k)$. Sottolineare la lettura prima dell'evento.
3. Definire $e_k=(y_k-W_s)/(2\,\text{kg})$ e ricavare la pendenza positiva del P. Mettere accanto il costo predittivo e contare i piani da esplorare.
4. Mostrare [risultati](../results/m16/summary.png) e [due casi nulli](../results/m16/counterexamples.png). Chiudere con l'errore tardivo M14 e i limiti dell'informazione.

Le equazioni fisiologiche, le posizioni bibliografiche e le matrici sono in [M15](technical_report_m15.md) e nel [registro](parameter_registry.md). I numeri che seguono sono risultati delle simulazioni [M16](technical_report_m16.md), salvo richiamo esplicito agli studi.

## Domande sul modello

**1. Qual è lo stato minimo usato dal solver?** Integra sette componenti $A_d,A_c^*,F,\Delta L,G,\Delta ECF,AT$. Le prime due hanno unità di mg equivalenti, quindi tre masse in kg, uno scostamento in L e una potenza metabolica in kcal/giorno. Non dichiaro minimalità della realizzazione. Sulla foglia iniziale ci sono sei coordinate indipendenti.

**2. Perché ibrido?** Fra eventi $\dot x=f(x,d,\theta)$. All'istante fissato varia il solo deposito di $D_*u_k$. Il segnale $u_k$ è adimensionale e 1 rappresenta la scala nominale archiviata. Il tempo è continuo anche se i comandi sono discreti.

**3. Come ricavo la mappa senza discretizzare con Eulero?** Compongo la mappa affine di salto con il flusso DOP853 per sette giorni. Nel campionamento post-evento di M09 sottraggo il salto corrente al solo deposito per esportare i valori pre-evento. Il test confronta anche l'integrazione unica con eventi multipli.

**4. Perché il peso non salta?** $W=h(F,\Delta L,G,\Delta ECF)$ non dipende direttamente dal deposito. Anche $C=\gamma A_c^*$ è continua. La derivata della quantità centrale può cambiare appena varia il deposito.

**5. Quali anelli rimangono quando spengo il controllore?** Rimane $EI=EI_0-D_{sv}-P(C)-k_0(W-W_0)$. Sotto il basale il termine in $k_0$ aumenta l'apporto. Con ingresso nullo il farmaco residuo agisce finché decade la concentrazione.

**6. Come si ricava l'esposizione?** Sommando le due equazioni PK si elimina il flusso di assorbimento. Fra eventi $\dot Q=-k_e A_c^*$ per $Q=A_d+A_c^*$. Sommando i salti e integrando, $\int_a^b C\,dt=\gamma[Q(a^-)+D_*\sum u-Q(b^-)]/k_e$. Il fattore $1/k_e$ ha unità di giorni.

**7. Perché la stessa AUC non basta?** La risposta $C/(EC_{50}+C)$ è concava per $C>0$. L'integrale della risposta dipende dalla distribuzione temporale di C. Inoltre il metabolismo ha memoria. R12 e Flat hanno la stessa somma ma a 12 settimane la concentrazione STEP4 è rispettivamente 7,13 e 29,64 nmol/L.

## Domande sul progetto

**8. Perché un P di segno positivo?** A peso crescente serve più azione inibitoria nel modello. Scelgo linearità fino a uno scarto illustrativo di 8 kg. Da $K\cdot8=1$ segue $K=0,125$ kg⁻¹. Proietto $K(y-W_s)$ su $[0,1]$. L'ingresso effettivo nella legge dell'apporto ha segno negativo.

**9. Perché non il PI?** La finestra attiva è di dodici settimane, il peso è lento e lo stop è obbligatorio. Un integratore può accumulare errore durante saturazione senza correggerlo prima del termine. Per un eventuale PI andrebbero progettati blocco o retrocalcolo dell'integratore e gestione del cambio di fase.

**10. Come entra il rumore?** Lontano dai bordi $\delta u=0,125\,v$ per $v$ in kg. Un errore di mezzo kg modifica il comando di 0,0625 in quel ramo. La saturazione rende la propagazione asimmetrica in prossimità di zero. Il protocollo perturba la misura corrente, lasciando esatto il riferimento.

**11. Cosa minimizza l'ottimizzatore?** $J=\sum(e_{i+1}^2+r u_i^2+0,25\Delta u_i^2)+2e_H^2$. Il primo termine penalizza anche il superamento del riferimento verso il basso. Il secondo penalizza l'intensità, il terzo i cambi di comando. Il termine terminale aumenta l'importanza dell'ultimo scarto senza imporre un peso finale.

**12. Come si ricava la legge NMPC?** Per ciascun piano $v$ ammesso propago lo stato misurato e calcolo $J(v)$. Seleziono $v^*=\arg\min J(v)$ ordinando lessicograficamente le parità. Applico il primo blocco di quattro eventi uguali. Al campione decisionale seguente riparto dal nuovo stato. È retroazione di stato a blocchi.

**13. Dove sta l'ottimalità?** L'OL valuta $3^3=27$ sequenze, ciascuna completata con 36 zeri. NMPC considera $3^2$, $3^2$, poi 3 sequenze con secondo blocco obbligato a zero. Il minimo è globale sul rispettivo insieme finito a ogni solve riuscito. Non è il minimo su tutte le funzioni di ingresso ammissibili.

**14. Perché OL può battere NMPC?** Conosce nel nominale l'intera evoluzione fino a 48 settimane. NMPC rilegge lo stato ma vede solo otto settimane per decisione. In STEP4 al peso centrale OL recupera 6,138 kg contro 6,369, consumando il doppio dell'ingresso normalizzato.

**15. Posso garantire lo stop?** Il comando è forzato a zero da settimana 12. Il salto massimo ammesso vale 1, dunque il piano nullo soddisfa sempre i soli vincoli di ingresso. Una richiesta aggiuntiva di mantenere il peso esattamente sul riferimento potrebbe essere irrealizzabile. L'algoritmo registra candidati falliti e applica zero se manca una soluzione.

## Domande su stabilità e informazione

**16. Come si elimina il modo neutro?** Dalla partizione segue $\dot{\Delta L}=c_F\dot F/F$. Integrando ottengo $\Delta L-c_F\log(F/F_0)=H_F$. Gli impulsi non cambiano $H_F$. Sulla foglia basale lo pongo a zero e ricostruisco $\Delta L$. Fuori foglia il moltiplicatore neutro è 1.

**17. Come ottengo B se non c'è comando continuo?** Derivo il salto rispetto a $u$ ottenendo $D_*e_d$. La derivata rispetto allo stato è identità. Per la regola della catena, in coordinate scalate $B_k=A_k S^{-1}D_*e_d$. Il termine diretto in uscita pre-evento è nullo.

**18. Un raggio inferiore a uno assicura stabilità?** Per un sistema lineare discreto tempo-invariante basta. Qui le matrici cambiano. In Extension lungo P il prodotto di dodici matrici ha norma 2 circa 2,41 pur con raggi congelati inferiori a uno. L'amplificazione transitoria non prova divergenza asintotica.

**19. Il sistema è controllabile?** Valuto $R_{k+1}=[A_kR_k,B_k]$. La condizione supera $10^{10}$ e il rango effettivo vale 5 su 6 alla soglia relativa $10^{-8}$. Non certifico controllo arbitrario, soprattutto partendo da zero con ingressi unilaterali. La stabilizzabilità dei congelati ridotti segue dai poli già interni al disco.

**20. Cosa distingue osservabilità da identificabilità?** La prima domanda se, a parametri e comandi noti, le uscite distinguano stati iniziali. La seconda riguarda parametri differenti che spiegano gli stessi dati. In M14 una trasformazione congiunta delle scale PK e PD lascia invariato il peso. Anche perfetta conoscenza dello stato in simulazione non risolve l'identificazione clinica.

**21. Perché rinunciare all'EKF?** La matrice con righe $C_j\Phi_j$ ha condizione dell'ordine di $10^8$ con il solo peso. Una misura ipotetica di C porta l'ordine a $10^5$. L'inversione resta sensibile agli errori e mancano misure seriali e covarianze verificate. L'EKF richiederebbe prove aggiuntive.

## Domande sui risultati

**22. Come si legge Pareto?** Un punto è dominato se un altro non peggiora alcun obiettivo e migliora almeno uno oltre tolleranza. In STEP4 R12 è dominata nel piano AUC–recupero. Aggiungendo somma e regolarità torna non dominata. Nessun punto unico è ottimo per tutti i criteri.

**23. Qual è il controesempio principale?** In S2 e S7 di STEP4 l'NMPC coincide con Stop. A basale perturbato la mappa da stato a peso può essere traslata rispetto al predittore nominale. Più coordinate sono cambiate insieme. Serve un contrasto separato per isolare il meccanismo.

**24. Perché l'Extension ha due valori di recupero Stop?** A 48 settimane dal cambio si ottengono 16,59 kg, a 52 si ottengono 16,74 kg. Il primo è il confronto a durata comune, il secondo è il controllo storico alla settimana di studio 120. Il supporto cessa in Extension, rimane in STEP4.

**25. Qual è il risultato più importante da comunicare?** Nel nominale Extension l'NMPC centrale sposta il recupero a 12 settimane da 9,90 a 2,12 kg. A 48 settimane rimangono circa 0,65 kg di differenza, con esposizione molto maggiore e lo stesso risultato del piano fisso. Non c'è evidenza di un vantaggio generale della complessità.

**26. È una strategia più sicura?** I dati M08 e M12 distinguono incidenza, prevalenza e durata degli eventi. Non identificano una probabilità di evento avverso dipendente dal tempo e dall'esposizione. Né gradualità né riduzione di AUC dimostrano maggiore sicurezza.

**27. Cosa serve per farne una ricerca?** Riservare una popolazione esterna, rilevare gli ingressi comportamentali e la composizione al cambio, acquisire misure PK seriali e confrontare politiche con le stesse informazioni. La discrepanza tardiva va studiata prima di interpretare differenze piccole come effetti reali.
