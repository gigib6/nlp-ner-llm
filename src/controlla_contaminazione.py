"""Controllo di contaminazione del benchmark (Sezione 2.3 della relazione).

Verifica, confrontando le sequenze di token:
    - quante delle frasi del test (data/test_subset.jsonl) compaiono in train_it o val_it;
    - quante frasi sono condivise tra train_it e val_it;
    - quanti duplicati ci sono dentro train_it;
    - che gli esempi few-shot e il set di sviluppo non contengano frasi del test.
Ogni controllo è fatto due volte: uguaglianza esatta dei token (il criterio della
relazione) e, come controllo più largo, ignorando maiuscole, punteggiatura e spazi.

Uso:
    .venv/bin/python src/controlla_contaminazione.py
Richiede `datasets` e la connessione a Hugging Face al primo avvio.
"""

import json
import unicodedata
from collections import Counter

from datasets import load_dataset


def esatta(tokens):
    return tuple(tokens)


def larga(tokens):
    """Minuscole, senza punteggiatura: individua quasi-duplicati banali."""
    parole = []
    for t in tokens:
        t = "".join(c for c in t.lower() if not unicodedata.category(c).startswith("P"))
        if t.strip():
            parole.append(t)
    return tuple(parole)


test = [json.loads(r) for r in open("data/test_subset.jsonl")]
dev = [json.loads(r) for r in open("data/dev_subset.jsonl")]
esempi = json.load(open("src/esempi_few_shot.json"))

print("Carico train_it e val_it da Babelscape/wikineural...")
train = load_dataset("Babelscape/wikineural", split="train_it")["tokens"]
val = load_dataset("Babelscape/wikineural", split="val_it")["tokens"]
print(f"Frasi: test (sottoinsieme) {len(test)}, train_it {len(train)}, val_it {len(val)}\n")

esito_ok = True
for nome, chiave in (("uguaglianza esatta dei token", esatta),
                     ("ignorando maiuscole e punteggiatura", larga)):
    tr = Counter(chiave(t) for t in train)
    va = Counter(chiave(t) for t in val)
    te = [chiave(r["tokens"]) for r in test]

    in_train = [r["id"] for r, k in zip(test, te) if k in tr]
    in_val = [r["id"] for r, k in zip(test, te) if k in va]
    train_val = sum(1 for k in tr if k in va)
    dup_train = sum(c - 1 for c in tr.values() if c > 1)
    dev_test = sum(1 for r in dev if chiave(r["tokens"]) in set(te))
    es_test = sum(1 for e in esempi if chiave(e["frase"].split()) in set(te))

    print(f"== {nome}")
    print(f"   frasi del test presenti in train_it:   {len(in_train)}" + (f"  id {in_train[:10]}" if in_train else ""))
    print(f"   frasi del test presenti in val_it:     {len(in_val)}" + (f"  id {in_val[:10]}" if in_val else ""))
    print(f"   frasi distinte comuni a train e val:   {train_val}")
    print(f"   duplicati interni a train_it:          {dup_train}")
    print(f"   frasi di sviluppo uguali a frasi test: {dev_test}")
    print(f"   esempi few-shot uguali a frasi test:   {es_test}\n")
    if chiave is esatta and (in_train or in_val or train_val or dup_train or dev_test or es_test):
        esito_ok = False

print("Esito (criterio della relazione, uguaglianza esatta):",
      "nessuna sovrapposizione" if esito_ok else "SOVRAPPOSIZIONI TROVATE, vedi sopra")
