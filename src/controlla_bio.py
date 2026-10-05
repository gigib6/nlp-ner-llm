import json

ETICHETTE = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
             "B-LOC", "I-LOC", "B-MISC", "I-MISC"]

with open("data/test_subset.jsonl") as f:
    for riga in f:
        r = json.loads(riga)
        tag = [ETICHETTE[t] for t in r["ner_tags"]]
        precedente = "O"
        for tok, t in zip(r["tokens"], tag):
            if t.startswith("I-") and precedente[2:] != t[2:]:
                print(f"id {r['id']}: '{tok}' ha {t} dopo {precedente}")
                print("  ", " ".join(r["tokens"]))
            precedente = t