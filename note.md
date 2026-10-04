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