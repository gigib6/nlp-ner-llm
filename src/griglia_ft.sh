#!/usr/bin/env bash
# Curva di apprendimento: allena lo stesso modello su sottoinsiemi annidati di
# train_it (stesso --subset_seed), valuta ogni checkpoint sul test da 500 frasi
# e conserva stato.json + predizioni. I checkpoint vengono cancellati dopo
# l'inferenza per non riempire il disco (tranne quello della taglia piena, seed 0).
#
# Uso:
#   bash src/griglia_ft.sh 6          # 6 epoche, seed 0 1 2
#   bash src/griglia_ft.sh 4 1 2      # 4 epoche, solo seed 1 e 2
#
# Ripartibile: se le predizioni di una run esistono gia' (500 righe), la salta.
set -u
cd "$(dirname "$0")/.."

EPOCHE=${1:-6}
shift || true
if [ "$#" -gt 0 ]; then SEEDS=("$@"); else SEEDS=(0 1 2); fi

TAGLIE=(500 1000 2000 5000 10000 20000 44000 88000)
mkdir -p risultati/stato logs_ft outputs modelli

for n in "${TAGLIE[@]}"; do
  # 88400 e' la dimensione reale di train_it: --n_train 0 prende tutto il set,
  # mentre 88000 sarebbe un sottoinsieme. La taglia resta etichettata 88000.
  if [ "$n" -eq 88000 ]; then
    n_train=0
    n_vero=88400
  else
    n_train=$n
    n_vero=$n
  fi
  for s in "${SEEDS[@]}"; do
    tag="n${n}_s${s}"
    log="logs_ft/${tag}.log"
    out="modelli/ft_${tag}"
    pred="outputs/test_ft_${tag}.jsonl"

    if [ -s "$pred" ] && [ "$(wc -l < "$pred")" -ge 500 ]; then
      echo "[skip] $tag: predizioni gia' presenti"
      continue
    fi

    echo "[$(date +%H:%M:%S)] inizio $tag (n_train=$n_train, epoche=$EPOCHE, seed=$s)"
    PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
      .venv/bin/python src/addestra_ft.py \
        --n_train "$n_train" --subset_seed 0 --n_val 2000 \
        --epoche "$EPOCHE" --lr 3e-5 --batch 32 --max_len 384 \
        --seed "$s" --patience 2 --log_ogni 200 \
        --out "$out" > "$log" 2>&1
    esito=$?

    if [ $esito -ne 0 ] || [ ! -f "$out/stato.json" ]; then
      echo "[$(date +%H:%M:%S)] ERRORE $tag (exit $esito), vedi $log"
      echo "$n_vero,$s,$EPOCHE,,,,,$esito" >> risultati/griglia_errori.csv
      continue
    fi

    cp "$out/stato.json" "risultati/stato/${tag}.json"
    .venv/bin/python src/esegui_hf.py --modello "$out" \
        --dati data/test_subset.jsonl --n 500 --out "$pred" >> "$log" 2>&1
    esito_inf=$?

    if [ $esito_inf -ne 0 ] || [ ! -s "$pred" ]; then
      echo "[$(date +%H:%M:%S)] ERRORE inferenza $tag (exit $esito_inf), vedi $log"
      continue
    fi

    if [ "$n" -eq 88000 ] && [ "$s" -eq 0 ]; then
      echo "[$(date +%H:%M:%S)] fine $tag, checkpoint conservato in $out"
    else
      rm -rf "$out"
      echo "[$(date +%H:%M:%S)] fine $tag, checkpoint rimosso"
    fi
  done
done

echo "Griglia completata: $(date)"
.venv/bin/python src/riassumi_griglia.py
