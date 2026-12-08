#!/usr/bin/env bash
# Sezione 5.7: esegue le varianti di prompt sulle prime 300 frasi del benchmark.
# Due code in parallelo (Gemini e Groq), ciascuna in ordine di priorità (handoff_simone.md).
# Se una run si ferma (quota giornaliera esaurita o errori del server), la coda aspetta
# e rilancia lo stesso comando: esegui.py riprende dalla frase a cui era arrivato.
# Si ferma da sola a FINE (default: 9 dicembre 2026 alle 18, poi si scrive la §5.7).
#
# Uso:   bash src/esegui_varianti.sh            (dalla cartella del progetto)
# Stato: wc -l outputs/test_zs_*_{gemini,groq}.jsonl outputs/test_fs_*_{gemini,groq}.jsonl

set -u
cd "$(dirname "$0")/.."

N=300
DATI=data/test_subset.jsonl
FINE=${FINE:-"2026-12-09 18:00"}
ATTESA=${ATTESA:-900}          # secondi tra un tentativo e l'altro quando una run si ferma
mkdir -p logs_varianti

fine_ts=$(date -d "$FINE" +%s)

# prompt|file di output|pausa (vuota = quella di default di esegui.py)
CODA_GEMINI=(
  "zs_parafrasi1|outputs/test_zs_parafrasi1_gemini.jsonl|"
  "zs_parafrasi2|outputs/test_zs_parafrasi2_gemini.jsonl|"
  "zs_parafrasi3|outputs/test_zs_parafrasi3_gemini.jsonl|"
  "few_shot|outputs/test_fs_ordine1_ripetizione_gemini.jsonl|"
  "zs_pretty|outputs/test_zs_pretty_gemini.jsonl|"
  "fs_ordine2|outputs/test_fs_ordine2_gemini.jsonl|"
  "fs_pretty|outputs/test_fs_pretty_gemini.jsonl|"
)
# Groq: prima le formulazioni zero-shot, poi la ripetizione del base few-shot e il JSON
# indentato few-shot (ognuna vale circa 215.000 token, più della quota giornaliera).
# Gemini: dopo la parafrasi 3 la ripetizione del base, poi le altre varianti se resta quota.
CODA_GROQ=(
  "zs_parafrasi1|outputs/test_zs_parafrasi1_groq.jsonl|"
  "zs_pretty|outputs/test_zs_pretty_groq.jsonl|"
  "zs_parafrasi2|outputs/test_zs_parafrasi2_groq.jsonl|"
  "zs_parafrasi3|outputs/test_zs_parafrasi3_groq.jsonl|"
  "few_shot|outputs/test_fs_ordine1_ripetizione_groq.jsonl|7"
  "fs_pretty|outputs/test_fs_pretty_groq.jsonl|7"
)

righe() { if [ -f "$1" ]; then wc -l < "$1"; else echo 0; fi; }

esegui_coda() {
  local provider=$1 modello=$2; shift 2
  local log="logs_varianti/${provider}.log"
  for voce in "$@"; do
    IFS='|' read -r prompt out pausa <<< "$voce"
    while [ "$(righe "$out")" -lt "$N" ]; do
      if [ "$(date +%s)" -ge "$fine_ts" ]; then
        echo "[$(date '+%d/%m %H:%M')] $provider: raggiunta la scadenza $FINE, mi fermo" >> "$log"
        return
      fi
      echo "[$(date '+%d/%m %H:%M')] $provider $prompt: $(righe "$out")/$N, avvio" >> "$log"
      extra=()
      [ -n "$pausa" ] && extra=(--pausa "$pausa")
      .venv/bin/python src/esegui.py --provider "$provider" --modello "$modello" \
        --prompt "$prompt" --dati "$DATI" --n "$N" --out "$out" "${extra[@]}" >> "$log" 2>&1
      if [ "$(righe "$out")" -lt "$N" ]; then
        echo "[$(date '+%d/%m %H:%M')] $provider $prompt: fermo a $(righe "$out")/$N, riprovo tra $((ATTESA / 60)) min" >> "$log"
        sleep "$ATTESA"
      fi
    done
    echo "[$(date '+%d/%m %H:%M')] $provider $prompt: completata" >> "$log"
  done
  echo "[$(date '+%d/%m %H:%M')] $provider: coda finita" >> "$log"
}

esegui_coda gemini gemini-3.1-flash-lite "${CODA_GEMINI[@]}" &
esegui_coda groq openai/gpt-oss-120b "${CODA_GROQ[@]}" &
wait
echo "[$(date '+%d/%m %H:%M')] tutte le code terminate" >> logs_varianti/gemini.log
