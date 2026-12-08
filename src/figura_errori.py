"""Figura delle categorie di errore per sistema (barre 100% impilate).

Ricalcola le categorie con la stessa logica di src/analisi_errori.py e salva
report/figura_errori.pdf/.png.

Uso:
    .venv/bin/python src/figura_errori.py
"""

import json
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

SISTEMI = [
    ("BERT ft", "outputs/test_fine_tuned_wikineural_s0.jsonl"),
    ("nickprock", "outputs/test_fine_tuned_nickprock.jsonl"),
    ("Gemini few", "outputs/test_few_shot_gemini-3.1-flash-lite.jsonl"),
    ("Gemini zero", "outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl"),
    ("osiria", "outputs/test_fine_tuned_osiria.jsonl"),
]

UNIBO = os.environ.get("FIG_UNIBO") == "1"
CATEGORIE = [
    ("corretta", "correct", "#e6e7e9" if UNIBO else "#2f855a"),
    ("tipo_sbagliato", "type", "#e8c0bc" if UNIBO else "#ecc94b"),
    ("confini_sbagliati", "boundaries", "#c98a86" if UNIBO else "#ed8936"),
    ("confini_e_tipo_sbagliati", "boundaries+type", "#a55652" if UNIBO else "#c05621"),
    ("in_piu_non_nel_gold", "spurious", "#8c1d1a" if UNIBO else "#9b2c2c"),
    ("mancante", "missing", "#bb2e29" if UNIBO else "#e53e3e"),
]

dati = {}
for riga in open("data/test_subset.jsonl"):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:500]


def sovrappone(x, y):
    return x[0] < y[1] and y[0] < x[1]


def categorie(file):
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]
    cat = {c: 0 for c, _, _ in CATEGORIE}
    for i in ids:
        toks = dati[i]["tokens"]
        g_tag = [ETICHETTE[t] for t in dati[i]["ner_tags"]]
        p_tag, _ = risposta_a_tag(toks, risp[i])
        G = [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, g_tag)]
        P = [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, p_tag)]
        gs = set(G)
        for pr in P:
            if pr in gs:
                cat["corretta"] += 1
                continue
            sovr = [g for g in G if sovrappone(g, pr)]
            if not sovr:
                cat["in_piu_non_nel_gold"] += 1
            elif any(g[:2] == pr[:2] for g in sovr):
                cat["tipo_sbagliato"] += 1
            elif any(g[2] == pr[2] for g in sovr):
                cat["confini_sbagliati"] += 1
            else:
                cat["confini_e_tipo_sbagliati"] += 1
        for g in G:
            if not any(sovrappone(g, pr) for pr in P):
                cat["mancante"] += 1
    return cat


risultati = {nome: categorie(file) for nome, file in SISTEMI}

fig, ax = plt.subplots(figsize=(6.4, 3.4))
sinistra = [0.0] * len(SISTEMI)
for chiave, etichetta, colore in CATEGORIE:
    valori = [risultati[n][chiave] / sum(risultati[n].values()) * 100 for n, _ in SISTEMI]
    ax.barh([n for n, _ in SISTEMI], valori, left=sinistra, color=colore,
            label=etichetta, height=0.62, edgecolor="white", linewidth=0.4)
    for j, v in enumerate(valori):
        if v >= 4.5:
            ax.text(sinistra[j] + v / 2, j, f"{v:.0f}", ha="center", va="center",
                    fontsize=7, color="#333" if chiave in ("tipo_sbagliato", "corretta") else "white")
    sinistra = [s + v for s, v in zip(sinistra, valori)]

ax.set_xlim(0, 100)
ax.set_xlabel("Percentage of classified items")
ax.invert_yaxis()
ax.grid(axis="x", alpha=0.25, linewidth=0.6)
ax.set_axisbelow(True)
ax.legend(ncol=3, fontsize=7.4, frameon=False, loc="upper center",
          bbox_to_anchor=(0.5, 1.22))
fig.tight_layout()

uscita = Path("slide") if UNIBO else Path("report")
uscita.mkdir(exist_ok=True)
for ext in ("pdf", "png"):
    fig.savefig(uscita / f"figura_errori.{ext}", dpi=200)
print(f"Scritto {uscita}/figura_errori.pdf/.png")
for nome, _ in SISTEMI:
    c = risultati[nome]
    print(f"{nome:14} corretta {c['corretta']:4d}  "
          f"tipo {c['tipo_sbagliato']:3d}  confini {c['confini_sbagliati']:3d}  "
          f"conf+tipo {c['confini_e_tipo_sbagliati']:3d}  "
          f"in più {c['in_piu_non_nel_gold']:3d}  mancante {c['mancante']:3d}")
