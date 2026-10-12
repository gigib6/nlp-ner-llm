import json

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag

N = 500
DATI = "data/test_subset.jsonl"
SISTEMI = {
    "gemini_zero": "outputs/test_zero_shot_gemini-3.1-flash-lite.jsonl",
    "gemini_few": "outputs/test_few_shot_gemini-3.1-flash-lite.jsonl",
    "nickprock": "outputs/test_fine_tuned_nickprock.jsonl",
    "osiria": "outputs/test_fine_tuned_osiria.jsonl",
}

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

totale = sbagliate_da_tutti = 0
sbagliate_da_nessuno = 0
esempi = []
for i in ids:
    toks = dati[i]["tokens"]
    g_tag = [ETICHETTE[t] for t in dati[i]["ner_tags"]]
    gold = [(x, y, ty) for _, ty, x, y in entita_da_tag(toks, g_tag)]
    for x, y, ty in gold:
        totale += 1
        trovate = sum((x, y, ty) in pred[n][i] for n in pred)
        if trovate == 0:
            sbagliate_da_tutti += 1
            esempi.append((i, " ".join(toks[x:y]), ty))
        if trovate == len(pred):
            sbagliate_da_nessuno += 1

print(f"Entità gold: {totale}")
print(f"Trovate (match esatto) da tutti e 4 i sistemi: {sbagliate_da_nessuno} ({sbagliate_da_nessuno / totale:.1%})")
print(f"Non trovate da nessuno dei 4 sistemi: {sbagliate_da_tutti} ({sbagliate_da_tutti / totale:.1%})")
print("\nEsempi di entità gold non trovate da nessun sistema:")
for i, testo, ty in esempi:
    print(f"  ID {i}: '{testo}' [{ty}]")