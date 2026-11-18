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

## 18 novembre 2026 · iterazione M03–M04

Base di sviluppo `b6cd572`, merge della prima iterazione su `main`. Il coefficiente di Forbes è ora configurabile e mantiene il valore originale di default. La suite viene eseguita da GitHub Actions su Python 3.12 e 3.13.

### M03 · confronto con Hall 2024

Le quattro ricostruzioni sono confrontate con le **curve simulate** digitalizzate dai pannelli 1G–H. Le osservazioni riportate da Hall sono in un CSV distinto. Provenienza, risoluzione e coordinate di lettura sono nel [registro dati](../data/processed/README.md).

| Uscita | Punti | RMSE | Scarto medio con segno |
| --- | ---: | ---: | ---: |
| Peso | 10 | 0,50 pp | +0,48 pp |
| Massa grassa | 15 | 0,28 pp | +0,27 pp |
| Apporto | 16 | 17,19 kcal/giorno | +14,84 kcal/giorno |
| Dispendio | 15 | 11,56 kcal/giorno | +11,16 kcal/giorno |

Alla settimana 68 le ricostruzioni originale e modificata danno rispettivamente −16,98% e −16,88% di peso, −30,38% e −22,34% di massa grassa, −423 e −489 kcal/giorno di apporto, −369 e −449 kcal/giorno di dispendio. Il marcatore di massa grassa riportato da Hall è circa −22,8%. Isolando l’aumento del coefficiente di Forbes e mantenendo il feedback originale, la massa grassa scende del 21,80%. Con i parametri modificati e il moltiplicatore nominale 3, scende del 21,51%. Il fit modificato pubblicato è descritto in testo e tabella, con le traiettorie dell’autore omesse. [Hall 2024, Fig. 1G–H e Tab. 1](https://doi.org/10.1002/oby.24027).

**Origine dello scarto.** I nove casi a metà cifra intorno a $\rho,\varepsilon$ lasciano un errore medio sul peso fra +0,39 e +0,58 pp. Con carboidrati assoluti costanti, l’RMSE dell’apporto scende da 17,19 a 6,50 kcal/giorno e quello del peso sale da 0,50 a 0,65 pp. Applicando direttamente $\Delta EI=-P-k\Delta W$ al peso digitalizzato su 14 tempi sovrapposti, l’apporto implicito risulta in media 36,3 kcal/giorno sopra le letture di 1H. Usando il peso basale del sottogruppo DXA di STEP 1, l’RMSE fra pannelli scende da 38,5 a 30,0 kcal/giorno e lo scarto medio cambia segno. Il singolo peso basale necessario a chiudere l’identità varierebbe lungo la curva fra 84,0 e 102,7 kg. Questi controlli lasciano aperta l’origine dello scarto esatto e mostrano che la sola dinamica metabolica, la sola scala del peso o l’arrotondamento esaminato non spiegano simultaneamente le curve. Si conservano i coefficienti pubblicati. [STEP 1, Supplementary Appendix, Tabella S1](https://www.nejm.org/doi/suppl/10.1056/NEJMoa2032183/suppl_file/nejmoa2032183_appendix.pdf).

### M04 · verifica del sottosistema farmacocinetico

Il modello tipico della revisione FDA dà un picco a 2,95 giorni dopo una dose singola e un’emivita terminale di 6,70 giorni. La concentrazione media periodica teorica a 2,4 mg settimanali è 75,99127 nmol/L, contro 75,99126 nell’ultima settimana simulata. Le due integrazioni dello schema STEP 4 concordano con la sovrapposizione analitica entro 1,34 × 10⁻¹⁰ mg negli stati. Nel ramo di sospensione, la concentrazione passa da 58,26 nmol/L alla prima dose omessa a 0,76 nmol/L sette settimane dopo l’ultima dose effettiva. [FDA, Tab. 4.1.4](https://www.fda.gov/media/166020/download?attachment=), [protocollo STEP 4](https://doi.org/10.1001/jama.2021.3224).

Come confronto esterno, la monografia canadese riporta 155 ore di emivita, 119 nmol/L di picco e un’AUC settimanale corrispondente a 87,49 nmol/L di concentrazione media. La ricostruzione tipica dà 160,77 ore, 86,87 nmol/L di picco e 75,99 nmol/L di media. Servono serie temporali di concentrazione comparabili per una verifica predittiva esterna. [Monografia canadese, Tab. 7](https://pdf.hres.ca/dpd_pm/00075043.PDF).

La prossima milestone è M05. La PK è stata verificata in isolamento e le ipotesi farmacodinamiche verranno sviluppate separatamente.
