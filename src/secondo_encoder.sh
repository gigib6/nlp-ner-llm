#!/usr/bin/env bash
# Secondo encoder: XLM-RoBERTa (architettura RoBERTa, tokenizer sentencepiece)
# Stesso protocollo: 4 epoche, lr 3e-5, batch effettivo 32, max_len 384, patience 2
# Taglia piena (88.400 frasi), 2 seed (0, 1). Valutazione su test 500 frasi.
# XLM-RoBERTa base (278M parametri) non entra in 8 GB con batch 32: usiamo
# micro-batch 8 e accumulo 4, cosi' il batch effettivo resta 32 e lo schedule
# (lr, warmup, epoche) e' identico a quello del BERT italiano.

set -u
cd "$(dirname "$0")/.."

MODEL="xlm-roberta-base"
EPOCHE=4
SEEDS=(0 1)
N_VAL=2000
SUBSET_SEED=0

mkdir -p modelli logs_ft outputs risultati/stato

for s in "${SEEDS[@]}"; do
    tag="xlmr_s${s}"
    out="modelli/ft_${tag}"
    log="logs_ft/${tag}.log"
    pred="outputs/test_ft_${tag}.jsonl"
    stato="risultati/stato/${tag}.json"

    if [ -s "$pred" ] && [ "$(wc -l < "$pred")" -ge 500 ]; then
        echo "[skip] $tag: predizioni gia' presenti"
        continue
    fi

    echo "[$(date +%H:%M:%S)] inizio $tag (modello=$MODEL, epoche=$EPOCHE, seed=$s)"
    PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
      .venv/bin/python src/addestra_ft.py \
        --modello "$MODEL" \
        --n_train 0 --subset_seed "$SUBSET_SEED" --n_val "$N_VAL" \
        --epoche "$EPOCHE" --lr 3e-5 --batch 8 --accum 4 --max_len 384 \
        --seed "$s" --patience 2 --log_ogni 200 \
        --out "$out" > "$log" 2>&1
    esito=$?

    if [ $esito -ne 0 ] || [ ! -f "$out/stato.json" ]; then
        echo "[$(date +%H:%M:%S)] ERRORE $tag (exit $esito), vedi $log"
        continue
    fi

    cp "$out/stato.json" "$stato"
    .venv/bin/python src/esegui_hf.py --modello "$out" \
        --dati data/test_subset.jsonl --n 500 --out "$pred" >> "$log" 2>&1
    esito_inf=$?

    if [ $esito_inf -ne 0 ] || [ ! -s "$pred" ]; then
        echo "[$(date +%H:%M:%S)] ERRORE inferenza $tag (exit $esito_inf)"
        continue
    fi

    rm -rf "$out"
    echo "[$(date +%H:%M:%S)] fine $tag, checkpoint rimosso"
done

echo "Secondo encoder completato: $(date)"
.venv/bin/python src/riassumi_seed.py --out risultati/seed_xlmr.csv outputs/test_ft_xlmr_s*.jsonl