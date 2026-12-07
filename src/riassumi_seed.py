"""Riepilogo delle run di fine-tuning: metriche per seed e media ± ds.

Calcola dai file di predizioni (formato standard dei JSONL in outputs/):
    - match esatto (P, R, F1)
    - match esatto senza MISC
    - match parziale (stesso tipo, confini sovrapposti)
    - solo confini (tipo ignorato)
e aggrega media e deviazione standard sui seed.

Uso:
    .venv/bin/python src/riassumi_seed.py outputs/test_ft_n88400_s*.jsonl
    .venv/bin/python src/riassumi_seed.py --n 300 outputs/test_ft_n88400_s*.jsonl
    .venv/bin/python src/riassumi_seed.py --out risultati/seed_xlmr.csv \
        outputs/test_ft_xlmr_s*.jsonl

Scrive risultati/seed.csv, o il file indicato con --out.
"""

import argparse
import json
import statistics
from pathlib import Path

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("files", nargs="+")
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=500)
p.add_argument("--out", default="risultati/seed.csv",
               help="CSV di uscita (per XLM-RoBERTa: risultati/seed_xlmr.csv)")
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


def valuta(file):
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]

    tp = {"esatto": 0, "parziale": 0, "solo confini": 0, "esatto_nomisc": 0}
    n_pred = n_gold = n_pred_nm = n_gold_nm = 0

    for i in ids:
        if i not in risp:
            raise SystemExit(f"{file}: manca la frase con id {i}")
        toks = dati[i]["tokens"]
        g_tag = [ETICHETTE[t] for t in dati[i]["ner_tags"]]
        p_tag, _ = risposta_a_tag(toks, risp[i])

        def entita(tag, senza_misc=False):
            return [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, tag)
                    if not (senza_misc and ty == "MISC")]

        G, P = entita(g_tag), entita(p_tag)
        G_nm, P_nm = entita(g_tag, True), entita(p_tag, True)

        n_pred += len(P)
        n_gold += len(G)
        tp["esatto"] += len(set(G) & set(P))
        tp["solo confini"] += len({(x, y) for x, y, _ in G} & {(x, y) for x, y, _ in P})

        n_pred_nm += len(P_nm)
        n_gold_nm += len(G_nm)
        tp["esatto_nomisc"] += len(set(G_nm) & set(P_nm))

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

    out = {}
    for nome, chiave, np_, ng in (
        ("esatto", "esatto", n_pred, n_gold),
        ("esatto_nomisc", "esatto_nomisc", n_pred_nm, n_gold_nm),
        ("parziale", "parziale", n_pred, n_gold),
        ("solo_confini", "solo confini", n_pred, n_gold),
    ):
        pr, rc, f = prf(tp[chiave], np_, ng)
        out[nome] = {"p": pr, "r": rc, "f1": f}
    return out


righe = []
for file in a.files:
    m = valuta(file)
    nome = Path(file).stem
    righe.append({"file": nome, **m})
    print(f"{nome:34} esatto {m['esatto']['f1']:.3f}  "
          f"senza MISC {m['esatto_nomisc']['f1']:.3f}  "
          f"parziale {m['parziale']['f1']:.3f}  "
          f"confini {m['solo_confini']['f1']:.3f}")

print()
metriche = [("esatto", "p"), ("esatto", "r"), ("esatto", "f1"),
            ("esatto_nomisc", "f1"), ("parziale", "f1"), ("solo_confini", "f1")]
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
with open(a.out, "w") as f:
    f.write("metrica," + ",".join(r["file"] for r in righe) + ",media,ds\n")
    for nome, campo in metriche:
        valori = [r[nome][campo] for r in righe]
        media = statistics.fmean(valori)
        ds = statistics.stdev(valori) if len(valori) > 1 else 0.0
        f.write(f"{nome}_{campo}," + ",".join(f"{v:.4f}" for v in valori)
                + f",{media:.4f},{ds:.4f}\n")
        print(f"{nome + ' ' + campo:20} media {media:.4f}  ds {ds:.4f}")
