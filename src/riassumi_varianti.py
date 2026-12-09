"""Sezione 5.7: riepilogo delle varianti di prompt sulle prime 300 frasi.

Per ogni run completa (Tabella 8) calcola F1 esatto, F1 senza MISC, entità
scartate dall'allineamento e la differenza accoppiata dal prompt base della
stessa configurazione (bootstrap, 2.000 ricampionamenti, seed 0: gli stessi
di src/bootstrap.py). Calcola poi i due termini di confronto sulle stesse frasi:
deviazione standard tra seed del BERT fine-tuned e divario dal miglior prompt.

Uso:
    .venv/bin/python src/riassumi_varianti.py                     # stampa il riepilogo
    .venv/bin/python src/riassumi_varianti.py --aggiorna_relazione # riscrive la Tabella 8
    .venv/bin/python src/riassumi_varianti.py --aggiorna_relazione --aggiorna_slide

Scrive risultati/varianti.csv (una riga per run completa).
"""

import argparse
import csv
import json
import random
import statistics
from pathlib import Path

from allinea import risposta_a_tag
from bio import ETICHETTE, entita_da_tag
from valutazione import senza_misc, valuta

p = argparse.ArgumentParser()
p.add_argument("--dati", default="data/test_subset.jsonl")
p.add_argument("--n", type=int, default=300)
p.add_argument("--b", type=int, default=2000)
p.add_argument("--csv", default="risultati/varianti.csv")
p.add_argument("--relazione", default="report/relazione.md")
p.add_argument("--aggiorna_relazione", action="store_true",
               help="sostituisce le righe della Tabella 8 in report/relazione.md")
p.add_argument("--slide", default="slide/slide.md")
p.add_argument("--aggiorna_slide", action="store_true",
               help="sostituisce la tabella della slide sulla robustezza in slide/slide.md")
a = p.parse_args()

O = "outputs/"
COLONNE = [  # (provider, configurazione, intestazione, file del prompt base)
    ("gemini", "zero-shot", "Gemini zero-shot", O + "test_zero_shot_gemini-3.1-flash-lite.jsonl"),
    ("gemini", "few-shot", "Gemini few-shot", O + "test_few_shot_gemini-3.1-flash-lite.jsonl"),
    ("groq", "zero-shot", "Groq zero-shot", O + "test_zero_shot_groq-gpt-oss-120b.jsonl"),
    ("groq", "few-shot", "Groq few-shot", O + "test_few_shot_groq-gpt-oss-120b.jsonl"),
]
RIGHE = [  # (id variante, etichetta in tabella, configurazione, schema del file)
    ("base", "Base (original)", None, None),
    ("zs_parafrasi1", "Paraphrase 1", "zero-shot", "test_zs_parafrasi1_{p}.jsonl"),
    ("zs_parafrasi2", "Paraphrase 2", "zero-shot", "test_zs_parafrasi2_{p}.jsonl"),
    ("zs_parafrasi3", "Paraphrase 3", "zero-shot", "test_zs_parafrasi3_{p}.jsonl"),
    ("fs_ordine1_ripetizione", "Repetition of base", "few-shot",
     "test_fs_ordine1_ripetizione_{p}.jsonl"),
    ("fs_ordine2", "Example order (seed 999)", "few-shot", "test_fs_ordine2_{p}.jsonl"),  # pianificata, mai eseguita
    ("pretty", "Pretty format", None, None),  # zs_pretty o fs_pretty secondo la colonna
]
# etichette corte per la slide, nello stesso ordine di RIGHE
ETICHETTE_SLIDE = ["Base", "Paraphrase 1", "Paraphrase 2", "Paraphrase 3",
                   "Base repetition", "Example order", "Indented JSON"]
FT_SEED = [O + f"test_ft_n88400_s{s}.jsonl" for s in range(3)]

dati = [json.loads(r) for r in open(a.dati)][:a.n]
ids = [d["id"] for d in dati]
gold = [[ETICHETTE[t] for t in d["ner_tags"]] for d in dati]


def file_variante(riga, provider, conf):
    vid, _, conf_riga, schema = riga
    if vid == "base":
        return next(c[3] for c in COLONNE if c[0] == provider and c[1] == conf)
    if vid == "pretty":
        return O + ("test_zs_pretty_{p}.jsonl" if conf == "zero-shot"
                    else "test_fs_pretty_{p}.jsonl").format(p=provider)
    if vid.startswith("zs_parafrasi"):
        # la stessa parafrasi ha una run zero-shot e, se eseguita, una few-shot
        k = vid[-1]
        nome = "zs" if conf == "zero-shot" else "fs"
        return O + f"test_{nome}_parafrasi{k}_{provider}.jsonl"
    return O + schema.format(p=provider) if conf_riga == conf else None


def carica(file):
    """Tag predetti e diagnostica, oppure None se la run non copre le N frasi."""
    if file is None or not Path(file).exists():
        return None
    risp = {}
    for riga in open(file):
        r = json.loads(riga)
        risp[r["id"]] = r
    if not all(i in risp for i in ids):
        return {"parziale": sum(i in risp for i in ids)}
    pred, diag = [], {"assenti": 0, "sovrapposte": 0, "entita_predette": 0}
    tok_p, tok_r = [], []
    for d in dati:
        r = risp[d["id"]]
        tag, dg = risposta_a_tag(d["tokens"], r["risposta_grezza"])
        pred.append(tag)
        diag["assenti"] += len(dg["assenti"])
        diag["sovrapposte"] += len(dg["sovrapposte"])
        diag["entita_predette"] += dg["n_pred"]
        if r.get("token_prompt"):
            tok_p.append(r["token_prompt"])
            tok_r.append(r["token_risposta"])
    m = valuta(gold, pred)
    m_nm = valuta(senza_misc(gold), senza_misc(pred))
    return {"pred": pred, "p": m["precision"], "r": m["recall"], "f1": m["f1"],
            "f1_nomisc": m_nm["f1"], **diag,
            "token_prompt": round(statistics.fmean(tok_p)) if tok_p else "",
            "token_risposta": round(statistics.fmean(tok_r)) if tok_r else ""}


def conteggi(pred):
    out = []
    for d, g, t in zip(dati, gold, pred):
        G = {(x, y, ty) for _, ty, x, y in entita_da_tag(d["tokens"], g)}
        P = {(x, y, ty) for _, ty, x, y in entita_da_tag(d["tokens"], t)}
        tp = len(G & P)
        out.append((tp, len(P) - tp, len(G) - tp))
    return out


def f1(c, idx):
    tp = sum(c[i][0] for i in idx)
    fp = sum(c[i][1] for i in idx)
    fn = sum(c[i][2] for i in idx)
    return 2 * tp / (2 * tp + fp + fn) if tp else 0.0


n = len(ids)
random.seed(0)
campioni = [[random.randrange(n) for _ in range(n)] for _ in range(a.b)]


def differenza(c_var, c_base):
    diff = sorted(f1(c_var, idx) - f1(c_base, idx) for idx in campioni)
    tutti = range(n)
    return (f1(c_var, tutti) - f1(c_base, tutti),
            diff[int(0.025 * len(diff))], diff[int(0.975 * len(diff)) - 1])


def v3(x):
    return f"{x:.3f}"


def segno(x):
    return ("+" if x >= 0 else "−") + f"{abs(x) * 100:.1f}".replace(".", ",")


# --- calcolo ---
tabella, righe_csv, in_corso = {}, [], []
for prov, conf, intest, file_base in COLONNE:
    base = carica(file_base)
    c_base = conteggi(base["pred"])
    for riga in RIGHE:
        f = file_variante(riga, prov, conf)
        m = base if riga[0] == "base" else carica(f)
        if m is None:
            continue
        if "parziale" in m:
            in_corso.append(f"{f}: {m['parziale']}/{n}")
            continue
        d, lo, hi = (0.0, 0.0, 0.0) if riga[0] == "base" else differenza(conteggi(m["pred"]), c_base)
        tabella[(riga[0], intest)] = m["f1"]
        vid_csv = ("fs_" + riga[0][3:]
                   if conf == "few-shot" and riga[0].startswith("zs_parafrasi")
                   else riga[0])
        righe_csv.append({
            "variante": vid_csv, "provider": prov, "configurazione": conf,
            "f1_esatto": f"{m['f1']:.4f}", "precision": f"{m['p']:.4f}",
            "recall": f"{m['r']:.4f}", "f1_senza_misc": f"{m['f1_nomisc']:.4f}",
            "diff_da_base": f"{d:+.4f}", "ic95_basso": f"{lo:+.4f}", "ic95_alto": f"{hi:+.4f}",
            "assenti": m["assenti"], "sovrapposte": m["sovrapposte"],
            "entita_predette": m["entita_predette"], "token_prompt": m["token_prompt"],
            "token_risposta": m["token_risposta"], "file": f or file_base,
        })

# termini di confronto sulle stesse frasi
ft = [carica(f)["f1"] for f in FT_SEED]
ft_media, ft_ds = statistics.fmean(ft), statistics.stdev(ft)
miglior_base = max(tabella[("base", c[2])] for c in COLONNE)

# --- uscite ---
Path(a.csv).parent.mkdir(parents=True, exist_ok=True)
with open(a.csv, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(righe_csv[0]))
    w.writeheader()
    w.writerows(righe_csv)

print(f"Frasi: {n}. Run complete: {len(righe_csv)} (CSV in {a.csv})")
if in_corso:
    print("Run non complete (escluse):", *in_corso, sep="\n   ")

print("\nVarianti, differenza dal base della stessa colonna (punti F1, IC 95% bootstrap accoppiato):")
for r in righe_csv:
    if r["variante"] == "base":
        continue
    print(f"   {r['provider']:6} {r['configurazione']:9} {r['variante']:24} F1 {float(r['f1_esatto']):.3f}"
          f"  {segno(float(r['diff_da_base']))} [{segno(float(r['ic95_basso']))}; "
          f"{segno(float(r['ic95_alto']))}]  assenti {r['assenti']}, sovrapposte {r['sovrapposte']}")

print("\nDispersione tra formulazioni per colonna (esclusa la ripetizione del base):")
for _, _, intest, _ in COLONNE:
    valori = [v for (vid, col), v in tabella.items()
              if col == intest and vid != "fs_ordine1_ripetizione"]
    if len(valori) < 2:
        print(f"   {intest:17} {len(valori)} formulazione: nessuna dispersione da calcolare")
        continue
    print(f"   {intest:17} {len(valori)} formulazioni, max−min {max(valori) - min(valori):.4f}, "
          f"ds {statistics.stdev(valori):.4f}, media {statistics.fmean(valori):.4f}")
    rip = tabella.get(("fs_ordine1_ripetizione", intest))
    if rip is not None:
        print(f"   {'':17} ripetizione del base: {rip - tabella[('base', intest)]:+.4f}")

print(f"\nTermini di confronto ({n} frasi):")
print(f"   BERT fine-tuned, 3 seed: {', '.join(f'{x:.4f}' for x in ft)} -> media {ft_media:.4f}, ds {ft_ds:.4f}")
print(f"   miglior prompt base: {miglior_base:.4f}; divario {ft_media - miglior_base:.4f}")
print("   soglie dell'handoff sulla dispersione: <=0,01 divario solido; 0,01-0,03 da dichiarare; >=0,05 ridimensionare")

# Tabella 8 in Markdown, stesso formato della relazione
intest = "| Variant | " + " | ".join(c[2] for c in COLONNE) + " |"


def tabella_md(etichette, tieni_vuote=True):
    righe = [intest, "|---|---|---|---|---|"]
    for (vid, _, _, _), etichetta in zip(RIGHE, etichette):
        celle = [v3(tabella[(vid, c[2])]) if (vid, c[2]) in tabella else "–" for c in COLONNE]
        if tieni_vuote or any(x != "–" for x in celle):
            righe.append(f"| {etichetta} | " + " | ".join(celle) + " |")
    return righe


def sostituisci(percorso, righe):
    testo = Path(percorso).read_text()
    inizio = testo.index(intest)
    fine = testo.index("\n\n", inizio)
    Path(percorso).write_text(testo[:inizio] + "\n".join(righe) + testo[fine:])


def tabella_html(etichette):
    """Tabella HTML per la slide (th brevi), stesse righe non vuote della relazione."""
    righe = ["<thead><tr><th>Variant</th><th>Gemini zero</th><th>Gemini few</th>"
             "<th>Groq zero</th><th>Groq few</th></tr></thead>", "<tbody>"]
    for (vid, _, _, _), etichetta in zip(RIGHE, etichette):
        celle = [v3(tabella[(vid, c[2])]) if (vid, c[2]) in tabella else "–" for c in COLONNE]
        if any(x != "–" for x in celle):
            righe.append("<tr>" + "".join(f"<td>{x}</td>" for x in [etichetta, *celle]) + "</tr>")
    righe.append("</tbody>")
    return righe


def sostituisci_slide(percorso, righe):
    testo = Path(percorso).read_text()
    inizio = testo.index("<thead><tr><th>Variant</th>")
    fine = testo.index("</tbody>", inizio) + len("</tbody>")
    Path(percorso).write_text(testo[:inizio] + "\n".join(righe) + testo[fine:])


md = tabella_md([r[1] for r in RIGHE], tieni_vuote=False)  # senza righe tutte «–»
print("\nTabella 8:\n" + "\n".join(md))

if a.aggiorna_relazione:
    sostituisci(a.relazione, md)
    print(f"\nTabella 8 aggiornata in {a.relazione}")
if a.aggiorna_slide:
    # nella slide solo le righe con almeno un risultato, per non uscire dalla pagina
    sostituisci_slide(a.slide, tabella_html(ETICHETTE_SLIDE))
    print(f"Tabella della slide aggiornata in {a.slide}")
