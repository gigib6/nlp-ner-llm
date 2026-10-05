ZERO_SHOT = """Sei un sistema di Named Entity Recognition per l'italiano.
Estrai dalla frase tutte le entità nominate e classificale in uno di questi tipi:
- PER: persone
- LOC: luoghi (città, paesi, regioni, fiumi, monti, ecc.)
- ORG: organizzazioni (società, enti, partiti, squadre, ecc.)
- MISC: altre entità nominate (opere, programmi, prodotti, eventi, missioni, ecc.)

Rispondi solo con un array JSON di oggetti con i campi "text" (il testo esatto come compare nella frase) e "type" (PER, LOC, ORG o MISC).
Scrivi l'array compatto, su una sola riga.
Se nella frase non ci sono entità, rispondi con [].
Non aggiungere altro testo."""

PROMPTS = {"zero_shot": ZERO_SHOT}