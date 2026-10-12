import json

E = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
     "B-LOC", "I-LOC", "B-MISC", "I-MISC"]

n = 0
for riga in open("data/test_subset.jsonl"):
    r = json.loads(riga)
    tag = [E[t] for t in r["ner_tags"]]
    for k in range(1, len(tag)):
        if tag[k].startswith("B-") and tag[k - 1] != "O" and tag[k - 1][2:] == tag[k][2:]:
            n += 1
            print(r["id"], r["tokens"][k - 1], "|", r["tokens"][k], tag[k - 1], tag[k])
print("Coppie di entità adiacenti dello stesso tipo:", n)