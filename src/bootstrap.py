import argparse
import json
import random

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("files", nargs="+", help="file di output delle run, da confrontare")
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=300)
p.add_argument("--b", type=int, default=2000)
p.add_argument("--senza_misc", action="store_true")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:a.n]


def conteggi(file):
    """Per ogni frase: (veri positivi, falsi positivi, falsi negativi), match esatto."""
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]
    out = []
    for i in ids:
        if i not in risp:
            raise SystemExit(f"{file}: manca la frase con id {i}")
        s = dati[i]
        toks = s["tokens"]
        g_tag = [ETICHETTE[t] for t in s["ner_tags"]]
        p_tag, _ = risposta_a_tag(toks, risp[i])

        def ent(tag):
            return {(x, y, ty) for _, ty, x, y in entita_da_tag(toks, tag)
                    if not (a.senza_misc and ty == "MISC")}

        G, P = ent(g_tag), ent(p_tag)
        tp = len(G & P)
        out.append((tp, len(P) - tp, len(G) - tp))
    return out


def f1(c, idx):
    tp = sum(c[i][0] for i in idx)
    fp = sum(c[i][1] for i in idx)
    fn = sum(c[i][2] for i in idx)
    return 2 * tp / (2 * tp + fp + fn) if tp else 0.0


sistemi = {f: conteggi(f) for f in a.files}
n = len(ids)
tutti = list(range(n))
random.seed(0)

campioni = [[random.randrange(n) for _ in range(n)] for _ in range(a.b)]


def intervallo(valori):
    v = sorted(valori)
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


print(f"Frasi: {n}, ricampionamenti: {a.b}" + (" (senza MISC)" if a.senza_misc else ""))
for f, c in sistemi.items():
    lo, hi = intervallo([f1(c, idx) for idx in campioni])
    print(f"{f}\n   F1 {f1(c, tutti):.3f}  IC95% [{lo:.3f}, {hi:.3f}]")

nomi = list(sistemi)
for x in range(len(nomi)):
    for y in range(x + 1, len(nomi)):
        cx, cy = sistemi[nomi[x]], sistemi[nomi[y]]
        diff = [f1(cx, idx) - f1(cy, idx) for idx in campioni]
        lo, hi = intervallo(diff)
        print(f"\nDifferenza F1 ({nomi[x]}) - ({nomi[y]}):")
        print(f"   {f1(cx, tutti) - f1(cy, tutti):+.3f}  IC95% [{lo:+.3f}, {hi:+.3f}]")
        print("   (se l'intervallo non contiene 0, la differenza è difficilmente dovuta al caso)")