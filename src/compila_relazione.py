"""Compila la relazione: report/relazione.md -> report/relazione.pdf.

Pipeline: Markdown -> HTML (python-markdown) -> PDF (WeasyPrint), senza LaTeX.
Le figure sono cercate in report/ e possono essere PDF o PNG.

Uso:
    .venv/bin/python src/compila_relazione.py
    .venv/bin/python src/compila_relazione.py --html   # tiene anche l'HTML
"""

import argparse
import re
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

BASE = Path(__file__).resolve().parent.parent
REPORT = BASE / "report"


CELLA = re.compile(r"(<t[dh][^>]*>)(.*?)(</t[dh]>)", re.S)
COMPOSTA = re.compile(r"(?<![\w.-])([\w./]+(?:-[\w./]+)+)")


def senza_a_capo_nei_composti(html):
    """Nelle celle delle tabelle le parole con trattino (zero-shot, nomi dei modelli)
    non vanno a capo sul trattino: le chiude in uno span con white-space: nowrap."""
    def cella(m):
        pezzi = re.split(r"(<[^>]+>)", m.group(2))  # solo il testo, non i tag
        pezzi = [x if x.startswith("<") else COMPOSTA.sub(r'<span class="nobr">\1</span>', x)
                 for x in pezzi]
        return m.group(1) + "".join(pezzi) + m.group(3)
    return CELLA.sub(cella, html)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sorgente", default=str(REPORT / "relazione.md"))
    p.add_argument("--uscita", default=str(REPORT / "relazione.pdf"))
    p.add_argument("--html", action="store_true", help="scrive anche l'HTML intermedio")
    a = p.parse_args()

    sorgente = Path(a.sorgente)
    if not sorgente.exists():
        sys.exit(f"Sorgente non trovato: {sorgente}")
    testo = sorgente.read_text(encoding="utf-8")

    corpo = markdown.markdown(
        testo,
        extensions=["tables", "fenced_code", "toc", "attr_list", "sane_lists"],
        extension_configs={"toc": {"title": "Contents", "toc_depth": "1-2"}},
    )

    corpo = senza_a_capo_nei_composti(corpo)

    css = (REPORT / "stile.css").read_text(encoding="utf-8")
    html = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        f"<title>Project report</title>\n<style>{css}</style>\n</head>\n"
        f"<body>\n{corpo}\n</body>\n</html>\n"
    )

    if a.html:
        Path(a.uscita).with_suffix(".html").write_text(html, encoding="utf-8")

    HTML(string=html, base_url=str(REPORT)).write_pdf(a.uscita)
    print(f"Scritto {a.uscita}")


if __name__ == "__main__":
    main()
