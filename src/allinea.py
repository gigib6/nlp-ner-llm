import json
import re

TIPI = {"PER", "LOC", "ORG", "MISC"}
RECINTO = "`" * 3


def estrai_json(testo):
    """Legge un array JSON dalla risposta grezza. Ritorna (lista, errore)."""
    t = testo.strip()
    t = re.sub(r"^" + RECINTO + r"(?:json)?\s*|\s*" + RECINTO + r"$", "", t)
    try:
        dati = json.loads(t)
    except json.JSONDecodeError:
        m = re.search(r"\[.*\]", t, re.DOTALL)
        if not m:
            return None, "json_non_valido"
        try:
            dati = json.loads(m.group(0))
        except json.JSONDecodeError:
            return None, "json_non_valido"
    if not isinstance(dati, list):
        return None, "non_e_una_lista"
    return dati, None


def trova(sotto, tokens, usati, minuscolo=False):
    """Prima occorrenza di 'sotto' in tokens non sovrapposta a token già usati."""
    f = str.lower if minuscolo else (lambda s: s)
    a = [f(x) for x in sotto]
    b = [f(x) for x in tokens]
    n = len(a)
    for i in range(len(b) - n + 1):
        if b[i:i + n] == a and not any(j in usati for j in range(i, i + n)):
            return i
    return None


def risposta_a_tag(tokens, risposta):
    """Ritorna (tag BIO, diagnostica)."""
    diag = {
        "errore": None,
        "non_allineate": [],
        "scartate": [],
        "n_pred": 0,
        "sovrapposte": [],
        "assenti": [],
    }
    tag = ["O"] * len(tokens)

    dati, err = estrai_json(risposta)
    if err:
        diag["errore"] = err
        return tag, diag

    usati = set()
    for e in dati:
        if not isinstance(e, dict) or "text" not in e or "type" not in e:
            diag["scartate"].append(e)
            continue
        tipo = str(e["type"]).strip().upper()
        sotto = str(e["text"]).split()
        if tipo not in TIPI or not sotto:
            diag["scartate"].append(e)
            continue
        diag["n_pred"] += 1

        i = trova(sotto, tokens, usati)
        if i is None:
            i = trova(sotto, tokens, usati, minuscolo=True)
        if i is None:
            # il testo c'è nella frase, ma quelle posizioni sono già occupate?
            if trova(sotto, tokens, set(), minuscolo=True) is not None:
                diag["sovrapposte"].append(e)
            else:
                diag["assenti"].append(e)
            diag["non_allineate"].append(e)
            continue

        tag[i] = "B-" + tipo
        for j in range(i + 1, i + len(sotto)):
            tag[j] = "I-" + tipo
        usati.update(range(i, i + len(sotto)))
    return tag, diag