# Note progetto NER con LLM

## 4 ottobre
- Progetto scelto: xii (prompting LLM su NER italiano)
- Obiettivo: appello del 27 ottobre, relazione entro 20 ottobre
- Dataset candidati: WikiNEuRal (it), WikiNER (it), EVALITA
- Checkpoint: 13 ottobre (pipeline + 2 prompt valutati)
- Setup: Python 3.14, venv in .venv, librerie in requirements.txt

- API gratuite funzionanti (test del 4 ottobre 2026):
  - Gemini: gemini-3.8-flash 
  - Groq: openai/gpt-oss-120b
- Formato risposta con prompt base: dizionario {tipo: [testi]}, senza posizioni

- Mappa tag verificata su esempi: 3=B-ORG (ESA, Rai, Sony, CICAP), 7=B-MISC (titoli di opere, programmi TV, missioni: SMART-1, Zelig, Vinodentro)
- MISC molto eterogenea: probabile categoria più difficile per i prompt
- Possibile rumore nel gold: articoli isolati (Il, Lo, La) taggati B-MISC in titoli di opere; raccogliere esempi per l'analisi degli errori

## 5 ottobre
- Progetto approvato dal docente. Richiesta: tutti gli esperimenti previsti, risultati su benchmark di riferimento, discussione di errori e differenze tra sistemi
- Decisione MISC: la tengo nei prompt e nell'esperimento principale; calcolo a posteriori anche la versione senza MISC (ignorando MISC in gold e predizioni), senza chiamate API aggiuntive
- Limiti free Gemini: 3.1 Flash Lite e 3.5 Flash Lite 15 RPM / 500 RPD; gli altri Flash 5 RPM / 20 RPD (inutilizzabili)
- Limiti Groq: gpt-oss-120b, gpt-oss-20b e qwen3.8-27b: 30 RPM, 1K RPD, 8K TPM, 200K TPD. Il limite stringente è sui token
- Sottoinsieme: 500 frasi, seed 42, in ordine casuale (ogni prefisso è un campione casuale: se servono meno frasi uso le prime 300)
- Sistemi: Gemini 3.1 Flash Lite, Groq gpt-oss-120b, modello fine-tuned da Hugging Face; opzionali gpt-oss-20b e Gemini 3.5 Flash Lite

- Sottoinsieme 500 frasi (seed 42): LOC 452, PER 363, MISC 120, ORG 77 (totale 1012). Prime 300: LOC 262, PER 223, MISC 71, ORG 53 (totale 609)
- Tutte le frasi del sottoinsieme contengono almeno un'entità: non misuro le entità inventate su frasi senza entità (limite da discutere)
- ORG poco frequente (77): F1 per tipo rumoroso, da accompagnare con intervalli di confidenza (bootstrap)

- Controllo BIO: 2 entità MISC con tag I- senza B- (id 3510 "Bibbia", id 1964 "Guinness dei primati"): il gold non viene corretto; seqeval (modalità predefinita) le conta come entità valide. Esempi da citare nella sezione sul dataset (rumore dell'annotazione automatica)