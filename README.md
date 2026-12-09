# NER in italiano: prompting di LLM contro modelli fine-tuned

Progetto d'esame di Natural Language Processing (Università di Bologna, a.a. 2026/27, prof. Fabio Tamburini), punto xii della lista dei progetti.
Autori: Luigi Botrugno, Simone Samoggia.

Sul benchmark italiano di WikiNEuRal (500 frasi di test, 1.014 entità) confrontiamo:

- **LLM guidati da un prompt**: Gemini 3.1 Flash Lite e `gpt-oss-120b` su Groq, zero-shot e few-shot;
- **BERT pubblici già fine-tuned**: `nickprock/bert-italian-finetuned-ner` e `osiria/bert-italian-cased-ner`;
- **un BERT italiano addestrato da noi** (`dbmdz/bert-base-italian-cased`, 3 seed), con una curva di apprendimento e un secondo encoder (`xlm-roberta-base`).

La relazione è in [`report/relazione.pdf`](report/relazione.pdf), le slide in [`slide/slide.pdf`](slide/slide.pdf).

## Risultati

F1 a livello di entità, match esatto (Groq sulle prime 300 frasi, gli altri sulle 500):

| Sistema | F1 |
|---|---|
| **BERT italiano addestrato da noi (3 seed)** | **0,9695 ± 0,0025** |
| `nickprock/bert-italian-finetuned-ner` | 0,967 |
| `xlm-roberta-base` addestrato da noi (2 seed) | 0,9524 ± 0,0061 |
| Gemini 3.1 Flash Lite, few-shot | 0,912 |
| Gemini 3.1 Flash Lite, zero-shot | 0,903 |
| Groq `gpt-oss-120b`, few-shot | 0,886 |
| `osiria/bert-italian-cased-ner` | 0,877 |
| Groq `gpt-oss-120b`, zero-shot | 0,866 |

- Il nostro BERT è alla pari con `nickprock` e supera il miglior prompt di 5,7 punti; metà del vantaggio sta nel tipo MISC.
- Bastano 3.000–4.000 frasi annotate per superare il prompting; oltre le 44.000 la curva si appiattisce.
- XLM-RoBERTa resta sopra tutti i prompt ma 1,7 punti sotto il BERT italiano: parte del vantaggio dipende dall'encoder.
- Riformulare il prompt sposta l'F1 fino a 3,9 punti, ma nessuna formulazione si avvicina al fine-tuning (Sezione 5.7).

## Contenuto

| Percorso | Cosa contiene |
|---|---|
| `report/` | relazione (`relazione.md` → `relazione.pdf`), figure, foglio di stile |
| `slide/` | 15 slide (`slide.md` → `slide.pdf`) e `spiegazione_slide.md`, la spiegazione di ogni slide con le domande probabili |
| `src/` | tutto il codice |
| `data/` | le 500 frasi di test (seed 42, in ordine casuale) e le 50 di sviluppo |
| `outputs/` | le risposte di ogni run, una riga JSONL per frase |
| `risultati/` | CSV della curva, dei seed e delle varianti di prompt; in `stato/` lo stato di ogni addestramento |
| `note.md` | diario delle decisioni e dei numeri |

Fuori da git: `.env` (chiavi API), `.venv/`, `modelli/`, `logs_ft/`, `logs_varianti/`.

## Installazione

```bash
python3 -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install -r requirements.txt
```

L'ambiente di riferimento usa Python 3.15 e `torch` 2.15 con CUDA 13.2; per ricalcolare i numeri basta la CPU.
Su una macchina senza GPU conviene la build CPU di `torch` (circa 1 GB invece di 3–4):
`pip install --force-reinstall torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`.
Per compilare relazione e slide, WeasyPrint richiede Pango e Cairo di sistema (Fedora: `sudo dnf install pango cairo gdk-pixbuf2`).

## Ricalcolare i numeri

Le risposte dei modelli sono già in `outputs/`: non servono chiavi API né GPU.
Usare `--n 300` per Groq e `--n 500` per tutti gli altri.

| Per ottenere | Comando |
|---|---|
| P, R, F1, senza MISC, per tipo, entità scartate | `python src/valuta_run.py --n 500 outputs/RUN.jsonl` |
| match parziale e solo confini | `python src/match_parziale.py --n 500 outputs/RUN.jsonl` |
| media dei 3 seed e differenze dagli altri sistemi | `python src/bootstrap_multiseed.py outputs/test_ft_n88400_s{0,1,2}.jsonl --baseline outputs/RUN.jsonl` |
| confronto bootstrap tra due run | `python src/bootstrap.py --n 500 outputs/RUN_A.jsonl outputs/RUN_B.jsonl` |
| categorie di errore (Tabella 10) | `python src/analisi_errori.py outputs/RUN.jsonl` |
| entità trovate da tutti o da nessuno (Tabella 11) | `python src/errori_condivisi.py --senza_xlmr` |
| curva di apprendimento (Tabella 6) | `python src/riassumi_griglia.py` |
| metriche per seed (Tabella 7) | `python src/riassumi_seed.py outputs/test_ft_n88400_s{0,1,2}.jsonl` |
| varianti di prompt (Tabella 8) | `python src/riassumi_varianti.py` |
| figure 1–3 | `python src/figura_curva.py`, `figura_encoder.py`, `figura_errori.py` |

Nomi dei file in `outputs/`:

- `test_zero_shot_*.jsonl`, `test_few_shot_*.jsonl`: Gemini e Groq con i prompt originali;
- `test_fine_tuned_nickprock.jsonl`, `test_fine_tuned_osiria.jsonl`: i BERT pubblici;
- `test_ft_n{FRASI}_s{SEED}.jsonl`: la curva; `n88400` è il modello principale;
- `test_ft_xlmr_s{0,1}.jsonl`: XLM-RoBERTa;
- `test_{zs,fs}_{VARIANTE}_{gemini,groq}.jsonl`: le varianti di prompt della Sezione 5.7.

## Rifare le run degli LLM

Servono le chiavi API in un file `.env` nella cartella principale, da non committare:

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
```

```bash
python src/esegui.py --provider gemini --modello gemini-3.1-flash-lite \
    --prompt zero_shot --n 500 --out outputs/nuova_run.jsonl
python src/esegui.py --provider groq --modello openai/gpt-oss-120b \
    --prompt few_shot --n 300 --pausa 7 --out outputs/nuova_run_groq.jsonl
```

`esegui.py` scrive una riga per frase e, se viene interrotto, riprende da dove si era fermato rilanciando lo stesso comando.
Con `--chiave NOME` usa un'altra variabile del `.env`. I prompt sono in `src/prompts.py`.
Quote gratuite a fine 2026: Gemini 15 richieste al minuto e 500 al giorno (si azzerano alle 9 italiane); Groq 200.000 token al giorno, che si ricaricano in modo continuo, quindi una run few-shot da 300 frasi (~215.000 token) non sta in un giorno.

### Varianti di prompt (Sezione 5.7)

Varianti in `src/prompts.py`, testi in `src/prompt_variants.json`:

- `zs_parafrasi1`–`3`: parafrasi del prompt zero-shot;
- `fs_parafrasi1`–`3`: le stesse parafrasi, seguite dagli stessi 8 esempi;
- `zs_pretty`, `fs_pretty`: JSON indentato;
- `fs_ordine2`: esempi in un altro ordine, non eseguita.

`src/esegui_varianti.sh` le fa girare in background sulle prime 300 frasi, con quattro chiavi in parallelo, scritte nel `.env` come `GEMINI_API_KEY_SIMO`, `GEMINI_API_KEY_GIGI`, `GROQ_API_KEY_SIMO` e `GROQ_API_KEY_GIGI`.
Ogni chiave prende la prima variante libera, e ogni file è scritto da una sola chiave alla volta; quando una chiave finisce la quota, il file passa all'altra.
Una chiave ferma riprova dopo 15 minuti; per cambiare l'attesa di una sola chiave basta scrivere i secondi in `logs_varianti/attesa_<provider>_<CHIAVE>`.
Lo script si ferma da solo alla data `FINE`, con i log in `logs_varianti/<provider>_<CHIAVE>.log`.

```bash
FINE="2027-01-31 18:00" setsid nohup bash src/esegui_varianti.sh > /dev/null 2>&1 &
wc -l outputs/test_{zs,fs}_*.jsonl          # avanzamento
python src/riassumi_varianti.py --aggiorna_relazione --aggiorna_slide   # CSV, Tabella 8, slide 9
```

## Addestrare i modelli

Serve una GPU (le nostre run: RTX 4060 da 8 GB). `train_it` e `val_it` si scaricano da Hugging Face al primo avvio; il test non entra mai nell'addestramento.
I valori predefiniti di `addestra_ft.py` sono quelli della relazione: 4 epoche, lr 3e-5, batch 32, `max_len` 384, early stopping con patience 2 su 2.000 frasi di validazione.

```bash
# una run del modello principale (~25 min) e la sua valutazione sulle 500 frasi
python src/addestra_ft.py --seed 0 --out modelli/ft_full_s0
python src/esegui_hf.py --modello modelli/ft_full_s0 --n 500 --out outputs/test_ft_n88400_s0.jsonl

bash src/griglia_ft.sh 4        # curva: 8 taglie × 3 seed (~2,5 h), salta le run già fatte
bash src/secondo_encoder.sh     # XLM-RoBERTa, 2 seed (~50 min l'una; micro-batch 8 × accumulo 4)

# i due BERT pubblici
python src/esegui_hf.py --modello nickprock/bert-italian-finetuned-ner --mappa_misc --n 500 \
    --out outputs/test_fine_tuned_nickprock.jsonl
python src/esegui_hf.py --modello osiria/bert-italian-cased-ner --n 500 \
    --out outputs/test_fine_tuned_osiria.jsonl
```

## Dati, relazione e slide

```bash
python src/crea_sottoinsieme.py           # data/test_subset.jsonl (già nel repository)
python src/crea_dev.py                    # data/dev_subset.jsonl (già nel repository)
python src/crea_esempi.py                 # src/esempi_few_shot.json (già nel repository)
python src/controlla_contaminazione.py    # nessuna frase del test in train_it o val_it (Sezione 2.3)

python src/compila_relazione.py           # report/relazione.md -> report/relazione.pdf
python src/compila_slide.py               # slide/slide.md -> slide/slide.pdf
```

Relazione e slide passano da Markdown a HTML a PDF con WeasyPrint, senza LaTeX; `--html` conserva anche l'HTML intermedio.
Gli altri script di `src/` sono i mattoni usati da quelli sopra: `bio.py` e `allinea.py` (da entità e JSON a tag BIO, Sezione 3.3), `valutazione.py` (metrica con seqeval), `controlla_bio.py`, `controlla_b_consecutivi.py` e `conta_entita.py` (controlli sul gold); `prova_zero_shot.py` e `valuta_prova.py` sono la prova iniziale sul formato della risposta (10 frasi, Sezione 2.2).
