# Avvio, compilazione e riproduzione

Clonare il repository e aprire la cartella che contiene `pyproject.toml`. Servono Git e Python 3.12 o 3.13. I comandi selezionano il branch di consegna. Una volta integrato M11 si può usare il branch `main`. Il comando Streamlit serve l’interfaccia sul computer locale su http://127.0.0.1:8501.

## Windows · PowerShell

```powershell
git clone https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi.git
Set-Location Progetto-Cibernetica_Fisiologica-Landi
git switch codex/final-delivery
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -r requirements-app.txt
& $python -m pip check
& $python -m pytest
& $python -m streamlit run app.py --server.address 127.0.0.1
```

Per compilare i PDF, installare MiKTeX con `pdflatex`, `bibtex` e i pacchetti elencati sotto. Verificare che `Get-Command pdflatex,bibtex` trovi entrambi i programmi. Arrestare Streamlit con Ctrl+C e invocare `& $python -m scripts.build_delivery`.

## Linux · shell POSIX

```sh
git clone https://github.com/Deda-404/Progetto-Cibernetica_Fisiologica-Landi.git
cd Progetto-Cibernetica_Fisiologica-Landi
git switch codex/final-delivery
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-app.txt
python -m pip check
python -m pytest
python -m streamlit run app.py --server.address 127.0.0.1
```

Per compilare i PDF, su Debian/Ubuntu i pacchetti TeX Live `texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-lang-italian texlive-pictures lmodern` includono i componenti necessari. Su altre distribuzioni, installare gli equivalenti e verificare con `command -v pdflatex bibtex`. Arrestare Streamlit con Ctrl+C e invocare `python -m scripts.build_delivery`.

Il core si installa con `requirements.txt` per riprodurre simulazioni e PDF senza l’interfaccia. In questo ambiente pytest salta il solo test Streamlit. I PDF usano LaTeX con Babel italiano, Latin Modern, AMS, microtype, graphicx, natbib, TikZ e Beamer. La compilazione usa il ramo corrente e i suoi artefatti versionati. `--output-dir <cartella>` conserva i PDF esistenti e scrive in una destinazione separata. I file di lavoro rimangono in `build/m11/`. Con Poppler, `pdfinfo` controlla formato e pagine, `pdftoppm` genera immagini per il controllo visivo.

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

## Riproduzione M00–M10 in worktree separato

Dal repository della consegna creare un worktree con la base storica, ad esempio `git worktree add --detach ../cibernetica-replay e0a706b`. Entrare nel worktree, creare un nuovo ambiente virtuale e installare `requirements.txt`. Con ambiente attivo i comandi sotto sono comuni alle piattaforme. Su Windows è possibile sostituire `python` con `& $python` dopo aver ridefinito la sua posizione nel worktree di replay. Verificare l’esito di ogni comando prima di eseguire i successivi.

```sh
python -m pip check
python -m pytest
python -c "from analysis.references import verify_archives; print(verify_archives())"
python -m simulations.hall_linear
python -m simulations.hall_lancet
python -m simulations.hall_appetite
python -m simulations.hall_figure_1gh
python -m simulations.semaglutide_pk
python -m simulations.integrated_pkpd
python -m simulations.weight_regain --freeze --prediction-dir replay/m07-freeze
python -m simulations.weight_regain --prediction-dir replay/m07-freeze --output-dir replay/m07
python -m validation.clinical_validation --calibration results/metrics/calibration.json --output-dir replay/m09-frozen
python -m simulations.calibration --output-dir replay/m09
python -m validation.clinical_validation --calibration replay/m09/metrics/calibration.json --output-dir replay/m09
python -m simulations.system_analysis --output-dir replay/m10 --components-dir replay/m10-components
```

I primi sei script scrivono nel `results/` del worktree isolato. Il fit M09 è il replay del protocollo archiviato sugli stessi dati STEP 1, con prodotti separati in `replay/m09`. Le configurazioni congelate restano disponibili per il confronto diretto. Calibrazione e M10 possono richiedere molti minuti. I risultati M10 verificano gli hash delle configurazioni congelate prima di iniziare.

Per controllare uno specifico run salvato, confrontare JSON, CSV e PNG con i corrispondenti artefatti del commit `e0a706b`. Per gli hash dei file di testo normalizzare i terminatori CRLF in LF prima del calcolo. La riproduzione numerica valuta i valori e le unità, mentre l’identità binaria include serializzazione, versione del renderer e font. Dopo il replay esaminare `git status --short` nel worktree isolato.
