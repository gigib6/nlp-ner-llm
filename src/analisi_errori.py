import argparse
import json
from collections import Counter

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--esempi", type=int, default=0, help="esempi da stampare per categoria")
p.add_argument("--n", type=int, default=None, help="usa solo le prime N frasi del file dati")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r

ammessi = set(list(dati)[:a.n]) if a.n else None

def sovrappone(x, y):
    return x[0] < y[1] and y[0] < x[1]


cat = Counter()
confusione = Counter()
esempi = {}

for riga in open(a.file):
    r = json.loads(riga)
    if ammessi is not None and r["id"] not in ammessi:
        continue
    s = dati[r["id"]]
    toks = s["tokens"]
    g_tag = [ETICHETTE[t] for t in s["ner_tags"]]
    p_tag, _ = risposta_a_tag(toks, r["risposta_grezza"])
    G = [(i, j, ty) for _, ty, i, j in entita_da_tag(toks, g_tag)]
    P = [(i, j, ty) for _, ty, i, j in entita_da_tag(toks, p_tag)]
    gs = set(G)

    def registra(c, x, altro=None):
        cat[c] += 1
        esempi.setdefault(c, []).append(
            (r["id"], " ".join(toks[x[0]:x[1]]), x[2],
             None if altro is None else (" ".join(toks[altro[0]:altro[1]]), altro[2])))

    for pr in P:
        if pr in gs:
            cat["corretta"] += 1
            continue
        sovr = [g for g in G if sovrappone(g, pr)]
        if not sovr:
            registra("in_piu_non_nel_gold", pr)
            continue
        stesso_span = [g for g in sovr if g[:2] == pr[:2]]
        stesso_tipo = [g for g in sovr if g[2] == pr[2]]
        if stesso_span:
            confusione[(stesso_span[0][2], pr[2])] += 1
            registra("tipo_sbagliato", pr, stesso_span[0])
        elif stesso_tipo:
            registra("confini_sbagliati", pr, stesso_tipo[0])
        else:
            registra("confini_e_tipo_sbagliati", pr, sovr[0])

    for g in G:
        if not any(sovrappone(g, pr) for pr in P):
            registra("mancante", g)

print("Categorie (le predizioni sono contate una per una):")
for c, n in cat.most_common():
    print(f"  {c:28} {n}")
print("\nConfusione sul tipo (gold -> predetto):")
for (gt, pt), n in confusione.most_common():
    print(f"  {gt} -> {pt}: {n}")

if a.esempi:
    for c, lista in esempi.items():
        print(f"\n== {c} ==")
        for id_, testo, tipo, altro in lista[:a.esempi]:
            if altro:
                print(f"  ID {id_}: predetto '{testo}' ({tipo}) | gold '{altro[0]}' ({altro[1]})")
            else:
                print(f"  ID {id_}: '{testo}' ({tipo})")