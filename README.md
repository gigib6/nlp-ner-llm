# NER in italiano: prompting di LLM contro modelli fine-tuned

Progetto d'esame di Natural Language Processing (a.a. 2026/27, prof. Fabio Tamburini, Università di Bologna), punto xii della lista dei progetti.
Autori: Luigi Botrugno, Simone Samoggia.

Il progetto confronta due LLM (Gemini 3.1 Flash Lite e gpt-oss-120b su Groq), in zero-shot e few-shot, con due modelli BERT già fine-tuned
(Hugging Face) sul test italiano di WikiNEuRal. La relazione è in `report/`; le decisioni e i numeri raccolti durante il lavoro sono in `note.md`.

## Installazione

Serve Python 3.14 (le versioni in `requirements.txt` sono quelle di Python 3.14). `torch` è nella versione per CPU e pesa circa 1 GB.

```bash
python3 -m venv .venv
source .venv/bin/activate          # in fish: source .venv/bin/activate.fish
pip install -r requirements.txt
```

## Struttura

| Percorso | Contenuto |
|---|---|
| `data/test_subset.jsonl` | 500 frasi di test (seed 42, ordine casuale: ogni prefisso è un campione casuale) |
| `data/dev_subset.jsonl` | 50 frasi di sviluppo da `val_it` (seed 7) |
| `src/esempi_few_shot.json` | otto esempi few-shot da `train_it` (seed 11) |
| `src/indici_sottoinsieme.json` | indici delle 500 frasi nel test originale |
| `outputs/` | risposte grezze di tutte le run (una riga per frase) |
| `report/` | relazione finale |
| `note.md` | diario delle decisioni e dei risultati |

## Riprodurre i risultati senza chiavi API

Le risposte dei modelli sono già in `outputs/`, quindi le valutazioni si rifanno senza chiamare nessuna API.
`--n` indica quante frasi (a partire dalla prima) usare: 500 per Gemini e BERT, 300 per Groq.

```bash
# metriche di una run (match esatto, senza MISC, diagnostica dell'allineamento)
python src/valuta_run.py outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl --dati data/test_subset.jsonl --n 500

# match esatto, parziale e solo confini
python src/match_parziale.py outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl outputs/test_few_shot_gemini-3.1-flash-lite.jsonl --n 500

# intervalli di confidenza e differenze tra sistemi (bootstrap)
python src/bootstrap.py outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl outputs/test_few_shot_gemini-3.1-flash-lite.jsonl --n 500

# categorie di errore
python src/analisi_errori.py outputs/test_few_shot_gemini-3.1-flash-lite.jsonl --esempi 5

# entità del gold trovate da tutti, da alcuni o da nessuno dei quattro sistemi
python src/errori_condivisi.py
```

File di output disponibili: `test_zero_shot_gemini-3.1-flash-lite.jsonl`, `test_few_shot_gemini-3.1-flash-lite.jsonl`,
`test_zero_shot_groq-gpt-oss-120b.jsonl`, `test_few_shot_groq-gpt-oss-120b.jsonl`,
`test_fine_tuned_nickprock.jsonl`, `test_fine_tuned_osiria.jsonl`.

## Rifare le run (servono le chiavi API)

Crea un file `.env` nella cartella principale, con le tue chiavi (non va mai committato):

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
```

```bash
# Gemini (livello gratuito: 15 richieste al minuto, 500 al giorno)
python src/esegui.py --provider gemini --modello gemini-3.1-flash-lite --prompt zero_shot --dati data/test_subset.jsonl --n 500 --out outputs/nuova_run.jsonl

# Groq (livello gratuito: 200.000 token al giorno; per il few-shot usare --pausa 7)
python src/esegui.py --provider groq --modello openai/gpt-oss-120b --prompt few_shot --dati data/test_subset.jsonl --n 300 --pausa 7 --out outputs/nuova_run_groq.jsonl

# modelli BERT (in locale, su CPU, circa 40 secondi per 500 frasi)
python src/esegui_hf.py --modello osiria/bert-italian-cased-ner --n 500 --out outputs/nuova_run_hf.jsonl
python src/esegui_hf.py --modello nickprock/bert-italian-finetuned-ner --mappa_misc --n 500 --out outputs/nuova_run_nickprock.jsonl
```

`esegui.py` salva una riga per frase e, se viene interrotto, riprende da dove si era fermato rilanciando lo stesso comando.
I prompt sono in `src/prompts.py` (`zero_shot` e `few_shot`). I limiti dei livelli gratuiti e i nomi dei modelli si riferiscono a ottobre 2026 e possono cambiare.

## Ricreare i dati

```bash
python src/crea_sottoinsieme.py   # data/test_subset.jsonl e src/indici_sottoinsieme.json
python src/crea_dev.py            # data/dev_subset.jsonl
python src/crea_esempi.py         # src/esempi_few_shot.json
```

## Script principali

- `bio.py`, `allinea.py`: conversione tra tag e entità, e dall'output testuale degli LLM ai tag BIO (regole descritte nella sezione 3.3 della relazione).
- `valutazione.py`: metrica a livello di entità con seqeval.
- `valuta_run.py`, `match_parziale.py`, `bootstrap.py`, `analisi_errori.py`, `errori_condivisi.py`: valutazione e analisi degli errori.
- `controlla_bio.py`, `controlla_b_consecutivi.py`, `conta_entita.py`: controlli sul gold.

## Lavorare in due

Prima di cominciare `git pull`, dopo aver finito `git commit` e `git push`. Non committare `.env` né file con chiavi.
