from collections import Counter
from datasets import load_dataset

ETICHETTE = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
             "B-LOC", "I-LOC", "B-MISC", "I-MISC"]

test = load_dataset("Babelscape/wikineural", split="test_it")
print("Frasi nel test italiano:", len(test))

# Un esempio, con le sole entità
esempio = test[0]
print(" ".join(esempio["tokens"]))
for tok, tag in zip(esempio["tokens"], esempio["ner_tags"]):
    if tag != 0:
        print(f"  {tok} -> {ETICHETTE[tag]}")

# Distribuzione delle etichette
conteggio = Counter(ETICHETTE[t] for r in test for t in r["ner_tags"])
for etichetta, n in conteggio.most_common():
    print(f"{etichetta:8} {n}")

# Lunghezza media delle frasi
lunghezze = [len(r["tokens"]) for r in test]
print("Token per frase (media):", sum(lunghezze) / len(lunghezze))

# Verifica: stampa qualche esempio per ORG (3) e MISC (7)
for tag_cercato in (3, 7):
    print(f"--- esempi con tag {tag_cercato} ({ETICHETTE[tag_cercato]}) ---")
    visti = 0
    for r in test:
        for tok, tag in zip(r["tokens"], r["ner_tags"]):
            if tag == tag_cercato:
                print(" ", tok)
                visti += 1
        if visti >= 8:
            break