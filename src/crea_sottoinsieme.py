import json
import random
from datasets import load_dataset

SEED = 42
N = 500

test = load_dataset("Babelscape/wikineural", split="test_it")
random.seed(SEED)
# Niente sorted(): l'ordine resta casuale, quindi ogni prefisso
# del sottoinsieme (prime 300, prime 500...) è a sua volta un campione casuale
indici = random.sample(range(len(test)), N)

with open("src/indici_sottoinsieme.json", "w") as f:
    json.dump(indici, f)

with open("data/test_subset.jsonl", "w") as f:
    for i in indici:
        r = test[i]
        f.write(json.dumps(
            {"id": i, "tokens": r["tokens"], "ner_tags": r["ner_tags"]},
            ensure_ascii=False) + "\n")

print("Salvate", len(indici), "frasi")