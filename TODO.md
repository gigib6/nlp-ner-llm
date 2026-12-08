# TODO — Sezione 5.7 e consegna

Checklist comune a Simo e Gigi. Le voci fatte sono spuntate e barrate; tra parentesi quadre chi se ne occupa.
Aggiornato al 7 dicembre 2026, ore 18:20. Invio della relazione: **10 dicembre**.

## Fatto

### Sezione 5.7

- [x] ~~Varianti aggiunte in `src/prompts.py`: `zs_parafrasi1-3` (testi da `src/prompt_variants.json`), `zs_pretty`, `fs_pretty`, `fs_ordine2`; `zero_shot` e `few_shot` verificati identici byte per byte~~
- [x] ~~Ordine degli esempi mescolato con seed 999 (`fs_ordine2`, nel codice invece che in un file `esempi_few_shot_ordine2.json`)~~
- [x] ~~«Ordine esempi 1» riconosciuto come identico al prompt base: diventa la ripetizione del base~~
- [x] ~~Run lanciate con `src/esegui_varianti.sh`: due code in parallelo, ripresa automatica, stop il 9 dicembre alle 18~~
- [x] ~~Coda di Groq riordinata: prima tutte le formulazioni zero-shot, poi il few-shot~~
- [x] ~~Groq zero-shot, parafrasi 1: F1 0,872, +0,6 [−0,5; +1,6] sul base~~
- [x] ~~Groq zero-shot, formato pretty (JSON indentato): F1 0,875, +0,9 [−0,4; +2,3] sul base~~
- [x] ~~Valutazione con la stessa funzione di tutti gli altri risultati: `src/riassumi_varianti.py` (F1, confronto bootstrap con il base, entità scartate, righelli sulle 300 frasi, CSV, Tabella 8 nella relazione e nella slide)~~
- [x] ~~Bozza della §5.7 in `report/relazione.md`: metodo, righelli, tabella, effetto sull'allineatore, limiti~~
- [x] ~~Slide 16 «Il divario dipende dal prompt?» e note per l'orale (non committate)~~
- [x] ~~Chiavi API solo in `.env`, escluso da git (la chiave Groq si chiama `GROQ_API_KEY`, con la Q)~~
- [x] ~~Stesse 300 frasi per tutte le varianti, temperatura 0, un solo campione di esempi (seed 11)~~

### Revisione e pulizia

- [x] ~~Revisione di tutto il progetto: numeri ricalcolati dagli output, tutti tornano; i numeri sospetti sono stati segnalati e corretti su un branch separato~~
- [x] ~~Correzioni 1–11 della revisione (commit `52d548d`)~~
- [x] ~~Script del controllo di contaminazione e nota sulla frase 722 nella §2.3 (commit `3313f58`)~~
- [x] ~~Richieste di Gigi: via `relazione/` e `docx_a_md.py`, tolta l'ultima slide, ds scritta 0,0025 (commit `ae298d6`)~~
- [x] ~~Pulizia: script di prova, `relazione.html`, `report/archivio/`, output duplicato (commit `402ed54` + correttivo `ee0ede1`)~~
- [x] ~~Branch `correzioni-revisione` pushato su GitHub~~
- [x] ~~Guida illustrata del progetto (https://claude.ai/artifact/1N5jcMFH1NavWEBKXBgFG1)~~

## Da fare

### Sezione 5.7 [Simo]

- [ ] Output delle varianti in `outputs/` (un JSONL per variante e provider, prime 300 frasi)
  - [x] ~~Groq zero-shot: parafrasi 1, 2, 3 e JSON indentato~~
  - [x] ~~Gemini zero-shot: parafrasi 1 e 2~~
  - [ ] Gemini zero-shot, parafrasi 3 (ferma a 103/300 per la quota: finisce il 9 mattina dopo le 9)
  - [ ] Gemini few-shot, ripetizione del base
  - [ ] Groq few-shot, ripetizione del base (ferma a 47/300)
  - [ ] Se resta quota: Gemini zero-shot JSON indentato e ordine esempi 2, Groq few-shot JSON indentato; altrimenti «–»

### Run da continuare con le chiavi di Gigi [Gigi]

Lo script riprende da solo dai file parziali già sul branch (Gemini parafrasi 3 a 103/300, Groq ripetizione a 47/300).
Ordine delle code: Gemini parafrasi 3 → ripetizione few-shot → JSON indentato zero-shot → ordine esempi 2 → JSON indentato few-shot; Groq ripetizione few-shot → JSON indentato few-shot.

```bash
git pull                                  # branch correzioni-revisione
# in .env: GEMINI_API_KEY e GROQ_API_KEY (con la Q) di Gigi
setsid nohup bash src/esegui_varianti.sh > /dev/null 2>&1 &
viddy -n 10 'wc -l outputs/test_*_gemini.jsonl outputs/test_*_groq.jsonl'   # avanzamento
tail -f logs_varianti/gemini.log                                              # errori e pause
```

Se si ferma per quota o per errori 503 riprova da solo ogni 15 minuti; si ferma comunque il 9 dicembre alle 18.
Prima di spegnere, controllare che i file siano integri; a fine giornata committare i `.jsonl` in `outputs/` e pushare.
Le run devono girare su un solo PC alla volta: due script sullo stesso file scriverebbero le stesse frasi due volte.
- [x] ~~8 dicembre mattina: controllare le run (Gemini ripartito, niente fatturazione)~~
- [ ] `risultati/varianti.csv` definitivo (`variante,provider,configurazione,f1_esatto`, generato da `riassumi_varianti.py`)
- [ ] Tabella 8 definitiva in `report/relazione.md` e tabella della slide 16 (`riassumi_varianti.py --aggiorna_relazione --aggiorna_slide`)
- [ ] Completare i due segnaposto «[DA COMPLETARE…]» della §5.7 con i numeri finali e la conclusione (confronto con la ds tra seed, 0,005, e con il divario, 0,067)
- [ ] Completare la slide 16 e la risposta sulla robustezza in `slide/note_orali.md`
- [ ] Una riga in `note.md` con cosa è stato fatto e i numeri
- [ ] Ricompilare relazione e slide
- [ ] Nel commit della §5.7, nella relazione toccare solo Tabella 8 e §5.7
- [ ] Un solo commit sul branch `correzioni-revisione`, controllando prima `git branch --show-current` e `git diff --cached --stat`:

```bash
.venv/bin/python src/riassumi_varianti.py --aggiorna_relazione --aggiorna_slide
.venv/bin/python src/compila_relazione.py
.venv/bin/python src/compila_slide.py
git add src/prompts.py src/esegui_varianti.sh src/riassumi_varianti.py \
        outputs/test_zs_* outputs/test_fs_* risultati/varianti.csv \
        report/relazione.md report/relazione.pdf \
        slide/slide.md slide/slide.pdf slide/note_orali.md note.md TODO.md
git commit -m "Robustezza dei prompt: varianti, Tabella 8 e Sezione 5.7"
```

Non includere `logs_ft/`, `logs_varianti/`, `modelli/`, `.venv/`, `.env`.

### Revisione e consegna

- [ ] [Gigi] Rileggere il branch `correzioni-revisione`
- [ ] [Simo] A branch finito, unirlo a `master` (il merge di Gigi del 7 dicembre è stato annullato; il suo commit è salvato in locale nel branch `recupero-71cc6bf`)
- [x] ~~[Simo] Togliere il riferimento Wolf et al. 2020 duplicato in bibliografia (errore della correzione 5)~~ (commit `856c78b`)
- [ ] [Simo] README: «I tre script richiedono…» → «Gli script di creazione dei dati richiedono…» (sono quattro)
- [ ] [Simo] Aggiungere in `note.md` il riepilogo del 7 dicembre (testo di Gigi nel commit `71cc6bf`)
- [ ] [Gigi] Se Gemini riparte: eseguire parte delle varianti Gemini con la propria chiave (si dividono i file per non andare in conflitto)
- [ ] [Gigi] Rileggere la §5.7
- [ ] [Simo] Leggere tutta la relazione
- [ ] [Simo e Gigi] Decidere se tenere `handoff_simone.md` e `TODO.md` nella versione consegnata
- [ ] [Simo e Gigi] Verificare ciascuno la propria iscrizione su Almaesami per l'appello del 17 dicembre
- [ ] [Simo e Gigi] Prepararsi all'orale: 22 slide, tempi e domande probabili in `slide/note_orali.md` (la slide 16 è la §5.7)

### Calendario

- [x] ~~20 novembre: conferma di inizio della §5.7~~ (superata)
- [x] ~~30 novembre: run finite~~ (superata; ora le run girano fino al 9 dicembre alle 18)
- [x] ~~5 dicembre: §5.7 scritta e committata~~ (superata; ora il 9 dicembre pomeriggio)
- [ ] 9 dicembre pomeriggio: numeri finali, §5.7 completa, PDF, commit, rilettura di Gigi
- [ ] 10 dicembre: invio al professore [chi lo invia?]
- [ ] 17 dicembre: appello
