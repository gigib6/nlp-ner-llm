import json
import os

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

# Few-shot = zero-shot + esempi presi da train_it (src/esempi_few_shot.json)
_PERCORSO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "esempi_few_shot.json")

if os.path.exists(_PERCORSO):
    with open(_PERCORSO) as _f:
        _esempi = json.load(_f)
    _blocco = "\n\n".join(
        "Frase: {}\nRisposta: {}".format(
            e["frase"],
            json.dumps(e["entita"], ensure_ascii=False, separators=(",", ":")),
        )
        for e in _esempi
    )
    PROMPTS["few_shot"] = ZERO_SHOT + "\n\nEsempi:\n\n" + _blocco


# --- Varianti per la Sezione 5.7 (robustezza dei prompt) ---
# zero_shot e few_shot restano identici; le varianti si aggiungono come chiavi nuove.
# "Ordine esempi 1" del piano coincide con few_shot (gli esempi sono già in ordine
# PER, LOC, ORG, MISC): si ottiene rilanciando --prompt few_shot su un nuovo file.
import random


def _blocco_da(esempi):
    return "\n\n".join(
        "Frase: {}\nRisposta: {}".format(
            e["frase"],
            json.dumps(e["entita"], ensure_ascii=False, separators=(",", ":")),
        )
        for e in esempi
    )


_cartella = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_cartella, "prompt_variants.json")) as _f:
    for _p in json.load(_f)["parafrasi"]:
        PROMPTS[_p["id"]] = _p["testo"]

# Formato "pretty": sostituisce la riga sul JSON compatto, invece di aggiungerne una contraddittoria
_COMPATTO = "Scrivi l'array compatto, su una sola riga."
_PRETTY = "Scrivi l'array JSON con indentazione (più righe)."
PROMPTS["zs_pretty"] = ZERO_SHOT.replace(_COMPATTO, _PRETTY)

if "few_shot" in PROMPTS:
    PROMPTS["fs_pretty"] = PROMPTS["few_shot"].replace(_COMPATTO, _PRETTY)
    # Stessi 8 esempi in ordine mescolato (seed 999)
    _mescolati = list(_esempi)
    random.Random(999).shuffle(_mescolati)
    PROMPTS["fs_ordine2"] = ZERO_SHOT + "\n\nEsempi:\n\n" + _blocco_da(_mescolati)
    # Parafrasi few-shot: ogni parafrasi zero-shot seguita dagli stessi 8 esempi, nell'ordine
    # originale e nello stesso formato del prompt few-shot (piano iniziale di prompt_variants.json)
    for _k in (1, 2, 3):
        PROMPTS[f"fs_parafrasi{_k}"] = PROMPTS[f"zs_parafrasi{_k}"] + "\n\nEsempi:\n\n" + _blocco
