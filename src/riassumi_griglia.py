"""Riepiloga la curva di apprendimento: F1 sul test e sulla validazione.

Legge outputs/test_ft_n{N}_s{S}.jsonl e risultati/stato/n{N}_s{S}.json,
calcola P/R/F1 (match esatto) sul test da 500 frasi, stampa la tabella per
taglia con media e deviazione standard sui seed e scrive:
    risultati/griglia.csv           una riga per run
    risultati/griglia_riassunto.csv una riga per taglia

Uso:
    .venv/bin/python src/riassumi_griglia.py
    .venv/bin/python src/riassumi_griglia.py --senza_misc
"""

import argparse
import json
import re
import statistics
from pathlib import Path

from seqeval.metrics import f1_score, precision_score, recall_score

from bio import ETICHETTE

p = argparse.ArgumentParser()
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--outputs", default="outputs")
p.add_argument("--stato", default="risultati/stato")
p.add_argument("--senza_misc", action="store_true")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r


def metriche(file):
    gold, pred = [], []
    for riga in open(file):
        r = json.loads(riga)
        s = dati[r["id"]]
        g = [ETICHETTE[t] for t in s["ner_tags"]]
        t = r["tag_diretti"]
        if a.senza_misc:
            g = ["O" if x.endswith("MISC") else x for x in g]
            t = ["O" if x.endswith("MISC") else x for x in t]
        gold.append(g)
        pred.append(t)
    return (float(precision_score(gold, pred)),
            float(recall_score(gold, pred)),
            float(f1_score(gold, pred)))


righe = []
for file in sorted(Path(a.outputs).glob("test_ft_n*_s*.jsonl")):
    m = re.match(r"test_ft_n(\d+)_s(\d+)\.jsonl$", file.name)
    if not m:
        continue
    n, seed = int(m.group(1)), int(m.group(2))
    tag = f"n{n}_s{seed}"
    pr, rc, f1 = metriche(file)

    stato_file = Path(a.stato) / f"{tag}.json"
    f1_val = epoca = secondi = ""
    if stato_file.exists():
        stato = json.loads(stato_file.read_text())
        f1_val = round(stato["migliore_f1"], 4)
        epoca = stato["epoca_migliore"]
        secondi = int(stato["secondi_totali"])

    righe.append({"n": n, "seed": seed, "f1_test": f1,
                  "p_test": pr, "r_test": rc,
                  "f1_val": f1_val, "epoca": epoca, "secondi": secondi})

righe.sort(key=lambda x: (x["n"], x["seed"]))
Path("risultati").mkdir(exist_ok=True)
with open("risultati/griglia.csv", "w") as f:
    f.write("n,seed,p_test,r_test,f1_test,f1_val,epoca_migliore,secondi\n")
    for r in righe:
        f.write(f"{r['n']},{r['seed']},{r['p_test']:.4f},{r['r_test']:.4f},"
                f"{r['f1_test']:.4f},{r['f1_val']},{r['epoca']},{r['secondi']}\n")

print(f"{'n':>7} {'seed':>4} {'F1 test':>8} {'F1 val':>7} {'ep':>3} {'min':>5}")
for r in righe:
    print(f"{r['n']:>7} {r['seed']:>4} {r['f1_test']:>8.3f} "
          f"{str(r['f1_val']):>7} {str(r['epoca']):>3} "
          f"{r['secondi'] // 60 if r['secondi'] != '' else '':>5}")

print()
print(f"{'n':>7} {'seed':>4} {'F1 test medio':>14} {'ds':>7} {'F1 val medio':>13}")
taglie = sorted({r["n"] for r in righe})
with open("risultati/griglia_riassunto.csv", "w") as f:
    f.write("n,n_seed,f1_test_media,f1_test_ds,f1_val_media\n")
    for n in taglie:
        gruppo = [r for r in righe if r["n"] == n]
        valori = [r["f1_test"] for r in gruppo]
        media = statistics.fmean(valori)
        ds = statistics.stdev(valori) if len(valori) > 1 else 0.0
        vals = [r["f1_val"] for r in gruppo if r["f1_val"] != ""]
        media_val = statistics.fmean(vals) if vals else float("nan")
        f.write(f"{n},{len(valori)},{media:.4f},{ds:.4f},{media_val:.4f}\n")
        print(f"{n:>7} {len(valori):>4} {media:>14.3f} {ds:>7.3f} {media_val:>13.3f}")
