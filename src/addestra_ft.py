"""Fine-tuning di un encoder per il NER su WikiNEuRal.

Addestra AutoModelForTokenClassification sul training set (default train_it),
seleziona l'epoca migliore su un sottoinsieme di validazione (default val_it)
con F1 a livello di entita' (seqeval) e salva il checkpoint in formato HF, cosi'
che src/esegui_hf.py possa valutarlo sul test senza modifiche.

Esempi:
    # prova veloce (misura la velocita' senza addestrare davvero)
    python src/addestra_ft.py --n_train 20000 --n_val 500 --epoche 1 \
        --max_steps 50 --out modelli/ft_prova

    # modello principale
    python src/addestra_ft.py --n_train 0 --n_val 2000 --epoche 4 \
        --lr 3e-5 --batch 32 --seed 0 --out modelli/ft_wikineural_s0

    # curva di apprendimento (sottoinsiemi annidati: stesso --subset_seed)
    python src/addestra_ft.py --n_train 5000 --subset_seed 0 --seed 0 \
        --out modelli/ft_5k_s0

Note:
- I sottoinsiemi di train sono annidati: con lo stesso --subset_seed,
  --n_train 5000 e' un prefisso di --n_train 10000.
- Il test (data/test_subset.jsonl) non viene mai toccato qui: la valutazione
  finale si fa con src/esegui_hf.py + src/valuta_run.py.
"""

import argparse
import json
import random
import time
from contextlib import nullcontext
from pathlib import Path

import torch
import transformers
from datasets import load_dataset
from seqeval.metrics import (classification_report, f1_score, precision_score,
                             recall_score)
from transformers import AutoModelForTokenClassification, AutoTokenizer

from bio import ETICHETTE


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--modello", default="dbmdz/bert-base-italian-cased")
    p.add_argument("--train_split", default="train_it")
    p.add_argument("--val_split", default="val_it")
    p.add_argument("--n_train", type=int, default=0,
                   help="numero di frasi di training (0 = tutte)")
    p.add_argument("--n_val", type=int, default=2000,
                   help="frasi di validazione per l'early stopping (0 = tutte)")
    p.add_argument("--subset_seed", type=int, default=0,
                   help="seed del sottoinsieme di training (annidato)")
    p.add_argument("--val_seed", type=int, default=123,
                   help="seed del sottoinsieme di validazione")
    p.add_argument("--epoche", type=int, default=4)
    p.add_argument("--lr", type=float, default=3e-5)
    p.add_argument("--batch", type=int, default=32,
                   help="dimensione del micro-batch")
    p.add_argument("--accum", type=int, default=1,
                   help="passi di accumulo del gradiente (batch effettivo = batch * accum)")
    p.add_argument("--max_len", type=int, default=384)
    p.add_argument("--weight_decay", type=float, default=0.01)
    p.add_argument("--warmup", type=float, default=0.1)
    p.add_argument("--clip", type=float, default=1.0)
    p.add_argument("--patience", type=int, default=2,
                   help="epoche senza miglioramento prima di fermarsi")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=0)
    p.add_argument("--max_steps", type=int, default=0,
                   help="ferma dopo N passi di ottimizzazione (0 = tutte le epoche)")
    p.add_argument("--log_ogni", type=int, default=50)
    p.add_argument("--cpu", action="store_true", help="forza la CPU")
    p.add_argument("--no_amp", action="store_true",
                   help="disattiva la mixed precision su GPU")
    p.add_argument("--out", required=True, help="cartella del checkpoint migliore")
    return p.parse_args()


def nomi_etichette(dataset):
    """Nomi delle etichette se il dataset li espone, altrimenti None."""
    feat = dataset.features["ner_tags"]
    if hasattr(feat, "feature") and hasattr(feat.feature, "names"):
        return list(feat.feature.names)
    if hasattr(feat, "names"):
        return list(feat.names)
    return None


def costruisci_mappatura(nomi):
    """Mappa gli id del dataset sugli id di ETICHETTE (di solito e' identita')."""
    if nomi is None:
        print("Il dataset non espone i nomi delle etichette: uso gli id cosi' come sono.")
        return list(range(len(ETICHETTE)))
    print("Etichette del dataset:", nomi)
    if nomi == ETICHETTE:
        return list(range(len(ETICHETTE)))
    if len(nomi) == len(ETICHETTE) and set(nomi) == set(ETICHETTE):
        mappa = [ETICHETTE.index(n) for n in nomi]
        print("Ordine diverso da ETICHETTE, rimappo:", mappa)
        return mappa
    raise SystemExit(
        "Le etichette del dataset non coincidono con ETICHETTE:\n"
        f"  dataset:  {nomi}\n  attese:   {ETICHETTE}"
    )


def prendi(dataset, n, seed):
    """Sottoinsieme annidato: mescola una volta e prende i primi n."""
    if n is None or n <= 0 or n >= len(dataset):
        return dataset
    indici = list(range(len(dataset)))
    random.Random(seed).shuffle(indici)
    return dataset.select(indici[:n])


class Collatore:
    """Padding dinamico; -100 sulle posizioni che non contribuiscono alla loss."""

    def __init__(self, pad_id):
        self.pad_id = pad_id

    def __call__(self, esempi):
        lunghezza = max(len(e["input_ids"]) for e in esempi)
        lunghezza = ((lunghezza + 7) // 8) * 8
        ha_token_type = "token_type_ids" in esempi[0]
        batch = {"input_ids": [], "attention_mask": [], "labels": []}
        if ha_token_type:
            batch["token_type_ids"] = []
        for e in esempi:
            pad = lunghezza - len(e["input_ids"])
            batch["input_ids"].append(e["input_ids"] + [self.pad_id] * pad)
            batch["attention_mask"].append(e["attention_mask"] + [0] * pad)
            batch["labels"].append(e["labels"] + [-100] * pad)
            if ha_token_type:
                batch["token_type_ids"].append(e["token_type_ids"] + [0] * pad)
        return {k: torch.tensor(v, dtype=torch.long) for k, v in batch.items()}


def valuta(modello, dataset, tok, device, max_len, mappa):
    """Predizioni frase per frase; restituisce gold, predette e token troncati."""
    modello.eval()
    gold, pred = [], []
    troncati = 0
    with torch.no_grad():
        for r in dataset:
            enc = tok(r["tokens"], is_split_into_words=True, truncation=True,
                      max_length=max_len, return_tensors="pt")
            word_ids = enc.word_ids()
            logits = modello(**{k: v.to(device) for k, v in enc.items()}).logits[0]
            ids = logits.argmax(-1).tolist()

            tag = ["O"] * len(r["tokens"])
            visti = set()
            for k, w in enumerate(word_ids):
                if w is None or w in visti:
                    continue
                visti.add(w)
                tag[w] = ETICHETTE[ids[k]]
            troncati += len(r["tokens"]) - len(visti)

            gold.append([ETICHETTE[mappa[t]] for t in r["ner_tags"]])
            pred.append(tag)
    return gold, pred, troncati


def metriche(gold, pred):
    report = classification_report(gold, pred, output_dict=True)
    per_tipo = {k: float(v["f1-score"]) for k, v in report.items()
                if k not in ("micro avg", "macro avg", "weighted avg")}
    return {
        "precision": float(precision_score(gold, pred)),
        "recall": float(recall_score(gold, pred)),
        "f1": float(f1_score(gold, pred)),
        "per_tipo": per_tipo,
    }


def main():
    args = parse_args()
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)

    device = torch.device("cpu" if args.cpu or not torch.cuda.is_available() else "cuda")
    print(f"Device: {device}")
    if device.type == "cuda":
        print("GPU:", torch.cuda.get_device_name(0))

    print(f"Carico {args.train_split} e {args.val_split} da Babelscape/wikineural...")
    train = load_dataset("Babelscape/wikineural", split=args.train_split)
    val = load_dataset("Babelscape/wikineural", split=args.val_split)

    mappa = costruisci_mappatura(nomi_etichette(train))
    mappa_val = costruisci_mappatura(nomi_etichette(val))
    if mappa != mappa_val:
        raise SystemExit("La mappatura delle etichette di train e val e' diversa.")
    if nomi_etichette(train) is None:
        massimo = max(max(tags) for tags in train["ner_tags"])
        if massimo >= len(ETICHETTE):
            raise SystemExit(f"Trovato un tag {massimo}, ma ETICHETTE ne ha {len(ETICHETTE)}.")
        print(f"Etichette senza nomi: assumo la mappatura 0..{massimo} "
              f"verificata sul test (0=O, 1-2=PER, 3-4=ORG, 5-6=LOC, 7-8=MISC).")

    train = prendi(train, args.n_train, args.subset_seed)
    val = prendi(val, args.n_val, args.val_seed)
    print(f"Frasi: train {len(train)}, val {len(val)}")

    lunghezze = [len(t) for t in train["tokens"]]
    print(f"Parole per frase (train): media {sum(lunghezze)/len(lunghezze):.1f}, "
          f"max {max(lunghezze)}, oltre max_len: {sum(1 for x in lunghezze if x > args.max_len)}")

    tok = AutoTokenizer.from_pretrained(args.modello)
    troncate = [0]

    def prepara(batch):
        enc = tok(batch["tokens"], is_split_into_words=True, truncation=True,
                  max_length=args.max_len)
        etichette = []
        for i, tags in enumerate(batch["ner_tags"]):
            word_ids = enc.word_ids(i)
            if len({w for w in word_ids if w is not None}) < len(tags):
                troncate[0] += 1
            out, prec = [], None
            for w in word_ids:
                if w is None:
                    out.append(-100)
                elif w != prec:
                    out.append(mappa[tags[w]])
                else:
                    out.append(-100)
                prec = w
            etichette.append(out)
        enc["labels"] = etichette
        return enc

    train_tok = train.map(prepara, batched=True,
                          remove_columns=train.column_names,
                          desc="Tokenizzo il training set")
    print(f"Frasi troncate in tokenizzazione: {troncate[0]}")

    id2label = {i: t for i, t in enumerate(ETICHETTE)}
    label2id = {t: i for i, t in enumerate(ETICHETTE)}
    modello = AutoModelForTokenClassification.from_pretrained(
        args.modello, num_labels=len(ETICHETTE), id2label=id2label, label2id=label2id)
    modello.to(device)

    collatore = Collatore(tok.pad_token_id)
    loader = torch.utils.data.DataLoader(
        train_tok, batch_size=args.batch, shuffle=True, collate_fn=collatore,
        num_workers=args.workers, pin_memory=(device.type == "cuda"))

    optimizer = torch.optim.AdamW(modello.parameters(), lr=args.lr,
                                  weight_decay=args.weight_decay)
    accum = max(1, args.accum)
    passi_per_epoca = (len(loader) + accum - 1) // accum
    passi_previsti = passi_per_epoca * args.epoche
    if args.max_steps > 0:
        passi_previsti = min(passi_previsti, args.max_steps)
    warmup_steps = max(1, int(passi_previsti * args.warmup))

    def lr_lambda(passo):
        if passo < warmup_steps:
            return (passo + 1) / warmup_steps
        return max(0.0, (passi_previsti - passo) / max(1, passi_previsti - warmup_steps))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)

    usa_amp = device.type == "cuda" and not args.no_amp
    if usa_amp:
        dtype_amp = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        scaler = torch.amp.GradScaler("cuda") if dtype_amp == torch.float16 else None
        contesto_amp = torch.autocast(device_type="cuda", dtype=dtype_amp)
        print(f"Mixed precision: {dtype_amp}")
    else:
        scaler, contesto_amp = None, nullcontext()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    storia = []
    migliore_f1, epoca_migliore, attesa = -1.0, 0, 0
    passi = 0
    inizio = time.time()

    def salva_stato():
        stato = {
            "config": vars(args),
            "device": str(device),
            "torch": torch.__version__,
            "transformers": transformers.__version__,
            "frasi_train": len(train),
            "frasi_val": len(val),
            "storia": storia,
            "migliore_f1": migliore_f1,
            "epoca_migliore": epoca_migliore,
            "secondi_totali": round(time.time() - inizio, 1),
        }
        with open(out / "stato.json", "w") as f:
            json.dump(stato, f, indent=2, ensure_ascii=False)

    for epoca in range(1, args.epoche + 1):
        modello.train()
        somma_loss, n_batch = 0.0, 0
        t_epoca = time.time()
        esempi = 0

        for passo_epoca, batch in enumerate(loader, 1):
            if args.max_steps > 0 and passi >= args.max_steps:
                break
            batch = {k: v.to(device, non_blocking=True) for k, v in batch.items()}
            # inizio di una finestra di accumulo: azzera i gradienti una volta sola
            if (passo_epoca - 1) % accum == 0:
                optimizer.zero_grad(set_to_none=True)
            with contesto_amp:
                uscita = modello(**batch)
                loss = uscita.loss / accum
            fine_finestra = (passo_epoca % accum == 0) or (passo_epoca == len(loader))
            if scaler is not None:
                scaler.scale(loss).backward()
                if fine_finestra:
                    scaler.unscale_(optimizer)
                    torch.nn.utils.clip_grad_norm_(modello.parameters(), args.clip)
                    scaler.step(optimizer)
                    scaler.update()
                    scheduler.step()
            else:
                loss.backward()
                if fine_finestra:
                    torch.nn.utils.clip_grad_norm_(modello.parameters(), args.clip)
                    optimizer.step()
                    scheduler.step()

            if fine_finestra:
                passi += 1
            n_batch += 1
            esempi += batch["input_ids"].size(0)
            somma_loss += loss.item() * accum

            if args.log_ogni and passo_epoca % args.log_ogni == 0:
                velocita = esempi / max(1e-9, time.time() - t_epoca)
                print(f"  epoca {epoca} passo {passo_epoca}/{len(loader)} "
                      f"loss {somma_loss/n_batch:.4f} "
                      f"lr {scheduler.get_last_lr()[0]:.2e} "
                      f"{velocita:.1f} frasi/s", flush=True)

        if n_batch == 0:
            break

        gold, pred, troncati = valuta(modello, val, tok, device, args.max_len, mappa)
        met = metriche(gold, pred)
        secondi = time.time() - t_epoca
        print(f"Epoca {epoca}: loss {somma_loss/n_batch:.4f}  "
              f"P {met['precision']:.3f}  R {met['recall']:.3f}  F1 {met['f1']:.3f}  "
              f"({secondi/60:.1f} min, {passi} passi)", flush=True)
        print("  F1 per tipo:", {k: round(v, 3) for k, v in met["per_tipo"].items()},
              flush=True)
        if troncati:
            print(f"  ATTENZIONE: {troncati} token persi per truncation in validazione")

        storia.append({
            "epoca": epoca,
            "loss": somma_loss / n_batch,
            "passi": passi,
            "secondi": round(secondi, 1),
            **{k: met[k] for k in ("precision", "recall", "f1")},
            "per_tipo": met["per_tipo"],
            "troncati": troncati,
        })

        if met["f1"] > migliore_f1 + 1e-4:
            migliore_f1, epoca_migliore, attesa = met["f1"], epoca, 0
            modello.save_pretrained(out)
            tok.save_pretrained(out)
            print(f"  nuovo migliore: salvo il checkpoint in {out}", flush=True)
        else:
            attesa += 1
        salva_stato()

        if args.max_steps > 0 and passi >= args.max_steps:
            print(f"Raggiunto --max_steps {args.max_steps}: mi fermo.")
            break
        if attesa >= args.patience:
            print(f"Nessun miglioramento da {attesa} epoche: early stopping.")
            break

    if migliore_f1 < 0:
        raise SystemExit("Nessun checkpoint salvato: controlla i dati o gli iperparametri.")

    print(f"\nMigliore F1 validazione: {migliore_f1:.3f} (epoca {epoca_migliore})")
    print(f"Checkpoint: {out}")
    nome = out.name.removeprefix("ft_")
    print("Valutazione sul test (da fare solo alla fine):")
    print(f"  python src/esegui_hf.py --modello {out} "
          f"--out outputs/test_fine_tuned_{nome}.jsonl")
    print(f"  python src/valuta_run.py outputs/test_fine_tuned_{nome}.jsonl")


if __name__ == "__main__":
    main()
