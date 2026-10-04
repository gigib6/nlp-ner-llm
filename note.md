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