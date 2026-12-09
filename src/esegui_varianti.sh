#!/usr/bin/env bash
# Sezione 5.7: esegue le varianti di prompt sulle prime 300 frasi del benchmark.
# Per ogni provider lavorano due chiavi API in parallelo (una di Simo e una di Gigi), che
# attingono alla stessa coda in ordine di priorità. Ogni file di output è bloccato da chi lo
# sta scrivendo, così due chiavi non lavorano mai sullo stesso file. Se una chiave si ferma
# (quota esaurita o errori del server) rilascia il file, che l'altra chiave può continuare:
# esegui.py riprende dalla frase a cui era arrivato. La chiave ferma riprova dopo ATTESA.
# Si ferma da sola a FINE (default: 9 dicembre 2026 alle 18, poi si scrive la §5.7).
#
# Uso:   bash src/esegui_varianti.sh            (dalla cartella del progetto)
# Chiavi nel .env: GEMINI_API_KEY_SIMO, GEMINI_API_KEY_GIGI, GROQ_API_KEY_SIMO, GROQ_API_KEY_GIGI
# Stato: wc -l outputs/test_*_gemini.jsonl outputs/test_*_groq.jsonl
# Log:   logs_varianti/<provider>_<chiave>.log

set -u
cd "$(dirname "$0")/.."

N=300
DATI=data/test_subset.jsonl
FINE=${FINE:-"2026-12-09 18:00"}
ATTESA=${ATTESA:-900}          # secondi prima di riprovare quando una chiave si ferma
# Attesa di una sola chiave, cambiabile mentre lo script gira: un numero di secondi nel file
# logs_varianti/attesa_<provider>_<chiave> (es. attesa_groq_GIGI). Senza file vale ATTESA.
BLOCCHI=logs_varianti/blocchi  # una sottocartella per ogni file in lavorazione
mkdir -p logs_varianti "$BLOCCHI"
rmdir "$BLOCCHI"/* 2>/dev/null  # blocchi rimasti da un'esecuzione interrotta

fine_ts=$(date -d "$FINE" +%s)

# prompt|file di output|pausa (vuota = quella di default di esegui.py)
# Le run già complete vengono saltate.
CODA_GEMINI=(
  "zs_parafrasi1|outputs/test_zs_parafrasi1_gemini.jsonl|"
  "zs_parafrasi2|outputs/test_zs_parafrasi2_gemini.jsonl|"
  "zs_parafrasi3|outputs/test_zs_parafrasi3_gemini.jsonl|"
  "fs_parafrasi1|outputs/test_fs_parafrasi1_gemini.jsonl|"
  "fs_parafrasi2|outputs/test_fs_parafrasi2_gemini.jsonl|"
  "zs_pretty|outputs/test_zs_pretty_gemini.jsonl|"
)
# Gemini (scelta dell'8 dicembre sera, quota di circa 1.000 richieste il 9): parafrasi few-shot
# 1 e 2 (gli estremi della colonna zero-shot) e JSON indentato zero-shot. Restano fuori la
# ripetizione few-shot (ferma a 155/300), la parafrasi 3 few-shot, l'ordine esempi 2 e il JSON
# indentato few-shot.
# Groq: le run few-shot valgono circa 215.000 token l'una (pausa di 7 s tra le richieste).
# Resta fuori la ripetizione zero-shot (ferma a 157/300).
CODA_GROQ=(
  "zs_parafrasi1|outputs/test_zs_parafrasi1_groq.jsonl|"
  "zs_pretty|outputs/test_zs_pretty_groq.jsonl|"
  "zs_parafrasi2|outputs/test_zs_parafrasi2_groq.jsonl|"
  "zs_parafrasi3|outputs/test_zs_parafrasi3_groq.jsonl|"
  "few_shot|outputs/test_fs_ordine1_ripetizione_groq.jsonl|7"
  "fs_pretty|outputs/test_fs_pretty_groq.jsonl|7"
  "fs_parafrasi1|outputs/test_fs_parafrasi1_groq.jsonl|7"
  "fs_parafrasi2|outputs/test_fs_parafrasi2_groq.jsonl|7"
  "fs_parafrasi3|outputs/test_fs_parafrasi3_groq.jsonl|7"
)

righe() { if [ -f "$1" ]; then wc -l < "$1"; else echo 0; fi; }

lavora() {
  local provider=$1 modello=$2 chiave=$3; shift 3
  local nome="${provider}_${chiave##*_}"            # es. gemini_SIMO
  local attesa=$ATTESA
  local log="logs_varianti/${nome}.log"
  blocco=""
  trap '[ -n "$blocco" ] && rmdir "$blocco" 2>/dev/null' EXIT
  while true; do
    if [ "$(date +%s)" -ge "$fine_ts" ]; then
      echo "[$(date '+%d/%m %H:%M')] $nome: raggiunta la scadenza $FINE, mi fermo" >> "$log"
      return
    fi
    local mancanti=0 eseguita=0 riparti=0
    for voce in "$@"; do
      IFS='|' read -r prompt out pausa <<< "$voce"
      [ "$(righe "$out")" -ge "$N" ] && continue
      mancanti=1
      blocco="$BLOCCHI/$(basename "$out")"
      if ! mkdir "$blocco" 2>/dev/null; then blocco=""; continue; fi   # la sta facendo l'altra chiave
      eseguita=1
      echo "[$(date '+%d/%m %H:%M')] $nome $prompt: $(righe "$out")/$N, avvio" >> "$log"
      extra=()
      [ -n "$pausa" ] && extra=(--pausa "$pausa")
      .venv/bin/python src/esegui.py --provider "$provider" --modello "$modello" --chiave "$chiave" \
        --prompt "$prompt" --dati "$DATI" --n "$N" --out "$out" "${extra[@]}" >> "$log" 2>&1
      rmdir "$blocco" 2>/dev/null; blocco=""
      if [ "$(righe "$out")" -ge "$N" ]; then
        echo "[$(date '+%d/%m %H:%M')] $nome $prompt: completata" >> "$log"
        riparti=1; break                                # ricomincia dalla prima voce mancante
      fi
      attesa=$(cat "logs_varianti/attesa_$nome" 2>/dev/null || echo "$ATTESA")
      echo "[$(date '+%d/%m %H:%M')] $nome $prompt: fermo a $(righe "$out")/$N, riprovo tra $((attesa / 60)) min" >> "$log"
      break
    done
    if [ "$mancanti" -eq 0 ]; then
      echo "[$(date '+%d/%m %H:%M')] $nome: coda finita" >> "$log"
      return
    fi
    [ "$riparti" -eq 1 ] && continue
    if [ "$eseguita" -eq 0 ]; then sleep 60; else sleep "$attesa"; fi   # 60 s se tutto era bloccato dall'altra chiave
  done
}

lavora gemini gemini-3.1-flash-lite GEMINI_API_KEY_GIGI "${CODA_GEMINI[@]}" &
lavora gemini gemini-3.1-flash-lite GEMINI_API_KEY_SIMO "${CODA_GEMINI[@]}" &
lavora groq openai/gpt-oss-120b GROQ_API_KEY_GIGI "${CODA_GROQ[@]}" &
lavora groq openai/gpt-oss-120b GROQ_API_KEY_SIMO "${CODA_GROQ[@]}" &
wait
echo "[$(date '+%d/%m %H:%M')] tutte le code terminate" >> logs_varianti/fine.log
