# TODO — Sezione 5.7 e consegna

Checklist comune a Simo e Gigi. Le voci fatte sono spuntate e barrate; tra parentesi quadre chi se ne occupa.
Aggiornato all'8 dicembre 2026, ore 19:30. La relazione si consegna **in inglese**; invio: **10 dicembre**.

## Fatto

### Sezione 5.7

- [x] ~~Varianti in `src/prompts.py`: `zs_parafrasi1-3` (testi da `src/prompt_variants.json`), `zs_pretty`, `fs_pretty`, `fs_ordine2` (esempi mescolati con seed 999); `zero_shot` e `few_shot` verificati identici byte per byte~~
- [x] ~~«Ordine esempi 1» riconosciuto come identico al prompt base: diventa la ripetizione del base~~
- [x] ~~Run con `src/esegui_varianti.sh` (due code in parallelo, ripresa automatica, stop il 9 dicembre alle 18) e riepilogo con `src/riassumi_varianti.py` (F1, bootstrap contro il base, entità scartate, CSV, Tabella 8)~~
- [x] ~~Stesse 300 frasi per tutte le varianti, temperatura 0, un solo campione di esempi (seed 11)~~
- [x] ~~Groq completo, sulle 300 frasi (base zero-shot 0,866, few-shot 0,886):~~
  - [x] ~~zero-shot: parafrasi 1 0,872, parafrasi 2 0,883 (+1,7, significativa), parafrasi 3 0,844 (−2,2, significativa), JSON indentato 0,875~~
  - [x] ~~few-shot: ripetizione del base 0,884 (−0,2: il modello non è cambiato da ottobre), JSON indentato 0,878~~
- [x] ~~Gemini zero-shot (base 0,898): parafrasi 1 0,885 (−1,4, significativa), parafrasi 2 0,900~~
- [x] ~~Bozza della §5.7 (ora in inglese): metodo, righelli, Tabella 8, risultati di Groq, effetto sull'allineatore, limiti~~
- [x] ~~Confronto omogeneo tra prompt e seed: max − min con max − min (0,039 contro 0,010), ds con ds (0,015 contro 0,005), cioè 3–4 volte (commit `29f7a36`)~~
- [x] ~~Slide «Prompt robustness» (slide 9 delle 15) e note orali~~
- [x] ~~Chiavi API solo in `.env`, escluso da git (la chiave Groq si chiama `GROQ_API_KEY`, con la Q)~~

### Revisione, traduzione e pulizia

- [x] ~~Revisione di tutto il progetto: numeri ricalcolati dagli output, tutti tornano; correzioni 1–11 (commit `52d548d`)~~
- [x] ~~Script del controllo di contaminazione e nota sulla frase 722 nella §2.3 (commit `3313f58`)~~
- [x] ~~Richieste di Gigi: via `relazione/` e `docx_a_md.py`, tolta l'ultima slide, ds scritta 0,0025 (commit `ae298d6`)~~
- [x] ~~Pulizia: script di prova, `relazione.html`, `report/archivio/`, output duplicato (commit `402ed54` + correttivo `ee0ede1`)~~
- [x] ~~Riferimento Wolf et al. 2020 duplicato tolto (commit `856c78b`)~~
- [x] ~~[Gigi] Relazione, slide (ridotte a 15), note orali e figure tradotte in inglese; colori Alma Mater nelle slide~~
- [x] ~~Branch `correzioni-revisione` unito a `master` con la versione inglese (commit `4fe8450`); da lì ogni commit va su entrambi~~
- [x] ~~Ridondanze tolte dalla relazione e §9 sulla riproducibilità eliminata: 24 pagine (commit `86b210b`)~~
- [x] ~~README: comandi delle varianti di prompt e frase «Gli script di creazione dei dati richiedono…»~~
- [x] ~~Font Carlito installato sul PC di Simo: le slide si ricompilano uguali a quelle di Gigi (commit `c72b67f`)~~
- [x] ~~Guida illustrata del progetto (https://claude.ai/artifact/1N5jcMFH1NavWEBKXBgFG1)~~

## Da fare

### Sezione 5.7 [Simo]

Le run girano sul PC di Simo con le **chiavi API di Gigi** nel `.env` (quelle di Simo sono commentate sotto). Solo la coda di Gemini è ancora attiva; quella di Groq è finita.

- [ ] Gemini zero-shot, parafrasi 3 (in corso: 208/300, lenta per gli errori 503 di Google)
- [ ] Gemini few-shot, ripetizione del base (in coda dopo la parafrasi 3)
- [ ] Se resta quota: Gemini zero-shot JSON indentato e ordine esempi 2; altrimenti «–»
- [ ] 9 dicembre mattina: se la quota Gemini di Gigi è finita, rimettere le chiavi di Simo nel `.env` e rilanciare lo script (riprende dai file)
- [ ] Adeguare `src/riassumi_varianti.py` alla relazione e alle slide in inglese (intestazione della Tabella 8 ed etichette della slide)
- [ ] Tabella 8 e tabella della slide definitive (`riassumi_varianti.py --aggiorna_relazione --aggiorna_slide`)
- [ ] Completare il segnaposto «[TO BE COMPLETED…]» della §5.7: dispersione finale di Gemini, esito della ripetizione, frase sui confronti multipli
- [ ] Riscrivere il limite «a model update would be confused…»: per Groq la ripetizione lo esclude
- [ ] Aggiornare il paragrafo della §5.7 nelle conclusioni (§8), la slide 9 e le note orali con i numeri finali
- [ ] Una riga in `note.md` con cosa è stato fatto e i numeri
- [ ] Ricompilare relazione e slide, poi commit e push **su branch e master**, controllando prima `git branch --show-current` e `git diff --cached --stat`:

```bash
.venv/bin/python src/riassumi_varianti.py --aggiorna_relazione --aggiorna_slide
.venv/bin/python src/compila_relazione.py
.venv/bin/python src/compila_slide.py
git add outputs/test_zs_* outputs/test_fs_* risultati/varianti.csv \
        report/relazione.md report/relazione.pdf \
        slide/slide.md slide/slide.pdf slide/note_orali.md note.md TODO.md
git commit -m "Sezione 5.7 completa"
git push origin correzioni-revisione && git push origin HEAD:master
```

Non includere `logs_ft/`, `logs_varianti/`, `modelli/`, `.venv/`, `.env`, né il `relazione.pdf` temporaneo nella radice.

### Revisione e consegna

- [ ] [Gigi] Rileggere la §5.7 completa
- [ ] [Simo] Leggere tutta la relazione inglese
- [ ] [Simo] Aggiungere in `note.md` il riepilogo del 7 dicembre (testo di Gigi nel commit `71cc6bf`, salvato in locale nel branch `recupero-71cc6bf`)
- [ ] [Simo] Cancellare il `relazione.pdf` temporaneo nella radice (è un doppione di `report/relazione.pdf`)
- [ ] [Simo e Gigi] Decidere se tenere `handoff_simone.md` e `TODO.md` nella versione consegnata
- [ ] [Simo e Gigi] Verificare ciascuno la propria iscrizione su Almaesami per l'appello del 17 dicembre
- [ ] [Simo e Gigi] Prepararsi all'orale: 15 slide in inglese, tempi e domande probabili in `slide/note_orali.md` (la slide 9 è la §5.7)

### Calendario

- [x] ~~20 novembre, 30 novembre, 5 dicembre: scadenze dell'handoff~~ (superate)
- [x] ~~8 dicembre: Groq completo, versione inglese, unione con master~~
- [ ] 9 dicembre: ultime run di Gemini, §5.7 completa, PDF, commit, rilettura di Gigi
- [ ] 10 dicembre: invio al professore [chi lo invia?]
- [ ] 17 dicembre: appello
