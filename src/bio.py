ETICHETTE = ["O", "B-PER", "I-PER", "B-ORG", "I-ORG",
             "B-LOC", "I-LOC", "B-MISC", "I-MISC"]


def entita_da_tag(tokens, tag):
    """Da tag BIO (stringhe) a lista di (testo, tipo, inizio, fine).
    Un I- senza B- precedente apre una nuova entità, come fa seqeval."""
    entita = []
    inizio, tipo = None, None
    for i, t in enumerate(tag + ["O"]):  # "O" finale chiude l'ultima entità
        inizia_nuova = t.startswith("B-") or (t.startswith("I-") and t[2:] != tipo)
        if t == "O" or inizia_nuova:
            if tipo is not None:
                entita.append((" ".join(tokens[inizio:i]), tipo, inizio, i))
                tipo = None
            if inizia_nuova:
                inizio, tipo = i, t[2:]
    return entita


if __name__ == "__main__":
    toks = ["Bora", "Bora", "è", "bella"]
    print(entita_da_tag(toks, ["B-LOC", "I-LOC", "O", "O"]))
    