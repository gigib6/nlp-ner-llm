"""Figura del confronto tra encoder: BERT italiano vs XLM-RoBERTa.

Calcola l'F1 a match esatto sul benchmark di 500 frasi dai file di predizioni,
mostra i singoli seed, la media e la deviazione standard. Salva PDF e PNG in
report/figura_encoder.*.

Uso:
    .venv/bin/python src/figura_encoder.py
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

DATI = "data/test_subset.jsonl"
N = 500
GRUPPI = [
    ("Italian BERT\n(dbmdz, 3 seeds)", [f"outputs/test_ft_n88400_s{s}.jsonl" for s in range(3)]),
    ("XLM-RoBERTa\n(xlm-roberta-base, 2 seeds)", [f"outputs/test_ft_xlmr_s{s}.jsonl" for s in range(2)]),
]
RIFERIMENTO = ("nickprock 0.967", 0.967)
UNIBO = os.environ.get("FIG_UNIBO") == "1"

dati = {}
for riga in open(DATI):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:N]


def f1_esatto(file):
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]
    tp = n_pred = n_gold = 0
    for i in ids:
        s = dati[i]
        toks = s["tokens"]
        g_tag = [ETICHETTE[t] for t in s["ner_tags"]]
        p_tag, _ = risposta_a_tag(toks, risp[i])
        G = {(x, y, ty) for _, ty, x, y in entita_da_tag(toks, g_tag)}
        P = {(x, y, ty) for _, ty, x, y in entita_da_tag(toks, p_tag)}
        tp += len(G & P)
        n_pred += len(P)
        n_gold += len(G)
    return 2 * tp / (n_pred + n_gold)


def media_ds(v):
    m = sum(v) / len(v)
    if len(v) < 2:
        return m, 0.0
    ds = (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5
    return m, ds


fig, ax = plt.subplots(figsize=(5.6, 3.8))
colori = ["#bb2e29", "#53565a"] if UNIBO else ["#c53030", "#2b6cb0"]
for pos, ((nome, files), colore) in enumerate(zip(GRUPPI, colori)):
    valori = [f1_esatto(f) for f in files]
    m, ds = media_ds(valori)
    ax.errorbar(pos, m, yerr=ds, fmt="o", color=colore, markersize=9,
                capsize=6, linewidth=1.6, zorder=4)
    ax.scatter([pos - 0.055] * len(valori), valori, color=colore, s=22,
               alpha=0.75, zorder=3)
    ax.annotate(f"{m:.3f} ± {ds:.3f}", (pos, m + ds + 0.0018), ha="center",
                va="bottom", fontsize=9, color=colore, fontweight="bold")
    for v in valori:
        ax.annotate(f"{v:.3f}", (pos + 0.06, v), ha="left", va="center",
                    fontsize=7.5, color=colore)

ax.axhline(RIFERIMENTO[1], color="#53565a" if UNIBO else "#4a5568", linestyle="--", linewidth=1.0)
ax.annotate(RIFERIMENTO[0], (-0.52, RIFERIMENTO[1] + 0.0008), ha="left",
            va="bottom", fontsize=7.5, color="#53565a" if UNIBO else "#4a5568")

ax.set_xticks(range(len(GRUPPI)))
ax.set_xticklabels([nome for nome, _ in GRUPPI], fontsize=9)
ax.set_ylabel("Entity F1 (exact match, test 500)")
ax.set_ylim(0.930, 0.980)
ax.set_xlim(-0.55, 1.45)
ax.grid(axis="y", alpha=0.25, linewidth=0.6)
ax.set_axisbelow(True)
fig.tight_layout()

uscita = Path("slide") if UNIBO else Path("report")
uscita.mkdir(exist_ok=True)
for ext in ("pdf", "png"):
    fig.savefig(uscita / f"figura_encoder.{ext}", dpi=200)
print(f"Scritto {uscita}/figura_encoder.pdf/.png")
