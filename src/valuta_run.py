import argparse
import json
from collections import Counter

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag
from valutazione import senza_misc, valuta

p = argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--errori", action="store_true", help="stampa le frasi con errori")
p.add_argument("--n", type=int, default=None, help="usa solo le prime N frasi del file dati")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r

ammessi = set(list(dati)[:a.n]) if a.n else None

gold, pred = [], []
diag_tot = Counter()
tok_p, tok_r = [], []

for riga in open(a.file):
    r = json.loads(riga)
    if ammessi is not None and r["id"] not in ammessi:
        continue
    s = dati[r["id"]]
    g = [ETICHETTE[t] for t in s["ner_tags"]]
    tag, diag = risposta_a_tag(s["tokens"], r["risposta_grezza"])
    gold.append(g)
    pred.append(tag)

    diag_tot["frasi"] += 1
    diag_tot["entità_predette"] += diag["n_pred"]
    diag_tot["non_allineate"] += len(diag["non_allineate"])
    diag_tot["sovrapposte"] += len(diag["sovrapposte"])
    diag_tot["assenti"] += len(diag["assenti"])
    diag_tot["scartate"] += len(diag["scartate"])
    diag_tot["errori_json"] += 1 if diag["errore"] else 0
    if r.get("token_prompt"):
        tok_p.append(r["token_prompt"])
        tok_r.append(r["token_risposta"])

    if a.errori:
        eg = {e for e in entita_da_tag(s["tokens"], g)}
        ep = {e for e in entita_da_tag(s["tokens"], tag)}
        if eg != ep:
            print("ID", r["id"], "|", " ".join(s["tokens"]))
            print("   mancanti o diverse:", sorted(eg - ep))
            print("   in più o diverse:  ", sorted(ep - eg))

    if a.errori and diag["non_allineate"]:
        print("ID", r["id"], "NON ALLINEATE:", diag["non_allineate"])
    if a.errori and diag["assenti"]:
        print("ID", r["id"], "ASSENTI:", diag["assenti"])

ris = valuta(gold, pred)
print(f"\nPrecision {ris['precision']:.3f}  Recall {ris['recall']:.3f}  F1 {ris['f1']:.3f}")
print(ris["report"])
r3 = valuta(senza_misc(gold), senza_misc(pred))
print(f"Senza MISC: P {r3['precision']:.3f}  R {r3['recall']:.3f}  F1 {r3['f1']:.3f}")
print("Diagnostica:", dict(diag_tot))
if tok_p:
    print(f"Token medi per frase: prompt {sum(tok_p)/len(tok_p):.0f}, risposta {sum(tok_r)/len(tok_r):.0f}")