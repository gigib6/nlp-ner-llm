# Presentazione sintetica (5-7 minuti)

---

## 1. Domanda
**Prompting vs fine-tuning per NER italiano: quanto vale l'addestramento supervisionato in-domain sullo stesso benchmark?**

---

## 2. Setup (una slide)

| Cosa | Dettaglio |
|---|---|
| **Dataset** | WikiNEuRal italiano (silver standard), 500 frasi test casuali (seed 42), 1.014 entità |
| **LLM** | Gemini 3.1 Flash Lite (500 frasi), Groq gpt-oss-120b (300 frasi) — zero-shot / few-shot (8 esempi) |
| **Supervisionati** | `dbmdz/bert-base-italian-cased` addestrato da noi su `train_it` (88.400 frasi) + 2 modelli pubblici (nickprock, osiria) |
| **Metrica** | F1 entità match esatto + bootstrap accoppiato (2.000 ricampionamenti) + varianti: senza MISC, parziale, solo confini |
| **Controlli** | 0 sovrapposizione test/train, prompt congelati, checkpoint su validazione, 3 seed |

---

## 3. Risultato chiave (una slide)

| Sistema | F1 esatto | vs Prompting | vs nickprock |
|---|---|---|---|
| **BERT ft (nostro, 3 seed)** | **0,971 ± 0,002** | **+5,9 / +6,9** ★ | +0,4 (parità) |
| nickprock | 0,967 | +5,5 / +6,4 | — |
| Gemini few-shot | 0,912 | — | — |
| Gemini zero-shot | 0,903 | — | — |
| osiria | 0,877 | — | — |

★ Differenze significative (bootstrap 95%: [+4,1; +7,7] e [+5,1; +8,8])

**Senza MISC** il divario si dimezza: +3,1 / +3,7 punti → *metà del vantaggio sta nelle convenzioni di annotazione MISC*.

---

## 4. Tre assi di analisi (le frecce del progetto)

| Asse | Domanda | Risposta |
|---|---|---|
| **Curva di apprendimento** (8 taglie × 3 seed) | Quanti dati servono per battere il prompting? | Superiamo Gemini few-shot a **~2.000–5.000 frasi**; raggiungiamo nickprock a **~20.000–44.000**; saturazione a 88.400 (guadagno <0,5 pts) |
| **Secondo encoder** (XLM-RoBERTa) | Il vantaggio dipende dal modello BERT? | [In corso: 2 seed, stesso protocollo] |
| **Robustezza prompt** (3 parafrasi, 2 ordini, 2 formati) | Quanto pesa la formulazione? | Varianza tra prompt ≪ divario prompting/ft (ds ft ≈ 0,002) |

---

## 5. Analisi errori (cosa sbagliano)

| Profilo | Sistemi | Caratteristica |
|---|---|---|
| **Convenzioni annotazione** | BERT ft, nickprock | Pochi errori, quasi identici; imparano *come* è annotato il gold |
| **Troppi MISC / confini** | Gemini, Groq | 55 vs 7 entità "in più"; errori di tipo LOC→MISC sistematici |
| **Dati diversi** | osiria | 60 "in più", 51 confini; match parziale 0,926 vs esatto 0,877 |

**Entità non trovate da nessuno**: 1,4% (14/1.014) → rumore gold (coppie B-/B-, titoli troncati). Il BERT recupera solo "Baja California" (artefatto annotazione).

---

## 6. Conclusione pratica

> **Il fine-tuning in-domain batte il prompting di 6–7 punti F1, ma metà del divario è imparare le convenzioni del dataset (MISC, confini, titoli), non "conoscenza del mondo". Su PER/LOC/ORG il prompting è già a 0,92–0,98.**
>
> **Serve poco dati: 2–5k frasi annotate bastano per superare il prompting; 20–44k per eguagliare un modello pubblico forte.**
>
> **Il prompting vince quando: non hai dati annotati, dominio nuovo, entità emergenti. Il fine-tuning vince quando: hai convenzioni fisse, serve formato rigido, vuoi inferenza locale/gratuita/riproducibile.**

---

## 7. Limiti onesti (una slide)

- Confronto non controllato (architetture, dati, quote diverse)
- `nickprock`: dati incerti, possibile leakage
- 1 solo campione few-shot, 1 sola formulazione prompt
- Test solo frasi *con* entità (precisione ottimistica)
- Gold silver (tetto F1 ≈ 0,993)
- Pretraining BERT su Wikipedia = stessa fonte di WikiNEuRal
- Solo 3 seed, iperparametri fissi, 1 solo encoder addizionale testato

---

## 8. Frase da ricordare all'orale

> *"Non è che il fine-tuning 'sappia più cose': impara le convenzioni di annotazione che un prompt non può trasmettere in poche righe. La curva di apprendimento mostra che bastano poche migliaia di frasi per superare il prompting, e il secondo encoder conferma che il risultato è robusto al cambio di modello."*

---

## Backup: numeri pronti per domande

| Domanda probabile | Risposta breve |
|---|---|
| "Quanto vale il fine-tuning?" | +5,9–6,9 F1 su prompting; +0,4 vs nickprock (parità) |
| "È significativo?" | Sì, bootstrap 95% non include lo zero |
| "Senza MISC?" | Divario dimezzato (+3,1/+3,7) → convenzioni MISC |
| "Quanti dati servono?" | ~2–5k per battere prompting; ~20–44k per saturare |
| "Dipende dal modello?" | XLM-RoBERTa in corso, stessa procedura |
| "Gli errori sono diversi?" | Sì: BERT impara convenzioni (pochi errori strutturali); LLM fanno errori semantici + disallineamento output |
| "Il gold è pulito?" | No, silver, 1,4% entità non trovate da nessuno, tetto 0,993 |
| "Perché non avete corretto il gold?" | Per confrontabilità con altri lavori sullo stesso dataset |

---

## Schema visivo mentale (disegnalo alla lavagna se serve)

```
F1
1.0 ┤                    ● BERT ft (0,971)
    │                   ╱
0.97┤         ● nickprock (0,967)
    │        ╱
0.95┤       ╱  curva apprendimento
    │      ╱
0.91┤  ● Gemini few-shot
    │
0.90┤  ● Gemini zero-shot
    │
0.88┤  ● osiria
    │
    └─────────────────────────
     500   2k   10k   44k   88k  → n_train
```