"""Converte la relazione .docx in Markdown per la pipeline report/relazione.md.

Uso:
    .venv/bin/python src/docx_a_md.py "relazione/....docx" > report/relazione.md

- Heading 1 -> blocco copertina, Heading 2 -> sezione (#), Heading 3 -> sottosezione (##)
- List Paragraph con numerazione -> elenco puntato
- Tabelle -> tabelle Markdown
- Grassetto e corsivo dei run -> ** e *
- I paragrafi che iniziano con "Tabella N." diventano didascalie
"""

import re
import sys

import docx
from docx.oxml.ns import qn


def inline(par):
    out = []
    for r in par.runs:
        t = r.text
        if not t:
            continue
        if r.bold and r.italic:
            t = f"***{t}***"
        elif r.bold:
            t = f"**{t}**"
        elif r.italic:
            t = f"*{t}*"
        out.append(t)
    testo = "".join(out).strip()
    # normalizza spazi multipli lasciati dalla formattazione
    return re.sub(r"[ \t]{2,}", " ", testo)


def cella(t):
    return t.replace("|", "\\|").replace("\n", " ").strip()


def tabella_md(t):
    righe = []
    for row in t.rows:
        righe.append([cella(c.text) for c in row.cells])
    if not righe:
        return ""
    larghezza = max(len(r) for r in righe)
    righe = [r + [""] * (larghezza - len(r)) for r in righe]
    out = ["| " + " | ".join(righe[0]) + " |",
           "|" + "|".join(["---"] * larghezza) + "|"]
    for r in righe[1:]:
        out.append("| " + " | ".join(r) + " |")
    return "\n".join(out)


def converti(path):
    d = docx.Document(path)
    body = d.element.body
    par_map = {id(p._p): p for p in d.paragraphs}
    tbl_iter = iter(d.tables)
    blocchi = []
    in_riferimenti = False

    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            p = par_map.get(id(child))
            if p is None:
                continue
            stile = p.style.name
            testo = inline(p)
            if not testo:
                continue

            if stile == "Heading 1":
                blocchi.append(("titolo", testo))
                continue
            if stile == "Heading 2":
                in_riferimenti = "Riferimenti" in testo or "Bibliografia" in testo
                blocchi.append(("h1", testo))
                continue
            if stile == "Heading 3":
                blocchi.append(("h2", testo))
                continue
            if stile == "Code":
                blocchi.append(("code", p.text))
                continue

            ha_num = (p._p.find(qn("w:pPr")) is not None
                      and p._p.find(qn("w:pPr")).find(qn("w:numPr")) is not None)
            if stile == "List Paragraph" and ha_num:
                if in_riferimenti:
                    blocchi.append(("voce", testo))
                else:
                    blocchi.append(("li", testo))
                continue

            if re.match(r"^Tabella\s+\d+\.", testo):
                blocchi.append(("didascalia", testo))
                continue

            blocchi.append(("p", testo))
        elif child.tag == qn("w:tbl"):
            t = next(tbl_iter, None)
            if t is not None:
                blocchi.append(("tabella", tabella_md(t)))

    return blocchi


def rendi(blocchi):
    out = []
    for tipo, testo in blocchi:
        if tipo == "titolo":
            out.append(
                '<div class="copertina">\n'
                '<div class="ateneo">ALMA MATER STUDIORUM &middot; UNIVERSIT&Agrave; DI BOLOGNA</div>\n'
                '<div class="corso">Corso di Laurea Magistrale in Informatica</div>\n'
                "<hr>\n"
                f'<div class="titolo">{testo}</div>'
            )
            in_copertina = True
        elif tipo == "p" and in_copertina:
            out.append(f'<div class="sottotitolo">{testo}</div>')
            in_copertina = False
        elif tipo == "h1":
            if in_copertina:
                out.append("</div>")
                in_copertina = False
            out.append(f"# {testo}")
        elif tipo == "h2":
            out.append(f"## {testo}")
        elif tipo == "li":
            out.append(f"- {testo}")
        elif tipo == "voce":
            out.append(f'<p class="voce">{testo}</p>')
        elif tipo == "didascalia":
            out.append(f'<p class="didascalia sopra">{testo}</p>')
        elif tipo == "tabella":
            out.append(testo)
        elif tipo == "code":
            out.append("```\n" + testo + "\n```")
        else:
            out.append(testo)
    return "\n\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(rendi(converti(sys.argv[1])))
