import json
from collections import Counter

ETICHETTE = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
             "B-LOC", "I-LOC", "B-MISC", "I-MISC"]

def conta(percorso, prime_n=None):
    conteggio = Counter()
    frasi_con_entita = 0
    with open(percorso) as f:
        for k, riga in enumerate(f):
            if prime_n is not None and k >= prime_n:
                break
            r = json.loads(riga)
            tag = [ETICHETTE[t] for t in r["ner_tags"]]
            entita = [t for t in tag if t.startswith("B-")]
            conteggio.update(entita)
            if entita:
                frasi_con_entita += 1
    return conteggio, frasi_con_entita

for n in (None, 300):
    c, fe = conta("data/test_subset.jsonl", n)
    print("Prime", n or "tutte", "frasi:")
    print("  entità per tipo:", dict(c))
    print("  totale entità:", sum(c.values()))
    print("  frasi con almeno un'entità:", fe)