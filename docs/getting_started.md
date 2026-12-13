# Avvio, compilazione e riproduzione

Per la consegna M00–M16 seguire l’[audit di esame](exam_release_audit.md). La sezione storica che esegue nuovamente calibrazione e analisi M10 è separata dalla verifica del modello congelato. Per riprodurre la consegna usare la calibrazione versionata e l’output separato in `build/exam`. Per le slide si veda la [procedura Office](../presentation/final_canva/QA_Report.md).

Aprire la radice del repository sul ramo della consegna. Servono Git e Python 3.12 o 3.13. Dopo il clone, selezionare il ramo della pull request per riprodurre la sua revisione. Streamlit apre l’interfaccia in locale all’indirizzo `http://127.0.0.1:8501`.

## Windows · PowerShell

```powershell
git clone https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi.git
Set-Location Progetto-Cibernetica_Fisiologica-Landi
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements-app.txt
& $python -m pip check
& $python -m pytest
& $python -m streamlit run app.py --server.address 127.0.0.1
```

Per compilare i PDF, installare MiKTeX con `pdflatex`, `bibtex` e i pacchetti elencati sotto. Verificare che `Get-Command pdflatex,bibtex` trovi entrambi i programmi. Arrestare Streamlit con Ctrl+C e invocare `& $python -m scripts.build_m12`.

## Linux · shell POSIX

```sh
git clone https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi.git
cd Progetto-Cibernetica_Fisiologica-Landi
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest
python -m streamlit run app.py --server.address 127.0.0.1
```

Per compilare i PDF, su Debian/Ubuntu i pacchetti TeX Live `texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-lang-italian texlive-pictures lmodern` includono i componenti necessari. Su altre distribuzioni, installare gli equivalenti e verificare con `command -v pdflatex bibtex`. Arrestare Streamlit con Ctrl+C e invocare `python -m scripts.build_m12`.

Il core si installa con `requirements.txt` per riprodurre simulazioni e PDF senza l’interfaccia. In questo ambiente pytest salta i test Streamlit. I PDF usano LaTeX con Babel italiano, Latin Modern, AMS, microtype, graphicx, natbib, titlesec, xurl e Beamer. La compilazione usa gli artefatti versionati del ramo corrente. `--output-dir <cartella>` scrive i PDF in una destinazione separata. I file di lavoro rimangono in `build/m12/`. Con Poppler, `pdfinfo` controlla formato e pagine e `pdftoppm` genera immagini per il controllo visivo.

## Uso del simulatore

| Controllo | Effetto |
| --- | --- |
| Configurazione e protocollo | M09 è il riferimento PD0/Emax originale. M07 richiama la previsione storica. PD1 richiama il candidato Emax originale di M09. |
| Settimane | Il cambio di fase è la randomizzazione in A e la prima dose omessa in B/C. La settimana finale è assoluta dall’inizio del protocollo. |
| Peso, altezza e grasso iniziali | Altezza iniziale di 1,70 m per illustrare l’indice di massa corporea. Il peso e la massa grassa dei preset provengono dalle simulazioni di gruppo. Si controllano BMI 27–50 e massa grassa 20–65% del peso. |
| Stile di vita | Deficit costante in A. Dopo sospensione si può mantenere, interrompere, dimezzare o portare a zero in 4 o 12 settimane. |
| Parametri esplorativi | Si possono variare deficit, soppressione di riferimento, frazione di modulazione, EC₅₀, esponente di Hill e guadagno basale. I limiti appartengono all’interfaccia didattica. |
| Simula | Invia il modulo e aggiorna gli esiti. Cambiare configurazione o protocollo ricarica i relativi valori di riferimento. |

Le curve cliniche compaiono solo con le impostazioni esatte del preset. La sovrapposizione usa le medie osservate in percentuale dal basale del protocollo pertinente. I tracciati di composizione ed energia sono simulati. L’interfaccia illustra scenari di gruppo per l’esame.

## Replay con output separati

Dalla radice della consegna, con ambiente attivo, i comandi scrivono sotto `build/replay/`. Verificare l’esito di ogni comando prima del successivo.

```sh
python -m pip check
python -m pytest
python -c "from analysis.references import verify_archives; print(verify_archives())"
python -m simulations.hall_linear --output-dir build/replay/fondamenti
python -m simulations.hall_lancet --output-dir build/replay/fondamenti
python -m simulations.hall_appetite --output-dir build/replay/fondamenti
python -m simulations.hall_figure_1gh --output-dir build/replay/fondamenti
python -m simulations.semaglutide_pk --output-dir build/replay/fondamenti
python -m simulations.integrated_pkpd --output-dir build/replay/fondamenti
python -m simulations.weight_regain --freeze --prediction-dir build/replay/m07/predictions
python -m simulations.weight_regain --prediction-dir build/replay/m07/predictions --output-dir build/replay/m07
python -m validation.clinical_validation --output-dir build/replay/m09-congelato
python -m simulations.calibration --output-dir build/replay/m09
python -m validation.clinical_validation --calibration build/replay/m09/metrics/calibration.json --output-dir build/replay/m09
python -m simulations.system_analysis --output-dir build/replay/m10 --components-dir build/replay/m10-components
python -m scripts.m12_analysis --output-dir build/replay/m12
python -m scripts.build_m12 --output-dir build/replay/consegna
```

Il fit M09 usa il protocollo archiviato sugli stessi dati STEP 1. L’analisi M10 verifica gli hash delle configurazioni congelate prima di iniziare. Calibrazione e M10 possono richiedere diversi minuti. Il build finale usa gli artefatti versionati per comporre i documenti, mentre il replay consente di controllare la riproducibilità di quegli artefatti.

Confrontare JSON, CSV e figure con i corrispondenti artefatti della base M12 (`06033c0`). Per gli hash dei file di testo normalizzare i terminatori CRLF in LF. Per le figure distinguere identità del file e identità dei pixel dopo il rendering con lo stesso strumento. [Audit storico M12](final_audit.md)

## Replay M15–M16

Usare Python 3.12 o 3.13 nell'ambiente indicato sopra, dalla radice. Il pacchetto completo include le dipendenze del pannello, delle figure e dell'audit. Le simulazioni possono richiedere diversi minuti. Ridurre il numero di processi su macchine con poca memoria.

~~~sh
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest
python -m analysis.control_linearization --output build/control-m15
python -m simulations.control_benchmark --output build/control-m16 --workers 6
python -m scripts.control_audit
python -m scripts.control_figures --m15 build/control-m15 --m16 build/control-m16
python -m streamlit run app.py --server.address 127.0.0.1
~~~

L'audit confronta gli archivi scientifici con la replica ed esclude il tempo di parete. Per due esecuzioni nuove usare anche le directory build/first/m15 e build/first/m16 e passare --first build/first dopo avervi copiato il manifest results/m15/baseline.sha256 nella sottocartella m15. Per il replay storico usare [M14, Riproduzione](technical_report_m14.md#riproduzione). In Streamlit scegliere **Controllo M15–M16**. Le curve provengono dai CSV versionati, indipendenti dai comandi della sezione Simulatore.
