import argparse
import json

import torch
from seqeval.metrics import f1_score
from transformers import AutoModelForTokenClassification, AutoTokenizer

from bio import ETICHETTE, entita_da_tag

p = argparse.ArgumentParser()
p.add_argument("--modello", required=True)
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=500)
p.add_argument("--out", required=True)
p.add_argument("--mappa_misc", action="store_true",
               help="riconduce a 4 tipi: PER, LOC e ORG restano, tutto il resto diventa MISC")
a = p.parse_args()

tok = AutoTokenizer.from_pretrained(a.modello)
mod = AutoModelForTokenClassification.from_pretrained(a.modello)
mod.eval()
id2label = {int(k): v for k, v in mod.config.id2label.items()}
print("Etichette del modello:", id2label)


def collassa(v):
    if v == "O":
        return "O"
    if "-" in v:
        prefisso, tipo = v.split("-", 1)
        prefisso += "-"
    else:
        prefisso, tipo = "", v
    return prefisso + (tipo if tipo in ("PER", "LOC", "ORG") else "MISC")


def a_bio(tag):
    """Da tipi 'piatti' a tag BIO: token consecutivi con lo stesso tipo = una sola entità."""
    out, prec = [], "O"
    for t in tag:
        if t == "O":
            out.append("O")
        else:
            out.append(("I-" if t == prec else "B-") + t)
        prec = t
    return out


if a.mappa_misc:
    id2label = {k: collassa(v) for k, v in id2label.items()}

piatte = all("-" not in v for v in id2label.values() if v != "O")
if piatte:
    if not all(v in ("O", "PER", "LOC", "ORG", "MISC") for v in id2label.values()):
        raise SystemExit("Etichette non riconosciute: incollami la riga qui sopra.")
    print("Etichette senza schema BIO: le converto (token consecutivi con lo stesso tipo = una sola entità)")
elif not all(v in ETICHETTE for v in id2label.values()):
    raise SystemExit("Le etichette non sono nel formato BIO atteso: incollami la riga qui sopra.")

righe = [json.loads(r) for r in open(a.dati)][:a.n]
gold, previsti = [], []

with open(a.out, "w") as out:
    for r in righe:
        enc = tok(r["tokens"], is_split_into_words=True, truncation=True, return_tensors="pt")
        with torch.no_grad():
            pred = mod(**enc).logits[0].argmax(-1).tolist()
        tag = ["O"] * len(r["tokens"])
        visti = set()
        for k, w in enumerate(enc.word_ids()):
            if w is None or w in visti:
                continue
            visti.add(w)
            tag[w] = id2label[pred[k]]
        if piatte:
            tag = a_bio(tag)

        ent = [{"text": t, "type": ty} for t, ty, _, _ in entita_da_tag(r["tokens"], tag)]
        out.write(json.dumps({
            "id": r["id"], "modello": a.modello, "prompt": "fine_tuned",
            "risposta_grezza": json.dumps(ent, ensure_ascii=False),
            "tag_diretti": tag,
        }, ensure_ascii=False) + "\n")
        gold.append([ETICHETTE[t] for t in r["ner_tags"]])
        previsti.append(tag)

print("F1 sui tag diretti:", round(f1_score(gold, previsti), 3))