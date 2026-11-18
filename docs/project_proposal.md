# Proposta di ricerca

**Domanda.** Quanto del recupero medio di peso dopo la sospensione della semaglutide in adulti con obesità senza diabete si può spiegare con la riduzione dell’esposizione e il ripristino della retroazione dell’appetito?

Il modello considera un equilibrio pre-trattamento, l’inizio delle somministrazioni, il mantenimento e la sospensione. La struttura minima comprende assorbimento ed eliminazione, un effetto saturante sull’apporto e il bilancio energetico di Hall. Il feedback lega la variazione del peso all’aumento compensatorio dell’apporto. La modulazione del guadagno da parte della concentrazione è una seconda ipotesi. La sua utilità verrà valutata rispetto alla struttura in cui la concentrazione agisce sul solo termine di soppressione dell’apporto.

~~~mermaid
flowchart LR
    D["Somministrazioni discrete"] --> PK["Deposito e compartimento centrale"]
    PK -->|Concentrazione| PD["Effetto saturante"]
    PD --> A["Apporto e feedback dell’appetito"]
    A -->|Apporto energetico| M["Bilancio energetico"]
    M -->|Peso| A
    M --> Y["Peso, BMI e composizione corporea"]
    PK -. Estensione condizionata ai dati .-> N["Prevalenza di nausea"]
~~~

La popolazione obiettivo è definita da BMI iniziale ≥30 kg/m² e assenza di diabete. Le pubblicazioni STEP includono anche partecipanti con BMI inferiore a 30 kg/m² in presenza di comorbidità. I risultati aggregati vanno quindi riportati con la popolazione effettivamente analizzata. Quando il dato di sottogruppo manca, il confronto sarà con la media del trial.

La calibrazione utilizzerà dati longitudinali STEP 1 con un estimand esplicito. STEP 4 sarà riservato alla verifica di prosecuzione e sospensione e la STEP 1 Extension al confronto di un follow-up con partecipanti parzialmente in comune con la calibrazione. Il confronto fra i modelli userà residui, errori assoluti e intervalli d’incertezza. Stati aggiuntivi saranno valutati sulla base degli scarti riproducibili rispetto al modello minimo.
