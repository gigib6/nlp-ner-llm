"""Bootstrap accoppiato per la media su piu' seed del fine-tuning.

Stima l'incertezza dell'F1 medio su tre seed (media delle F1 per ricampionamento,
non F1 di un ensemble) e la differenza rispetto a uno o piu' baseline.
Il ricampionamento e' accoppiato: gli stessi campioni di frasi sono usati per
tutti i sistemi.

Uso:
    .venv/bin/python src/bootstrap_multiseed.py \
        outputs/test_ft_n88400_s0.jsonl outputs/test_ft_n88400_s1.jsonl \
        outputs/test_ft_n88400_s2.jsonl \
        --baseline outputs/test_fine_tuned_nickprock.jsonl \
                   outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl \
                   outputs/test_few_shot_gemini-3.1-flash-lite.jsonl \
                   outputs/test_fine_tuned_osiria.jsonl
    .venv/bin/python src/bootstrap_multiseed.py ... --senza_misc
"""

import argparse
import json
import random

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("seeds", nargs="+", help="predizioni delle run con seed diversi")
p.add_argument("--baseline", nargs="*", default=[])
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=500)
p.add_argument("--b", type=int, default=2000)
p.add_argument("--senza_misc", action="store_true")
a = p.parse_args()

dati = {}
for riga in open(a.dati):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:a.n]


def conteggi(file):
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


def intervallo(valori):
    v = sorted(valori)
    return v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]


seed_cont = [conteggi(f) for f in a.seeds]
base = {f: conteggi(f) for f in a.baseline}
n = len(ids)
tutti = list(range(n))
random.seed(0)
campioni = [[random.randrange(n) for _ in range(n)] for _ in range(a.b)]

# F1 medio sui seed, per ogni ricampionamento
media_seed = [sum(f1(c, idx) for c in seed_cont) / len(seed_cont)
              for idx in campioni]
punto = sum(f1(c, tutti) for c in seed_cont) / len(seed_cont)
lo, hi = intervallo(media_seed)

print(f"Frasi: {n}, ricampionamenti: {a.b}, seed: {len(seed_cont)}"
      + (" (senza MISC)" if a.senza_misc else ""))
print(f"Media sui seed: F1 {punto:.3f}  IC95% [{lo:.3f}, {hi:.3f}]")
for c, f in zip(seed_cont, a.seeds):
    print(f"   {f}: {f1(c, tutti):.3f}")

for nome, c in base.items():
    diff = [m - f1(c, idx) for m, idx in zip(media_seed, campioni)]
    dlo, dhi = intervallo(diff)
    print(f"\nDifferenza media-seed - {nome}:")
    print(f"   {punto - f1(c, tutti):+.3f}  IC95% [{dlo:+.3f}, {dhi:+.3f}]")
