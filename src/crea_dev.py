import json
import random
from datasets import load_dataset

val = load_dataset("Babelscape/wikineural", split="val_it")
random.seed(7)
indici = random.sample(range(len(val)), 50)

with open("data/dev_subset.jsonl", "w") as f:
    for i in indici:
        r = val[i]
        f.write(json.dumps({"id": i, "tokens": r["tokens"], "ner_tags": r["ner_tags"]},
                           ensure_ascii=False) + "\n")
print("Salvate", len(indici), "frasi di sviluppo")