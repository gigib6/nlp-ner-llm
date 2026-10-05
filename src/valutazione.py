import json
from seqeval.metrics import (classification_report, f1_score,
                             precision_score, recall_score)

ETICHETTE = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
             "B-LOC", "I-LOC", "B-MISC", "I-MISC"]

def a_etichette(tags):
    """Converte i numeri del dataset in stringhe BIO."""
    return [ETICHETTE[t] for t in tags]

def valuta(gold, pred):
    """gold e pred: liste di frasi, ciascuna una lista di tag BIO (stringhe)."""
    return {
        "precision": precision_score(gold, pred),
        "recall": recall_score(gold, pred),
        "f1": f1_score(gold, pred),
        "report": classification_report(gold, pred, digits=3),
    }

def senza_misc(sequenze):
    """Sostituisce i tag MISC con O (per la versione a tre tipi)."""
    return [[("O" if "MISC" in t else t) for t in frase] for frase in sequenze]

def carica_gold(percorso="data/test_subset.jsonl"):
    gold = []
    with open(percorso) as f:
        for riga in f:
            gold.append(a_etichette(json.loads(riga)["ner_tags"]))
    return gold

if __name__ == "__main__":
    gold = carica_gold()

    print("=== Test 1: gold contro se stesso (atteso F1 = 1.0) ===")
    r = valuta(gold, gold)
    print("F1:", r["f1"])
    print(r["report"])

    print("=== Test 2: predizione tutta 'O' (atteso F1 = 0.0) ===")
    tutto_o = [["O"] * len(frase) for frase in gold]
    print("F1:", valuta(gold, tutto_o)["f1"])

    print("=== Test 3: gold senza MISC contro gold senza MISC ===")
    g3 = senza_misc(gold)
    print("F1:", valuta(g3, g3)["f1"])