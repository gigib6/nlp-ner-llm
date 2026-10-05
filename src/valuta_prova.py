import json
from collections import Counter

from allinea import risposta_a_tag
from bio import ETICHETTE
from valutazione import valuta

subset = {}
for riga in open("data/test_subset.jsonl"):
    r = json.loads(riga)
    subset[r["id"]] = r

gold, pred = [], []
diag_tot = Counter()
for riga in open("outputs/prova_zero_shot_gemini.jsonl"):
    r = json.loads(riga)
    tokens = subset[r["id"]]["tokens"]
    gold.append([ETICHETTE[t] for t in subset[r["id"]]["ner_tags"]])
    tag, diag = risposta_a_tag(tokens, r["risposta_grezza"])
    pred.append(tag)
    diag_tot["frasi"] += 1
    diag_tot["entità_predette"] += diag["n_pred"]
    diag_tot["non_allineate"] += len(diag["non_allineate"])
    diag_tot["scartate"] += len(diag["scartate"])
    diag_tot["errori_json"] += 1 if diag["errore"] else 0

ris = valuta(gold, pred)
print("Precision:", round(ris["precision"], 3))
print("Recall:   ", round(ris["recall"], 3))
print("F1:       ", round(ris["f1"], 3))
print(ris["report"])
print("Diagnostica:", dict(diag_tot))