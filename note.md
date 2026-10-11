# Note progetto NER con LLM

## 4 ottobre
- Progetto scelto: xii (prompting LLM su NER italiano)
- Obiettivo: appello del 27 ottobre, relazione entro 20 ottobre
- Dataset candidati: WikiNEuRal (it), WikiNER (it), EVALITA
- Checkpoint: 13 ottobre (pipeline + 2 prompt valutati)
- Setup: Python 3.14, venv in .venv, librerie in requirements.txt
- Prova di accesso API (test del 4 ottobre 2026): gemini-3.8-flash e openai/gpt-oss-120b funzionanti. Formato risposta con prompt base: dizionario {tipo: [testi]}, senza posizioni
- Dataset: WikiNEuRal (Babelscape/wikineural), split test_it: 11069 frasi, ~28 token/frase, 88% token O. Campi: tokens, ner_tags (interi), lang
- Tag BIO: 0=O, 1=B-PER, 2=I-PER, 3=B-ORG, 4=I-ORG, 5=B-LOC, 6=I-LOC, 7=B-MISC, 8=I-MISC
- Mappa tag verificata su esempi: 3=B-ORG (ESA, Rai, Sony, CICAP), 7=B-MISC (titoli di opere, programmi TV, missioni: SMART-1, Zelig, Vinodentro)
- MISC molto eterogenea: probabile categoria più difficile per i prompt
- Possibile rumore nel gold: articoli isolati (Il, Lo, La) taggati B-MISC in titoli di opere; raccogliere esempi per l'analisi degli errori
- Annotazione semi-automatica (da verificare nella scheda del dataset e citare): possibili errori nel gold

## 5 ottobre
- Progetto approvato dal docente. Richiesta: tutti gli esperimenti previsti, risultati su benchmark di riferimento, discussione di errori e differenze tra sistemi
- Scadenze: relazione entro il 20 ottobre; stop esperimenti il 16; iscrizione all'appello su Almaesami entro il 26 ottobre; fallback appello 17 dicembre se il checkpoint del 13 non è rispettato
- Decisione MISC: la tengo nei prompt e nell'esperimento principale; calcolo a posteriori anche la versione senza MISC (ignorando MISC in gold e predizioni), senza chiamate API aggiuntive
- Limiti free Gemini: 3.1 Flash Lite e 3.5 Flash Lite 15 RPM / 500 RPD; gli altri Flash 5 RPM / 20 RPD (inutilizzabili, compreso gemini-3.8-flash)
- Limiti Groq: gpt-oss-120b, gpt-oss-20b e qwen3.8-27b: 30 RPM, 1K RPD, 8K TPM, 200K TPD. Il limite stringente è sui token
- Modelli degli esperimenti: gemini-3.1-flash-lite, Groq openai/gpt-oss-120b, modello fine-tuned per l'italiano da Hugging Face (da scegliere; controllare se è addestrato su WikiNEuRal). Opzionali: openai/gpt-oss-20b e gemini-3.5-flash-lite
- Sottoinsieme: 500 frasi, seed 42, in ordine casuale (ogni prefisso è un campione casuale: se servono meno frasi uso le prime 300). Indici in src/indici_sottoinsieme.json, dati in data/test_subset.jsonl
- Sottoinsieme 500 frasi (seed 42): LOC 452, PER 363, MISC 120, ORG 77 (totale 1012). Prime 300: LOC 262, PER 223, MISC 71, ORG 53 (totale 609)
- Tutte le frasi del sottoinsieme contengono almeno un'entità: non misuro le entità inventate su frasi senza entità (limite da discutere)
- ORG poco frequente (77): F1 per tipo rumoroso, da accompagnare con intervalli di confidenza (bootstrap)
- Controllo BIO: 2 entità MISC con tag I- senza B- (id 3510 "Bibbia", id 1964 "Guinness dei primati"): il gold non viene corretto; seqeval (modalità predefinita) le conta come entità valide (1014 entità secondo seqeval, 1012 con tag B-). Esempi da citare nella sezione sul dataset (rumore dell'annotazione automatica)
- Valutazione: seqeval, F1 a livello di entità con match esatto. Test della funzione: gold vs gold F1=1.0; tutto-O F1=0.0; senza MISC F1=1.0. Match parziale da aggiungere
- Prompt zero-shot v1 in src/prompts.py: 4 tipi, descrizione di MISC scritta da me in base agli esempi visti, output JSON con campi text e type. Frase in input: token uniti da spazio. Temperatura 0
- Prova su 10 frasi con gemini-3.1-flash-lite: osservazioni (da compilare)
- Prova zero-shot v1 su 10 frasi (gemini-3.1-flash-lite, temperatura 0): JSON sempre valido e senza recinti di codice; testo delle entità sempre identico ai token. F1 indicativo ~0.77 (16 entità gold, 15 predette, 12 corrette). Errori: Peter Pan (tipo PER vs MISC), Gran Premio di Spagna 1951 (anno escluso), Aeroporto Internazionale Julius Nyerere (ORG vs LOC), Internet (mancante). Errori spesso legati a convenzioni di annotazione
- Token per chiamata: ~190-240 prompt + 26-78 risposta. JSON indentato spreca token: da chiedere compatto
- Dev set zero-shot v2 (gemini-3.1-flash-lite, 50 frasi di val_it): P 0.867, R 0.910, F1 0.888; senza MISC F1 0.907. 0 JSON rotti, 2 entità non allineate (da ispezionare). Token medi 228 + 25
- Errori dev (9 FN, 14 FP): confini (papa Innocenzo X, isola di Salina, Strada statale...), tipo (Luca, Germania nazista, Elisa), entità non annotate nel gold (This is the Time, veda, Isar-Inn, Muehleninsel, grande raccordo anulare), entità annidata (titolo con Karl Jaspers), mancante (Tribuna). Molti errori = convenzioni del gold. MISC: P 0.684, R 0.929 (il modello esagera)
- Da fare nella relazione: controllo manuale di un campione di falsi positivi sul test (quanti sono errori del gold)
- Zero-shot v2 congelato come baseline
- Dev zero-shot v2, 50 frasi di val_it: Gemini 3.1 Flash Lite F1 0.888 (senza MISC 0.907); Groq gpt-oss-120b (reasoning_effort low) F1 0.820 (senza MISC 0.871), MISC F1 0.533. Differenza da verificare con bootstrap sul test
- Groq: 0 JSON rotti, 0 non allineate. Token medi: 300 prompt + 74 risposta (~375 a frase, ragionamento incluso). Con 200K token al giorno ~530 frasi di zero-shot, ~200 di few-shot
- Piano Groq: prime 300 frasi del test per tutti i prompt (campione casuale); Gemini su 500, con riporto anche sulle prime 300 per il confronto
- Run test: Gemini zero-shot (350 frasi, in corso il 5 ottobre); Groq zero-shot 300 frasi lanciata il 5 ottobre
- Esempi few-shot: 8 da train_it (2 per tipo, seed 11, frasi di 8-25 token). Filtro dichiarato: ogni entità dell'esempio deve iniziare con maiuscola o cifra, perché la prima selezione includeva un esempio con annotazione palesemente rumorosa ("Resistenza" e "francese" come MISC separati)
- Prompt few-shot v1: zero-shot + 8 esempi casuali da train_it (2 per tipo, seed 11, frasi di 8-25 token, controllati a mano per escludere annotazioni palesemente sbagliate). Esempi in src/esempi_few_shot.json

## 6 ottobre

- 5 ottobre: la run test zero-shot Gemini si è fermata a ~250/350 per un errore 503 (sovraccarico server Google, non quota). esegui.py ora riprova anche sugli errori 5xx e di rete. Le risposte sono salvate una per una, quindi si riprende senza perdite
- esegui.py ha l'opzione --pausa per rallentare le chiamate (serve su Groq con prompt lunghi)
- Test zero-shot Groq gpt-oss-120b (prime 300 frasi): P 0.848, R 0.885, F1 0.866; senza MISC F1 0.922. PER 0.962, LOC 0.906, ORG 0.840 (P 0.758, R 0.943), MISC 0.515 (P 0.444, R 0.611). Predette 647 entità, gold 610 (seqeval); MISC predette ~99 contro 72 nel gold: il modello esagera con MISC. 10 non allineate (8 sovrapposte, 2 assenti). Token medi 300 + 78
- Dev (50 frasi) e test (300) danno F1 diversi per Groq (0.820 contro 0.866): il dev è rumoroso, i confronti tra sistemi si fanno sul test
- src/analisi_errori.py: classifica gli errori in tipo, confini, in più, mancanti

## 7 ottobre

- Analisi errori Groq zero-shot (test, 300 frasi): 540 corrette, 40 in più, 31 tipo, 18 confini, 8 confini+tipo, 9 mancanti. Confusione dominante LOC->MISC (13), poi LOC->ORG (4), MISC->PER/ORG (3+3). Famiglie: (1) MISC su parole comuni/aggettivi (visigota, settimana santa, clinamen); (2) convenzioni di confine del gold (prefissi "castello di", "massacro di"; titoli annotati solo nella prima parola: "Lo", "I", "Prima") dove il modello è più sensato; (3) ambiguità di tipo (Peter Pan, Regan, Aeroporto Julius Nyerere, Stadio Olimpico)
- Gemini zero-shot test: completata su 350 frasi (257 + 93 dopo il 503)
- Few-shot v1 su dev (Gemini, 50 frasi): P 0.902, R 0.920, F1 0.911 (zero-shot 0.888); MISC F1 0.848 (0.788); token prompt 572 (228). Indicativo: su 100 entità la differenza è 2-3 entità. Few-shot v1 congelato
- Confronti tra sistemi sulle stesse 300 frasi (opzione --n 300)
- Zero-shot, prime 300 frasi del test: Gemini 3.1 Flash Lite F1 0.898 (P 0.885, R 0.911; senza MISC 0.943; PER 0.978, LOC 0.922, ORG 0.903, MISC 0.596); Groq gpt-oss-120b F1 0.866 (senza MISC 0.922; MISC 0.515). Gemini migliore su tutti i tipi; token a frase 252 contro 378
- Entità "assenti" Groq: non inventate. ID 3432 "Prima e Seconda guerra mondiale" (il modello ricostruisce "Prima guerra mondiale", ellissi della coordinazione); ID 6570 token "Ba ' th" con spazi, il modello scrive "Ba' th". Possibile variante di allineamento tollerante agli spazi, da riportare insieme a quella attuale, applicata a tutti i sistemi
- Run avviate il 7 ottobre: Gemini few-shot test (300), poi zero-shot fino a 500; Groq few-shot test (200, --pausa 7)
- src/bootstrap.py: IC95% per l'F1 e differenze accoppiate tra sistemi (ricampionamento di frasi)

## 8 ottobre

- Bootstrap zero-shot, prime 300 frasi: Gemini F1 0.898 [0.871, 0.923], Groq 0.866 [0.838, 0.893]; differenza +0.032 [+0.013, +0.052] (significativa). L'IC copre solo la variabilità delle frasi, non quella di prompt o modello
- Run completate: Gemini zero-shot 500 frasi; Gemini few-shot 300; Groq few-shot 200 (--pausa 7)
- Candidati fine-tuned (da HF, schede da controllare): nickprock/bert-italian-finetuned-ner (dbmdz/bert-base-italian-cased su wiki_neural it; una revisione della scheda cita wikiann: verificare le etichette); osiria/bert-italian-cased-ner (WikiNER + dataset custom, Apache-2.0). Scartato swissbert-ner (multilingue, cc-by-nc-4.0)
- Il modello fine-tuned su wiki_neural ha un vantaggio "in casa" (stessa distribuzione del test): da dichiarare
- src/esegui_hf.py: predizione per parola (prima sotto-parola), output compatibile con valuta_run

## 11 ottobre 
- osiria/bert-italian-cased-ner: etichette senza schema BIO (O, PER, LOC, ORG, MISC). Conversione in BIO: token consecutivi con lo stesso tipo formano una sola entità (limite: due entità adiacenti dello stesso tipo si fondono)