import argparse
import json

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("files", nargs="+")
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=500)
p.add_argument("--senza_misc", action="store_true")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:a.n]


def sovrapposizione(x, y):
    return min(x[1], y[1]) - max(x[0], y[0])


def prf(tp, n_pred, n_gold):
    pr = tp / n_pred if n_pred else 0.0
    rc = tp / n_gold if n_gold else 0.0
    f = 2 * pr * rc / (pr + rc) if pr + rc else 0.0
    return pr, rc, f


for file in a.files:
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]

    tp = {"esatto": 0, "parziale": 0, "solo confini": 0}
    n_pred = n_gold = 0
    for i in ids:
        if i not in risp:
            raise SystemExit(f"{file}: manca la frase con id {i}")
        s = dati[i]
        toks = s["tokens"]
        g_tag = [ETICHETTE[t] for t in s["ner_tags"]]
        p_tag, _ = risposta_a_tag(toks, risp[i])

        def entita(tag):
            return [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, tag)
                    if not (a.senza_misc and ty == "MISC")]

        G, P = entita(g_tag), entita(p_tag)
        n_pred += len(P)
        n_gold += len(G)
        tp["esatto"] += len(set(G) & set(P))
        tp["solo confini"] += len({(x, y) for x, y, _ in G} & {(x, y) for x, y, _ in P})

        liberi = list(G)
        for pr in P:
            migliore, best = None, 0
            for g in liberi:
                if g[2] == pr[2]:
                    o = sovrapposizione(g, pr)
                    if o > best:
                        migliore, best = g, o
            if migliore is not None:
                tp["parziale"] += 1
                liberi.remove(migliore)

    print(file)
    for nome in ("esatto", "parziale", "solo confini"):
        pr, rc, f = prf(tp[nome], n_pred, n_gold)
        print(f"   {nome:13} P {pr:.3f}  R {rc:.3f}  F1 {f:.3f}")