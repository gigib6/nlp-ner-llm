"""Compila le slide: slide/slide.md -> slide/slide.pdf.

Pipeline: Markdown -> HTML -> PDF (WeasyPrint), come la relazione.
Ogni slide è separata da una riga `---`; il commento `<!-- layout: nome -->`
all'inizio di un blocco applica una classe alla sezione (per esempio
`copertina`).

Uso:
    .venv/bin/python src/compila_slide.py
    .venv/bin/python src/compila_slide.py --html   # tiene anche l'HTML
"""

import argparse
import re
from pathlib import Path

import markdown
from weasyprint import HTML

BASE = Path(__file__).resolve().parent.parent
SLIDE = BASE / "slide"

RE_LAYOUT = re.compile(r"<!--\s*layout:\s*([\w-]+)\s*-->")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--md", default=str(SLIDE / "slide.md"))
    p.add_argument("--out", default=str(SLIDE / "slide.pdf"))
    p.add_argument("--html", action="store_true", help="conserva anche slide.html")
    a = p.parse_args()

    sorgente = Path(a.md).read_text(encoding="utf-8")
    blocchi = [b.strip() for b in re.split(r"(?m)^---\s*$", sorgente) if b.strip()]

    sezioni = []
    for i, blocco in enumerate(blocchi, 1):
        layout = ""
        m = RE_LAYOUT.search(blocco)
        if m:
            layout = m.group(1)
            blocco = (blocco[: m.start()] + blocco[m.end():]).strip()
        corpo = markdown.markdown(
            blocco,
            extensions=["tables", "fenced_code", "sane_lists", "md_in_html"],
        )
        numero = "" if layout == "copertina" else f'<div class="numero">{i}</div>'
        sezioni.append(
            f'<section class="slide {layout}">{corpo}{numero}</section>'
        )

    css = (SLIDE / "stile_slide.css").read_text(encoding="utf-8")
    documento = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Named Entity Recognition in Italian: prompting vs fine-tuning</title>
<style>
{css}
</style>
</head>
<body>
{''.join(sezioni)}
</body>
</html>
"""

    html_path = SLIDE / "slide.html"
    html_path.write_text(documento, encoding="utf-8")
    HTML(string=documento, base_url=str(BASE)).write_pdf(a.out)
    print(f"Scritte {len(sezioni)} slide in {a.out}")
    if not a.html:
        html_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
