# Registro di ricerca

## 18 novembre 2026

Lo sviluppo è partito dal commit `e861fe8`, che conteneva il README iniziale. Sono stati impostati branch dedicato, ambiente Python 3.12, roadmap, fonti, parametri e piano di calibrazione e verifica. La scaletta e i quattro PDF di Hall erano leggibili. Il seminario richiede una password.

| Esperimento | Risultato | Interpretazione |
| --- | --- | --- |
| Modello lineare AJCN con riduzione illustrativa di 300 kcal/giorno | Baseline invariata. Costante di tempo 413,64 giorni. Al giorno 180, −4,81 kg. Al giorno 900, −12,09 kg con restrizione continua e −0,84 kg se l’apporto viene ripristinato al giorno 180. | Il ripristino produce +3,97 kg tra i giorni 180 e 900. Scarto massimo dalla soluzione analitica 1,73 × 10⁻¹⁰ kg. L’ingresso rappresenta una perturbazione dietetica. |
| Lancet 2011, ricostruzione Fig. 3 | 79,88 kg al giorno 180 a fronte di un obiettivo di 80,0 kg. Al giorno 365, 80,53 kg e 18,07% di massa grassa, contro 80,5 kg e 18,1% pubblicati. | I valori finali coincidono alla precisione mostrata. Si assume il 50% dell’energia dai carboidrati e sodio costante. L’esempio pubblicato è una simulazione. |
| Hall 2024, modello ridotto, Tab. 1 | Costante di tempo 158,82 giorni contro 160 tabulati. Equilibrio −19,12 kg contro −19,1 kg tabulati. | Gli scarti sono compatibili con l’uso dei coefficienti arrotondati. |
| Hall 2024, ricostruzione non lineare, Fig. 1G | Su dieci punti del peso simulato, RMSE 0,50 punti percentuali, scarto medio +0,48 e massimo assoluto 0,69. | La ricostruzione sottostima la perdita. Occorre verificare l’inizializzazione, gli ingressi dietetici e le altre uscite della Fig. 1G–H. |

I test automatici verificano equilibri, bilancio energetico, discontinuità dell’ingresso, limite lineare, regressione sulla Fig. 3 e segno del feedback. I [grafici](../results/figures/) e le [metriche](../results/metrics/) sono riproducibili con i comandi del [README](../README.md).

La prossima verifica è il completamento di M03. L’incertezza dovuta all’arrotondamento dei coefficienti e alle ipotesi dietetiche andrà quantificata senza ritarare i parametri sulla curva di riferimento. PK/PD, sospensione farmacologica, calibrazione e verifica clinica restano da sviluppare.
