"""Figura della curva di apprendimento: F1 sul test da 500 frasi vs taglia del training set.

Legge risultati/griglia_riassunto.csv (prodotto da src/riassumi_griglia.py) e
disegna media ± ds sui seed, con le linee di riferimento dei sistemi a prompting
e di nickprock. Salva PDF e PNG in report/figura_curva_apprendimento.*

Uso:
    .venv/bin/python src/figura_curva.py
"""

import csv
import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter

# Riferimenti sul test da 500 frasi (match esatto), vedi note.md
UNIBO = os.environ.get("FIG_UNIBO") == "1"
COLORE_CURVA = "#bb2e29" if UNIBO else "#c53030"

RIFERIMENTI = [
    ("nickprock (supervised)", 0.967, "#53565a" if UNIBO else "#2b6cb0", "--"),
    ("Gemini few-shot", 0.912, "#a06a1f" if UNIBO else "#b7791f", ":"),
    ("Gemini zero-shot", 0.903, "#7a5a2e" if UNIBO else "#975a16", ":"),
]

taglie, medie, dev = [], [], []
with open("risultati/griglia_riassunto.csv") as f:
    for r in csv.DictReader(f):
        taglie.append(int(r["n"]))
        medie.append(float(r["f1_test_media"]))
        dev.append(float(r["f1_test_ds"]))

fig, ax = plt.subplots(figsize=(6.6, 4.4))
ax.errorbar(taglie, medie, yerr=dev, marker="o", color=COLORE_CURVA,
            capsize=3, linewidth=1.8, markersize=5.5,
            label="Italian BERT fine-tuned (mean ± sd, 3 seeds)")

for nome, valore, colore, stile in RIFERIMENTI:
    ax.axhline(valore, color=colore, linestyle=stile, linewidth=1.1, label=nome)

# Etichette dei valori: sopra i punti della curva
for i, (x, y) in enumerate(zip(taglie, medie)):
    if i == 0:  # il primo punto è vicino all'asse: etichetta a destra
        ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(9, -4),
                    ha="left", fontsize=7.5, color=COLORE_CURVA, fontweight="bold")
    elif i == 2:  # vicino alle linee dei riferimenti: etichetta sotto
        ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, -14),
                    ha="center", fontsize=7.5, color=COLORE_CURVA, fontweight="bold")
    else:
        ax.annotate(f"{y:.3f}", (x, y), textcoords="offset points", xytext=(0, 9),
                    ha="center", fontsize=7.5, color=COLORE_CURVA, fontweight="bold")

ax.set_xscale("log")
ax.xaxis.set_major_locator(FixedLocator(taglie))
ax.xaxis.set_major_formatter(
    FixedFormatter(["500", "1k", "2k", "5k", "10k", "20k", "44k", "88,4k"]))
ax.set_xlim(430, 105000)

ax.set_xlabel("Training sentences (logarithmic scale)")
ax.set_ylabel("Entity F1 (exact match, test 500)")
ax.set_ylim(0.53, 1.00)
ax.grid(alpha=0.25, linewidth=0.6)
ax.legend(fontsize=7.5, loc="lower right", frameon=False)
fig.tight_layout()

uscita = Path("slide") if UNIBO else Path("report")
uscita.mkdir(exist_ok=True)
for ext in ("pdf", "png"):
    fig.savefig(uscita / f"figura_curva_apprendimento.{ext}", dpi=200)
print(f"Scritto {uscita}/figura_curva_apprendimento.pdf/.png")
