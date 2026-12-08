# NER in italiano: prompting di LLM contro modelli fine-tuned

Progetto d'esame di Natural Language Processing (a.a. 2026/27, prof. Fabio Tamburini, Università di Bologna), punto xii della lista dei progetti.
Autori: Luigi Botrugno, Simone Samoggia.

Il progetto confronta, sul benchmark italiano di WikiNEuRal (500 frasi di test, 1.014 entità), tre famiglie di sistemi:

- **LLM guidati da prompt**: Gemini 3.1 Flash Lite e `gpt-oss-120b` su Groq, in zero-shot e few-shot;
- **BERT già fine-tuned disponibili su Hugging Face**: `nickprock/bert-italian-finetuned-ner` e `osiria/bert-italian-cased-ner`;
- **BERT italiano (`dbmdz/bert-base-italian-cased`) addestrato da noi** su WikiNEuRal, con una curva di apprendimento da 500 a 88.400 frasi e tre seed, più un secondo encoder multilingue (`xlm-roberta-base`, due seed).

La valutazione usa seqeval a livello di entità (match esatto), con varianti senza MISC, a match parziale e solo confini; gli intervalli di confidenza sono bootstrap e tengono conto della variabilità tra seed. La relazione è in `report/relazione.pdf` (sorgente `report/relazione.md`), le decisioni e i numeri raccolti durante il lavoro sono in `note.md`, la sintesi per l'orale in `presentazione_sintetica.md`.

## Risultati principali

F1 esatto sul benchmark di 500 frasi:

| Sistema | F1 |
|---|---|
| Groq `gpt-oss-120b`, zero-shot (300 frasi) | 0,866 |
| `osiria/bert-italian-cased-ner` | 0,877 |
| Groq `gpt-oss-120b`, few-shot (300 frasi) | 0,886 |
| Gemini 3.1 Flash Lite, zero-shot | 0,903 |
| Gemini 3.1 Flash Lite, few-shot | 0,912 |
| `xlm-roberta-base` ft WikiNEuRal (2 seed) | 0,9524 ± 0,0061 |
| `nickprock/bert-italian-finetuned-ner` | 0,967 |
| **BERT italiano ft WikiNEuRal (3 seed)** | **0,9695 ± 0,0025** |

Il BERT addestrato da noi eguaglia statisticamente il miglior modello pubblico (differenza +0,002, IC95% [−0,003; +0,008]) e supera il miglior prompt di 5,7 punti. La curva di apprendimento mostra che il fine-tuning supera il prompting già con circa 3.000–4.000 frasi e satura oltre le 44.000. XLM-RoBERTa resta sopra tutti i sistemi a prompting ma 1,7 punti sotto il BERT italiano: una parte del vantaggio dipende quindi dall'encoder, non solo dal paradigma.

## Installazione

Serve Python 3.15 (l'ambiente di riferimento usa Python 3.15.0 e `torch` 2.15.0 con CUDA 13.2).

```bash
python3 -m venv .venv
source .venv/bin/activate          # in fish: source .venv/bin/activate.fish
pip install -r requirements.txt
```

`requirements.txt` è generato dall'ambiente usato per gli esperimenti e include le dipendenze della valutazione, del fine-tuning e della compilazione della relazione (WeasyPrint).

Su una macchina senza GPU, `torch` va sostituito con la build CPU (circa 1 GB invece di 3–4 GB):

```bash
pip install --force-reinstall torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
```

La valutazione dei modelli già addestrati funziona su CPU; il fine-tuning su CPU è possibile ma impraticabile (le run della griglia richiedono una GPU da 8 GB).

## Struttura

| Percorso | Contenuto |
|---|---|
| `data/test_subset.jsonl` | 500 frasi di test (seed 42, ordine casuale: ogni prefisso è un campione casuale) |
| `data/dev_subset.jsonl` | 50 frasi di sviluppo da `val_it` (seed 7) |
| `src/` | script di esecuzione, valutazione, addestramento e figure |
| `src/esempi_few_shot.json` | otto esempi few-shot da `train_it` (seed 11) |
| `src/prompt_variants.json` | piano delle varianti di prompt per la Sezione 5.7 |
| `outputs/` | risposte di tutte le run, una riga JSONL per frase |
| `risultati/griglia.csv`, `griglia_riassunto.csv` | curva di apprendimento, 8 taglie × 3 seed |
| `risultati/seed.csv`, `seed_xlmr.csv` | metriche per seed del BERT e di XLM-RoBERTa |
| `risultati/stato/` | stato di ogni run di fine-tuning (epoca migliore, F1 di validazione, tempi) |
| `report/` | relazione Markdown/PDF, figure e foglio di stile |
| `slide/` | slide 16:9 (PDF), sorgente Markdown, stile e note per l'esposizione |
| `logs_ft/`, `modelli/` | log e checkpoint di addestramento (esclusi da git) |
| `note.md` | diario delle decisioni e dei risultati |
| `handoff_simone.md` | istruzioni operative per la Sezione 5.7 |
| `presentazione_sintetica.md` | sintesi per l'esame orale |

## Riprodurre i risultati senza chiavi API

Le risposte dei modelli sono già in `outputs/`, quindi valutazioni, bootstrap e figure si rifanno senza chiamare nessuna API.
`--n` indica quante frasi (a partire dalla prima) usare: 500 per Gemini, BERT e fine-tuning, 300 per Groq.

```bash
# metriche di una run (match esatto, senza MISC, diagnostica dell'allineamento)
PYTHONPATH=src python src/valuta_run.py outputs/test_ft_n88400_s0.jsonl --n 500

# match esatto, parziale e solo confini
PYTHONPATH=src python src/match_parziale.py outputs/test_ft_n88400_s0.jsonl --n 500

# intervalli di confidenza sulla media dei seed e differenze dai baseline
PYTHONPATH=src python src/bootstrap_multiseed.py \
    outputs/test_ft_n88400_s{0,1,2}.jsonl \
    --baseline outputs/test_fine_tuned_nickprock.jsonl \
               outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl \
               outputs/test_few_shot_gemini-3.1-flash-lite.jsonl \
               outputs/test_fine_tuned_osiria.jsonl

# confronto bootstrap tra singole run (300 frasi per Groq)
PYTHONPATH=src python src/bootstrap.py \
    outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl \
    outputs/test_few_shot_gemini-3.1-flash-lite.jsonl --n 500

# categorie di errore
PYTHONPATH=src python src/analisi_errori.py outputs/test_ft_n88400_s0.jsonl --esempi 5

# entità del gold trovate da tutti, da alcuni o da nessuno dei sei sistemi
PYTHONPATH=src python src/errori_condivisi.py
PYTHONPATH=src python src/errori_condivisi.py --senza_xlmr   # Tabella 11, cinque sistemi

# tabelle riassuntive della griglia e dei seed
PYTHONPATH=src python src/riassumi_griglia.py
PYTHONPATH=src python src/riassumi_seed.py outputs/test_ft_n88400_s{0,1,2}.jsonl
PYTHONPATH=src python src/riassumi_seed.py --out risultati/seed_xlmr.csv outputs/test_ft_xlmr_s{0,1}.jsonl

# figure della relazione
PYTHONPATH=src python src/figura_curva.py
PYTHONPATH=src python src/figura_encoder.py
PYTHONPATH=src python src/figura_errori.py
```

File di output principali: `test_zero_shot_*` e `test_few_shot_*` per Gemini e Groq, `test_fine_tuned_nickprock.jsonl`, `test_fine_tuned_osiria.jsonl`, `test_ft_n{TAGLIA}_s{SEED}.jsonl` per la curva (`TAGLIA` ∈ 500, 1000, 2000, 5000, 10000, 20000, 44000, 88400) e `test_ft_xlmr_s{0,1}.jsonl` per XLM-RoBERTa.

## Rifare le run con le chiavi API

Crea un file `.env` nella cartella principale, con le tue chiavi (non va mai committato):

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
```

```bash
# Gemini (livello gratuito: 15 richieste al minuto, 500 al giorno)
python src/esegui.py --provider gemini --modello gemini-3.1-flash-lite \
    --prompt zero_shot --dati data/test_subset.jsonl --n 500 \
    --out outputs/nuova_run.jsonl

# Groq (livello gratuito: 200.000 token al giorno; per il few-shot usare --pausa 7)
python src/esegui.py --provider groq --modello openai/gpt-oss-120b \
    --prompt few_shot --dati data/test_subset.jsonl --n 300 --pausa 7 \
    --out outputs/nuova_run_groq.jsonl
```

`esegui.py` salva una riga per frase e, se viene interrotto, riprende da dove si era fermato rilanciando lo stesso comando.
I prompt sono in `src/prompts.py`: `zero_shot` e `few_shot`, più le varianti della Sezione 5.7 (`zs_parafrasi1`–`3`, `zs_pretty`, `fs_pretty`, `fs_ordine2`), costruite dai testi di `src/prompt_variants.json`. I limiti dei livelli gratuiti e i nomi dei modelli si riferiscono a novembre 2026 e possono cambiare.

### Varianti di prompt (Sezione 5.7)

```bash
# tutte le varianti sulle prime 300 frasi, in background, con ripresa automatica (log in logs_varianti/)
setsid nohup bash src/esegui_varianti.sh > /dev/null 2>&1 &
# F1, confronti con il prompt base, risultati/varianti.csv, Tabella 8 e tabella della slide
python src/riassumi_varianti.py --aggiorna_relazione --aggiorna_slide
```

## Addestrare i modelli

I dataset `train_it` (88.400 frasi) e `val_it` (11.050) sono scaricati da Hugging Face (`Babelscape/wikineural`) al primo avvio; il test da 500 frasi è già in `data/test_subset.jsonl` e non viene mai usato in addestramento.

```bash
# modello principale (BERT italiano, 4 epoche, lr 3e-5, batch 32, max_len 384)
python src/addestra_ft.py --n_train 0 --n_val 2000 --epoche 4 --lr 3e-5 \
    --batch 32 --max_len 384 --seed 0 --patience 2 \
    --out modelli/ft_full_s0

# XLM-RoBERTa non entra in 8 GB con batch 32: micro-batch 8 e accumulo 4
python src/addestra_ft.py --modello xlm-roberta-base --n_train 0 --n_val 2000 \
    --epoche 4 --lr 3e-5 --batch 8 --accum 4 --max_len 384 \
    --seed 0 --patience 2 --out modelli/ft_xlmr_s0
```

`addestra_ft.py` seleziona l'epoca migliore sulla validazione (F1 seqeval), salva il checkpoint in formato Hugging Face e lascia lo stato in `modelli/*/stato.json`. La valutazione si fa con `esegui_hf.py`:

```bash
python src/esegui_hf.py --modello modelli/ft_full_s0 --n 500 --out outputs/test_ft_n88400_s0.jsonl
python src/esegui_hf.py --modello nickprock/bert-italian-finetuned-ner --mappa_misc --n 500 \
    --out outputs/test_fine_tuned_nickprock.jsonl
python src/esegui_hf.py --modello osiria/bert-italian-cased-ner --n 500 \
    --out outputs/test_fine_tuned_osiria.jsonl
```

Gli script bash riproducono l'intera griglia e il secondo encoder, saltando le run già presenti e cancellando i checkpoint dopo l'inferenza:

```bash
bash src/griglia_ft.sh 4          # 8 taglie × 3 seed, 4 epoche (~2,5 h su GPU da 8 GB)
bash src/secondo_encoder.sh       # XLM-RoBERTa, 2 seed (~50 min per run)
```

## Ricreare i dati

```bash
python src/crea_sottoinsieme.py   # data/test_subset.jsonl e src/indici_sottoinsieme.json
python src/crea_dev.py            # data/dev_subset.jsonl
python src/crea_esempi.py         # src/esempi_few_shot.json
python src/controlla_contaminazione.py   # nessuna frase del test in train_it o val_it (Sezione 2.3)
```

Gli script di creazione dei dati richiedono la connessione a Hugging Face e non sono necessari per riprodurre i risultati, perché i file generati sono già nel repository.

## Ricompilare la relazione

```bash
python src/compila_relazione.py           # report/relazione.md -> report/relazione.pdf
python src/compila_relazione.py --html    # conserva anche report/relazione.html
```

La pipeline è Markdown → HTML → PDF con WeasyPrint (niente LaTeX). WeasyPrint richiede le librerie di sistema Pango/Cairo; su Fedora: `sudo dnf install pango cairo gdk-pixbuf2`. Le figure sono cercate in `report/` e possono essere PDF o PNG.

Le slide si compilano con lo stesso approccio (16:9, una slide per blocco separato da `---`):

```bash
python src/compila_slide.py            # slide/slide.md -> slide/slide.pdf
python src/compila_slide.py --html     # conserva anche slide/slide.html
```

Il testo da dire, i tempi e le domande probabili sono in `slide/note_orali.md`.

## Script principali

- `bio.py`, `allinea.py`: conversione tra tag ed entità, e dall'output testuale degli LLM ai tag BIO (regole nella Sezione 3.3 della relazione).
- `valutazione.py`: metrica a livello di entità con seqeval.
- `valuta_run.py`, `match_parziale.py`, `bootstrap.py`, `bootstrap_multiseed.py`, `analisi_errori.py`, `errori_condivisi.py`: valutazione, intervalli di confidenza e analisi degli errori.
- `addestra_ft.py`, `griglia_ft.sh`, `secondo_encoder.sh`: fine-tuning, curva di apprendimento, XLM-RoBERTa.
- `esegui.py`, `esegui_hf.py`: run degli LLM via API e dei modelli Hugging Face in locale.
- `riassumi_griglia.py`, `riassumi_seed.py`, `figura_*.py`: tabelle e figure della relazione.
- `controlla_bio.py`, `controlla_b_consecutivi.py`, `conta_entita.py`: controlli sul gold; `controlla_contaminazione.py`: sovrapposizioni tra test, training e validazione.
- `compila_relazione.py`, `compila_slide.py`: compilazione della relazione e delle slide in PDF.

## Note sulla riproducibilità

- Le run di fine-tuning usano tre seed (0, 1, 2) per il BERT e due (0, 1) per XLM-RoBERTa; le metriche riportate sono medie ± deviazione standard tra seed, non il risultato di una singola run.
- Il test da 500 frasi contiene solo frasi con almeno un'entità, quindi l'F1 di test è sistematicamente più alto di 1,5–3 punti rispetto alla validazione, che è un campione senza filtro. Le decisioni di modello sono prese solo sulla validazione.
- Il gold contiene un piccolo numero di annotazioni incoerenti (due entità MISC che iniziano con `I-`, cinque coppie `B-`/`B-` adiacenti); il tetto stimato di F1 è circa 0,993.
- Le run Groq usano 300 frasi perché la quota gratuita non consente le 500; i confronti con le altre famiglie sul sottoinsieme da 300 sono in `report/relazione.md`.
