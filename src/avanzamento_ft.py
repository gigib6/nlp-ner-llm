"""Mostra avanzamento ed ETA di una run di addestra_ft.py leggendo il log.

Uso:
    .venv/bin/python src/avanzamento_ft.py /tmp/opencode/ft_full_s0.log --epoche 4

Per un aggiornamento automatico ogni 10 secondi:
    watch -n 10 ".venv/bin/python src/avanzamento_ft.py /tmp/opencode/ft_full_s0.log --epoche 4"
"""

import argparse
import re
import sys
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("log")
    p.add_argument("--epoche", type=int, default=4,
                   help="epoche massime previste (early stopping escluso)")
    p.add_argument("--batch", type=int, default=32)
    p.add_argument("--eval_sec", type=float, default=40,
                   help="stima dei secondi di validazione a fine epoca")
    a = p.parse_args()

    testo = Path(a.log).read_text(errors="ignore")

    if "EXIT=" in testo:
        esito = testo.rsplit("EXIT=", 1)[1].strip()
        print(f"Run terminata (EXIT={esito}).")
        for riga in testo.splitlines():
            if riga.startswith("Migliore F1"):
                print(riga)

    righe = [r for r in testo.splitlines() if r.startswith("  epoca ")]
    if not righe:
        print("In attesa della prima riga di avanzamento (tokenizzazione/modello)...")
        return

    m = re.search(r"epoca (\d+) passo (\d+)/(\d+).*?([\d.]+) frasi/s", righe[-1])
    if not m:
        print("Ultima riga non riconosciuta:", righe[-1])
        return
    epoca, passo, per_epoca, velocita = (int(m.group(1)), int(m.group(2)),
                                        int(m.group(3)), float(m.group(4)))

    fatte = (epoca - 1) * per_epoca + passo
    totali = per_epoca * a.epoche
    rimaste = max(0, totali - fatte)

    sec_train = rimaste * a.batch / max(1e-9, velocita)
    # valutazioni: fine epoca corrente + una per ogni epoca successiva
    n_eval = (1 if passo < per_epoca else 0) + max(0, a.epoche - epoca)
    sec_eval = n_eval * a.eval_sec
    sec = sec_train + sec_eval

    def hms(s):
        s = int(round(s))
        return f"{s // 3600}h{(s % 3600) // 60:02d}m{s % 60:02d}s" if s >= 3600 \
            else f"{s // 60}m{s % 60:02d}s"

    print(f"Epoca {epoca}/{a.epoche}  passo {passo}/{per_epoca}")
    print(f"Avanzamento {100 * fatte / totali:5.1f}%  ({fatte}/{totali} passi)")
    print(f"Velocita'   {velocita:.0f} frasi/s")
    print(f"ETA         {hms(sec)}  (early stopping escluso)")
    print(f"            training {hms(sec_train)} + validazione {hms(sec_eval)}")

    # riepilogo delle epoche concluse
    for riga in testo.splitlines():
        if riga.startswith("Epoca ") and ": loss" in riga:
            print("  " + riga.strip())


if __name__ == "__main__":
    main()
