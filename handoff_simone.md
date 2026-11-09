# Handoff a Simone — §5.7 Robustezza dei prompt

Questo file contiene tutto quello che serve per chiudere la parte mancante della relazione. La parte sperimentale di Luigi (griglia, 3 seed, XLM-RoBERTa, bootstrap, analisi errori) è chiusa e committata.

## Stato della relazione

- Sorgente: `report/relazione.md`, PDF: `report/relazione.pdf` (24 pagine, si compila con `src/compila_relazione.py`)
- Sezioni 1–8 scritte. Restano da riempire **solo** la Tabella 8 e la §5.7.
- Tabella 8 ha sette righe con `[F1]` da sostituire.
- I numeri base sulle 300 frasi sono già in Tabella 8 e in Tabella 4: non vanno rifatti.

## Cosa devi produrre

1. Gli output delle varianti di prompt in `outputs/` (JSONL, un file per variante e provider).
2. Un file `risultati/varianti.csv` con una riga per variante e l'F1 esatto sulle stesse 300 frasi.
3. La **Tabella 8** compilata in `report/relazione.md`.
4. La **§5.7** scritta (3–4 paragrafi sotto la tabella), con il confronto tra varianza delle varianti e varianza tra seed del fine-tuning.
5. Una riga in `note.md` con quello che hai fatto e i numeri.

## Regole

- Non modificare nient'altro in `report/relazione.md` oltre a Tabella 8 e §5.7. Se trovi un numero sospetto, segnalalo invece di cambiarlo.
- Non committare chiavi API: restano nel tuo `.env` (già in `.gitignore`).
- Stesse 300 frasi per tutte le varianti (`data/test_subset.jsonl`, prime 300, seed 42).
- Temperatura 0, un solo campione di esempi few-shot (seed 11), come nelle run già fatte.

## Come eseguire una variante

`src/esegui.py` accetta `--prompt` tra le chiavi di `PROMPTS` in `src/prompts.py`. Oggi esistono solo `zero_shot` e `few_shot`. Per le varianti:

1. Apri `src/prompt_variants.json`: contiene i testi già pronti delle tre parafrasi e le istruzioni per ordine esempi e formato.
2. Aggiungi in `src/prompts.py` una voce per ogni variante, per esempio:

```python
PROMPTS["zs_parafrasi1"] = """...testo da prompt_variants.json..."""
```

Per il few-shot con ordine diverso: crea `src/esempi_few_shot_ordine2.json` (stessi 8 esempi, ordine mescolato, seed 999) e costruisci la variante come `ZERO_SHOT + "\n\nEsempi:\n\n" + blocco`, come già fa `prompts.py`.

3. Lancia una run (esempio Gemini, zero-shot, parafrasi 1):

```bash
.venv/bin/python src/esegui.py --provider gemini --modello gemini-3.1-flash-lite \
    --prompt zs_parafrasi1 --dati data/test_subset.jsonl --n 300 \
    --out outputs/test_zs_parafrasi1_gemini.jsonl
```

Groq:

```bash
.venv/bin/python src/esegui.py --provider groq --modello openai/gpt-oss-120b \
    --prompt zs_parafrasi1 --dati data/test_subset.jsonl --n 300 \
    --out outputs/test_zs_parafrasi1_groq.jsonl
```

`esegui.py` riprende da dove si era fermato se il file di output esiste già: puoi interrompere e rilanciare senza perdere richieste.

4. Valuta (stesse 300 frasi, stessa funzione di tutti gli altri risultati):

```bash
PYTHONPATH=src .venv/bin/python src/valuta_run.py outputs/test_zs_parafrasi1_gemini.jsonl --n 300
```

Prendi l'F1 esatto e mettilo in `risultati/varianti.csv` con colonne: `variante,provider,configurazione,f1_esatto`.

## Quota e piano realistico

| Provider | Limite | Conseguenza |
|---|---|---|
| Gemini 3.1 Flash Lite | 500 richieste/giorno, 15/min | 300 frasi = 1 run al giorno |
| Groq gpt-oss-120b | 200k token/giorno, 30/min | 1–2 run al giorno |

Piano minimo che riempie tutte le righe della Tabella 8 senza sprecare quota:

| Giorno | Run |
|---|---|
| 1 | Gemini zero parafrasi 1; Groq zero parafrasi 1 |
| 2 | Gemini zero parafrasi 2 |
| 3 | Gemini zero parafrasi 3 |
| 4 | Gemini few ordine 2; Groq few ordine 1 |
| 5 | Gemini zero formato pretty |
| 6 | Gemini few formato pretty |
| 7 | Groq zero e few formato pretty |

Una run Gemini da 300 frasi consuma 300 delle 500 richieste giornaliere: non accodare due run Gemini nello stesso giorno.

Se la quota non basta, priorità: **3 parafrasi zero-shot Gemini** > **formato pretty Gemini** > **ordine esempi** > **tutto su Groq**. Le celle che non riesci a fare si lasciano `–` nella tabella, come è già impostato.

## Cosa scrivere nella §5.7

La struttura è già nel file: sotto la tabella c'è un paragrafo che descrive l'esperimento. Devi sostituire le tre frasi generiche con i risultati. Il punto da dimostrare è:

- **varianza tra varianti** = differenza tra l'F1 più alto e quello più basso della stessa configurazione (per esempio le tre parafrasi zero-shot Gemini);
- confrontala con la **deviazione standard tra seed del fine-tuning**, che è **0,0025**;
- confrontala con il **divario prompting vs fine-tuning**, che è **5,7 punti** (0,970 contro 0,912).

Le tre conclusioni possibili:

1. varianza ≲ 0,01 → il divario è solido, la formulazione non lo spiega (esito atteso).
2. varianza 0,01–0,03 → una parte del divario è dovuta al prompt, va dichiarato.
3. varianza ≳ 0,05 → il confronto principale va ridimensionato.

Scrivi anche due limiti: un solo campione di esempi, una sola persona che ha scritto i prompt, 300 frasi invece di 500.

## Scadenza e fallback

- **20 novembre**: conferma che hai iniziato. Se non riesci, si taglia la §5.7 e la Tabella 8 e si consegna senza (24 pagine restano sopra il minimo di 10).
- **30 novembre**: run finite, `varianti.csv` e Tabella 8 pronte.
- **5 dicembre**: §5.7 scritta e committata. Poi revisione incrociata: tu leggi tutta la relazione, Luigi rilegge la tua sezione.
- **10 dicembre**: invio al professore.

## Commit

Un commit solo per la tua parte, quando outputs, CSV, Tabella 8 e §5.7 sono pronti:

```bash
git add outputs/test_*parafrasi* outputs/test_*pretty* outputs/test_*ordine* \
        risultati/varianti.csv report/relazione.md report/relazione.pdf note.md
git commit -m "Robustezza dei prompt: varianti, Tabella 8 e Sezione 5.7"
```

Non includere `logs_ft/`, `modelli/`, `.venv/`, `.env`.
