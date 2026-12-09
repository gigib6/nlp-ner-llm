# TODO — Sezione 5.7 e consegna

Checklist comune a Simo e Gigi. Le voci fatte sono spuntate e barrate; tra parentesi quadre chi se ne occupa.
Aggiornato al 9 dicembre 2026, ore 17:15. La relazione si consegna **in inglese**; invio: **10 dicembre**.

## Fatto

### Sezione 5.7

- [x] ~~Varianti in `src/prompts.py`: `zs_parafrasi1-3` (testi da `src/prompt_variants.json`), `zs_pretty`, `fs_pretty`, `fs_ordine2` (esempi mescolati con seed 999), `fs_parafrasi1-3` (parafrasi zero-shot + gli stessi 8 esempi); `zero_shot` e `few_shot` verificati identici byte per byte~~
- [x] ~~«Ordine esempi 1» riconosciuto come identico al prompt base: diventa la ripetizione del base~~
- [x] ~~Run con `src/esegui_varianti.sh`: quattro chiavi in parallelo (Gemini e Groq, di Simo e di Gigi), file bloccati da chi li scrive, attesa per chiave in `logs_varianti/attesa_<provider>_<chiave>`; stessa quota per Groq qualunque attesa (200.000 token al giorno, ricarica continua)~~
- [x] ~~Stesse 300 frasi per tutte le varianti, temperatura 0, un solo campione di esempi (seed 11)~~
- [x] ~~Groq zero-shot (base 0,866): parafrasi 1 0,872, parafrasi 2 0,883 (+1,7, significativa), parafrasi 3 0,844 (−2,2, significativa), JSON indentato 0,875~~
- [x] ~~Groq few-shot (base 0,886): ripetizione del base 0,884 (−0,2: il modello non è cambiato da ottobre), JSON indentato 0,878, parafrasi 1 0,874, parafrasi 2 0,876 (nessuna significativa)~~
- [x] ~~Gemini zero-shot (base 0,898): parafrasi 1 0,885 (−1,4, significativa), parafrasi 2 0,900, parafrasi 3 0,892, JSON indentato 0,901~~
- [x] ~~Gemini few-shot (base 0,903): parafrasi 1 0,904, parafrasi 2 0,905 (dispersione 0,0015)~~
- [x] ~~Commit delle run e della Tabella 8: `ddcfe57`, `5cbb8d6`, `71d2bae`, `5017a50`~~
- [x] ~~[Gigi] §5.7 chiusa: segnaposto tolto, paragrafo sul few-shot, limite sull'aggiornamento del modello risolto con la ripetizione di Groq, §7.5 e §8 allineate, `riassumi_varianti.py` in inglese con le parafrasi few-shot (CSV a 18 righe), slide 9, note orali, riga in `note.md` (commit `cd988bb`)~~
- [x] ~~Confronto omogeneo tra prompt e seed: max − min con max − min (0,039 contro 0,010), ds con ds (0,015 contro 0,005), cioè 3–4 volte (commit `29f7a36`)~~
- [x] ~~Run fermate il 9 dicembre alle 17:00. Restano fuori da git, incomplete: Gemini JSON indentato few-shot 23/300, Groq parafrasi 3 few-shot 44/300, Gemini ripetizione few-shot 155/300, Groq ripetizione zero-shot 157/300 (nella Tabella 8 sono «–»)~~
- [x] ~~Chiavi API solo in `.env`, escluso da git (`GEMINI_API_KEY_SIMO`, `GEMINI_API_KEY_GIGI`, `GROQ_API_KEY_SIMO`, `GROQ_API_KEY_GIGI`)~~

### Revisione, traduzione e pulizia

- [x] ~~Revisione di tutto il progetto: numeri ricalcolati dagli output, tutti tornano; correzioni 1–11 (commit `52d548d`)~~
- [x] ~~Script del controllo di contaminazione e nota sulla frase 722 nella §2.3 (commit `3313f58`)~~
- [x] ~~Richieste di Gigi: via `relazione/` e `docx_a_md.py`, tolta l'ultima slide, ds scritta 0,0025 (commit `ae298d6`)~~
- [x] ~~Pulizia: script di prova, `relazione.html`, `report/archivio/`, output duplicato (commit `402ed54` + correttivo `ee0ede1`)~~
- [x] ~~Riferimento Wolf et al. 2020 duplicato tolto (commit `856c78b`)~~
- [x] ~~[Gigi] Relazione, slide (ridotte a 15), note orali e figure tradotte in inglese; colori Alma Mater nelle slide~~
- [x] ~~Branch `correzioni-revisione` unito a `master` con la versione inglese (commit `4fe8450`); da lì ogni commit va su entrambi~~
- [x] ~~Ridondanze tolte dalla relazione e §9 sulla riproducibilità eliminata: 24 pagine (commit `86b210b`)~~
- [x] ~~Font Carlito installato sul PC di Simo: le slide si ricompilano uguali a quelle di Gigi (commit `c72b67f`)~~
- [x] ~~Seconda rilettura della relazione inglese (9 dicembre, sera), con tutti i numeri ricalcolati dagli output: tabelle 1, 3–8, 10, 11, intervalli bootstrap, valori per tipo, curva e incroci (3.000 / 3.700 / 60.000), tetto 0,993, statistiche di troncamento della §2.3 (max 425 subword, 99° percentile 91, 99,9° 132, una sola frase oltre 384) tornano~~
- [x] ~~Guida illustrata del progetto (https://claude.ai/artifact/1N5jcMFH1NavWEBKXBgFG1)~~

## Da fare

### Correzioni emerse dalla rilettura del 9 dicembre (fatte il 9 dicembre sera)

Numeri o affermazioni sbagliati:

- [x] ~~§6.1: «difference of **five** correct entities between seed 0 (984) and seeds 1 and 2 (980)» → sono **quattro**~~
- [x] ~~Didascalia della Tabella 10: «2 for Gemini few-shot» → sulle 500 frasi le entità scartate sono **4** (1 sovrapposta, 3 assenti); 2 è il valore sulle 300~~
- [x] ~~§5.5: «the distance between validation and test … amounts to 1.5–3 points, **always**» → a 2.000 frasi è 0,3 punti e a 5.000 0,6; vale a 500–1.000 e da 10.000 in su~~
- [x] ~~§7.5: «the results refer to **November** 2026» contro la §5.7 «base runs in early **October**»: le run LLM sono di inizio ottobre, il fine-tuning di novembre, le varianti di dicembre~~
- [x] ~~§5.7 (metodo e limiti), slide 9 e note orali: l'**ordine degli esempi** è presentato come variante provata e i limiti dicono «the order of the examples changes», ma quella run non è mai stata fatta (riga «Example order 2» tutta «–»). Togliere il punto o dire che non è stato eseguito~~
- [x] ~~§8: «**12** entities out of 1,014 found by no system» → nell'abstract, nella §6.4 e nella §7.1 il numero è **14 (1,4%)** con i cinque sistemi; 12 è con XLM-RoBERTa come sesto~~
- [x] ~~§8, sviluppi futuri: «extending the prompt-robustness study … **to few-shot**» → ora è fatto in parte (due parafrasi per provider)~~
- [x] ~~§7.2: gli errori «spurious» degli LLM sarebbero «largely an effect of this misalignment» → le entità scartate dall'allineatore sono escluse dalla Tabella 10; gli spurious sono entità allineate ma assenti dal gold, che la §6.2 attribuisce al modello (MISC su nomi comuni)~~
- [x] ~~§7.1 (RQ5): «partial match reduces the gap between systems by **2–5** points» → ricalcolato: 1,4 (BERT contro Gemini), 1,9–2,3 (contro Groq), 4,1 (contro osiria), cioè circa 1,5–4~~

Imprecisioni minori:

- [x] ~~§5.7: dispersione few-shot di Gemini «0.002» → 0,0015 (0,9045 − 0,9031)~~
- [x] ~~§5.7: Groq zero-shot «out of 650–690 predicted» → 628–692~~
- [x] ~~§5.7: sovrapposte «between 7 and 10 in all variants» → vale per lo zero-shot; nel few-shot 3–7~~
- [x] ~~§5.7: «the best prompt (Gemini few-shot, 0.903)» → «the best original prompt»: ora la parafrasi 2 few-shot fa 0,905~~
- [x] ~~§3.3: scarti «less than 1.6% … in every run» → vale per le run principali; nelle varianti Groq zero-shot arriva al 3,6% (parafrasi 3: 25 su 692)~~
- [x] ~~§7.2: «on well-defined types prompting is already at 0.98 F1» → solo su PER (LOC 0,927, ORG 0,893)~~
- [x] ~~§7.2: «the 6–7 point gap» → 5,7–6,6~~
- [x] ~~§5.5: a 5.000 e 10.000 frasi il prompting è superato «by 2–3 points» → 1,4–4,1~~
- [x] ~~§5.1: «the few-shot example is not enough» → «examples are»~~
- [x] ~~§4.3: «seven systems … twenty-one comparisons» → con XLM-RoBERTa i sistemi sono otto (28 confronti)~~
- [x] ~~§7.5: «a single run per configuration» → citare la ripetizione di Groq (−0,2)~~
- [x] ~~Abstract e §1.2: la verifica di robustezza dei prompt (§5.7) non è citata~~
- [x] ~~§5.7: aggiunta la frase sui confronti multipli (14 varianti contro il base) e citata nella §4.3~~
- [x] ~~Tabella 8: riga «Example order 1» rinominata «Repetition of base» e tolta la riga vuota «Example order 2» (anche in `riassumi_varianti.py`, che ora omette le righe tutte «–»)~~

### Revisione e consegna

- [x] ~~Correzioni applicate, relazione (25 pagine) e slide ricompilate, commit e push su branch e master~~
- [ ] [Gigi] Rileggere la §5.7 e le correzioni
- [ ] [Simo] Aggiungere in `note.md` il riepilogo del 7 dicembre (testo di Gigi nel commit `71cc6bf`, salvato in locale nel branch `recupero-71cc6bf`)
- [ ] [Simo] Cancellare il `relazione.pdf` temporaneo nella radice (è un doppione di `report/relazione.pdf`)
- [ ] [Simo] Aggiornare il README per lo script a quattro chiavi (log per chiave, nomi delle chiavi nel `.env`, attesa per chiave)
- [ ] [Simo] Dopo la consegna: cestinare i quattro output incompleti in `outputs/` e la cartella `logs_varianti/`
- [ ] [Simo e Gigi] Decidere se tenere `handoff_simone.md` e `TODO.md` nella versione consegnata
- [ ] [Simo e Gigi] Verificare ciascuno la propria iscrizione su Almaesami per l'appello del 17 dicembre
- [ ] [Simo e Gigi] Prepararsi all'orale: 15 slide in inglese, tempi e domande probabili in `slide/note_orali.md` (la slide 9 è la §5.7)

Prima di ogni commit: `git branch --show-current` e `git diff --cached --stat`. Non includere `logs_ft/`, `logs_varianti/`, `modelli/`, `.venv/`, `.env`, né il `relazione.pdf` temporaneo nella radice.

### Calendario

- [x] ~~20 novembre, 30 novembre, 5 dicembre: scadenze dell'handoff~~ (superate)
- [x] ~~8 dicembre: Groq zero-shot completo, versione inglese, unione con master~~
- [x] ~~9 dicembre: ultime run, §5.7 completa, PDF, commit~~
- [x] ~~9 dicembre: correzioni dalla rilettura~~
- [ ] 10 dicembre: rilettura di Gigi
- [ ] 10 dicembre: invio al professore [chi lo invia?]
- [ ] 17 dicembre: appello
