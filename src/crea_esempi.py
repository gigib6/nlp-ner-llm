import json
import random
from datasets import load_dataset

from bio import ETICHETTE, entita_da_tag

train = load_dataset("Babelscape/wikineural", split="train_it")
random.seed(11)

esempi, usati = [], set()
for tipo in ["PER", "LOC", "ORG", "MISC"]:
    candidati = list(range(len(train)))
    random.shuffle(candidati)
    scelti = 0
    for i in candidati:
        r = train[i]
        if not (8 <= len(r["tokens"]) <= 25) or i in usati:
            continue
        tag = [ETICHETTE[t] for t in r["ner_tags"]]
        ent = entita_da_tag(r["tokens"], tag)
        if (any(ty == tipo for _, ty, _, _ in ent)
            and all(t[0].isupper() or t[0].isdigit() for t, _, _, _ in ent)):
            esempi.append({
                "id": i,
                "frase": " ".join(r["tokens"]),
                "entita": [{"text": t, "type": ty} for t, ty, _, _ in ent],
            })
            usati.add(i)
            scelti += 1
            if scelti == 2:
                break
            
with open("src/esempi_few_shot.json", "w") as f:
    json.dump(esempi, f, ensure_ascii=False, indent=1)
for e in esempi:
    print(e["frase"])
    print("  ", e["entita"])