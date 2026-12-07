import argparse
import json
from collections import Counter
from pathlib import Path

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

N = 500
DATI = "data/test_subset.jsonl"
SISTEMI = {
    "bert_ft": "outputs/test_fine_tuned_wikineural_s0.jsonl",
    "gemini_zero": "outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl",
    "gemini_few": "outputs/test_few_shot_gemini-3.1-flash-lite.jsonl",
    "nickprock": "outputs/test_fine_tuned_nickprock.jsonl",
    "osiria": "outputs/test_fine_tuned_osiria.jsonl",
}

p = argparse.ArgumentParser()
p.add_argument("--senza_xlmr", action="store_true",
               help="esclude XLM-RoBERTa: riproduce la Tabella 11 (cinque sistemi)")
a = p.parse_args()

# Il secondo encoder entra nel conteggio solo quando le sue predizioni esistono;
# cosi' lo script resta eseguibile anche prima di averlo addestrato.
if Path("outputs/test_ft_xlmr_s0.jsonl").exists() and not a.senza_xlmr:
    SISTEMI["xlmr"] = "outputs/test_ft_xlmr_s0.jsonl"

dati = {}
for riga in open(DATI):
    r = json.loads(riga)
    dati[r["id"]] = r
ids = list(dati)[:N]


def predizioni(file):
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r["risposta_grezza"]
    out = {}
    for i in ids:
        toks = dati[i]["tokens"]
        tag, _ = risposta_a_tag(toks, risp[i])
        out[i] = {(x, y, ty) for _, ty, x, y in entita_da_tag(toks, tag)}
    return out


pred = {nome: predizioni(f) for nome, f in SISTEMI.items()}
n_sistemi = len(pred)

totale = 0
distribuzione = Counter()
solo_bert = []
nessuno = []
for i in ids:
    toks = dati[i]["tokens"]
    g_tag = [ETICHETTE[t] for t in dati[i]["ner_tags"]]
    gold = [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, g_tag)]
    for x, y, ty in gold:
        totale += 1
        trovata = {n for n in pred if (x, y, ty) in pred[n][i]}
        distribuzione[len(trovata)] += 1
        if not trovata:
            nessuno.append((i, " ".join(toks[x:y]), ty))
        elif trovata == {"bert_ft"}:
            solo_bert.append((i, " ".join(toks[x:y]), ty))

print(f"Sistemi: {', '.join(pred)}")
print(f"Entità gold: {totale}")
print(f"Trovate da tutti e {n_sistemi}: {distribuzione[n_sistemi]} "
      f"({distribuzione[n_sistemi] / totale:.1%})")
print(f"Non trovate da nessuno: {distribuzione[0]} ({distribuzione[0] / totale:.1%})")
print("\nDistribuzione per numero di sistemi che trovano l'entità:")
for k in range(n_sistemi + 1):
    print(f"  {k} sistemi: {distribuzione[k]:4d} ({distribuzione[k] / totale:5.1%})")

print(f"\nTrovate solo dal BERT fine-tuned ({len(solo_bert)}):")
for i, testo, ty in solo_bert[:20]:
    print(f"  ID {i}: '{testo}' [{ty}]")

print(f"\nNon trovate da nessun sistema ({len(nessuno)}):")
for i, testo, ty in nessuno:
    print(f"  ID {i}: '{testo}' [{ty}]")
