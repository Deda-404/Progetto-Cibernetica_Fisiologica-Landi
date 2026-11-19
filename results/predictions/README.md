# Previsione congelata M07

La configurazione principale riusa PD1/Emax e la partizione originale di M06, con l’allocazione a priori di 800 kcal/giorno alla soppressione a concentrazione di riferimento e 500 kcal/giorno al deficit esogeno. STEP 4 mantiene quest’ultimo in entrambi i bracci. Nell’Extension viene azzerato dalla settimana 68. Il deficit costante è l’ipotesi di scenario basata sull’obiettivo di counseling, con aderenza ignota. I basali iniziali di 107,2 e 105,6 kg provengono dalle Tabelle 1 di STEP 4 e STEP 1 Extension. Gli stati alla fine del run-in o del trattamento provengono interamente dalla simulazione.

Il CSV giornaliero conserva le tre previsioni principali. Il JSON registra impostazioni, risultati delle otto combinazioni fattoriali e controfattuali a stato identico al momento della sospensione. Per rigenerare in una directory separata, eseguire dalla radice `python -m simulations.weight_regain --freeze --prediction-dir <directory-vuota>`. La modalità di freeze non legge gli esiti clinici e rifiuta di sovrascrivere la previsione conservata.

I risultati sintetici principali e la configurazione sono riportati prima dell’estrazione delle serie di verifica M07. I risultati riassuntivi dei trial erano già noti dalle iterazioni precedenti, quindi la procedura separa implementazione e verifica senza implicare cecità ai risultati pubblicati. STEP 4 e STEP 1 Extension sono riservati alla verifica e STEP 1 alla stima successiva in M09.

[STEP 4, Tab. 1 e Methods](https://doi.org/10.1001/jama.2021.3224) · [STEP 1 Extension, Tab. 1 e Methods](https://doi.org/10.1111/dom.14725) · [Ancoraggio Hall 2024, Tab. 1](https://doi.org/10.1002/oby.24027)
