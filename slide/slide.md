<!-- layout: copertina -->
<div class="occhiello">Alma Mater Studiorum · University of Bologna · NLP 2026/27</div>

# Named Entity Recognition in Italian: prompting vs fine-tuning

<div class="sottotitolo">A controlled comparison on WikiNEuRal: zero-shot and few-shot LLM prompting, fine-tuned encoders, learning curve</div>

<div class="autori">Luigi Botrugno · Simone Samoggia</div>
<div class="data">Exam session: 17 December 2026</div>

---

## The problem

**Named Entity Recognition**: find proper names and assign them a type.

`PER` people · `LOC` locations · `ORG` organisations · `MISC` everything else

**BIO** scheme (`B-` opens, `I-` continues, `O` outside); evaluation is **per entity**, not per token.

<table class="due"><tr>
<td>
<h3>Two paradigms</h3>
<ul>
<li><strong>Prompting</strong>: describe the task in natural language, with zero or few examples</li>
<li><strong>Fine-tuning</strong>: train an encoder on annotated data</li>
</ul>
</td>
<td>
<h3>The question</h3>
<p>How much is <strong>in-domain</strong> training worth on the same benchmark, and does the gap survive statistical uncertainty and error analysis?</p>
</td>
</tr></table>

> **RQ** · how hard is it · how much does fine-tuning add · does it hold without MISC · how much data is needed · do the approaches get the same things wrong?

---

## Data: Italian WikiNEuRal

**Silver standard** corpus built from Wikipedia: automatic annotation, hence specific conventions and some noise.

| Split | Sentences | Use |
|---|---|---|
| `train_it` | 88,400 | training |
| `val_it` | 11,050 | 2,000 sentences for early stopping |
| `test_it` | 11,069 | 500 sampled (seed 42) |

**Benchmark**: 500 sentences, **1,014 entities** · LOC 452 · PER 363 · MISC 120 · ORG 77

**Checks**: 0 test sentences in train/val · 0 duplicates in train · prompts frozen before the test · checkpoint chosen on validation only

**Noisy gold**: 2 MISC starting with `I-`, 5 adjacent `B-`/`B-` pairs → estimated ceiling **F1 ≈ 0.993**

---

## The systems compared

| System | Type | Sentences |
|---|---|---|
| Gemini 3.1 Flash Lite, zero / few-shot | proprietary LLM | 500 |
| gpt-oss-120b (Groq), zero / few-shot | open-weight LLM | 300* |
| **BERT Italian ft WikiNEuRal, 3 seeds** | `dbmdz/bert-base-italian-cased` | 500 |
| `nickprock/bert-italian-finetuned-ner` | public BERT | 500 |
| `osiria/bert-italian-cased-ner` | public BERT | 500 |
| XLM-RoBERTa ft WikiNEuRal, 2 seeds | second encoder | 500 |

\* Groq quota: 200,000 tokens per day

Same prompts, temperature 0, same evaluation function for all.

---

## Method: from the answer to F1

<table class="due"><tr>
<td>
<h3>Prompting</h3>
<ul>
<li>Free output → JSON parsing (<code>text</code>, <code>type</code>)</li>
<li>Deterministic alignment to tokens → BIO tags</li>
<li>Unalignable entities discarded and counted: <strong>&lt; 1.6%</strong></li>
<li>No invalid JSON in the final runs</li>
</ul>
</td>
<td>
<h3>Fine-tuning</h3>
<ul>
<li>4 epochs · lr 3e-5 · batch 32 · <code>max_len</code> 384</li>
<li>Early stopping, patience 2, on 2,000 sentences</li>
<li>3 seeds (0, 1, 2) · bf16 mixed precision</li>
<li>One full run: <strong>~25 min</strong> on RTX 4060</li>
</ul>
</td>
</tr></table>

**Metrics**: exact entity-level F1 (`seqeval`) · without MISC · partial match · boundaries only

**Uncertainty**: paired bootstrap, 2,000 resamples + standard deviation across seeds

---

## Main results

| System | F1 exact | 95% CI |
|---|---|---|
| **BERT ft WikiNEuRal (3 seeds)** | **0.970** ± 0.003 | [0.959; 0.979] |
| `nickprock` | 0.967 | [0.956; 0.978] |
| Gemini few-shot | 0.912 | [0.893; 0.931] |
| Gemini zero-shot | 0.903 | [0.883; 0.923] |
| `osiria` | 0.877 | [0.852; 0.898] |

- vs `nickprock`: **+0.2 points** [−0.3; +0.8] → **statistical parity**
- vs Gemini: **+5.7** few-shot [+4.0; +7.4] and **+6.6** zero-shot [+4.8; +8.5] → **significant**
- variability across seeds: **0.0025**, an order of magnitude below the measured gaps

> The same encoder, trained in-domain, matches the best public model.

---

## Where the gap opens: half of it is MISC

<table class="compatta">
<thead><tr><th>Comparison</th><th>F1 exact</th><th>Without MISC</th></tr></thead>
<tbody>
<tr><td>vs Gemini zero-shot</td><td>+6.6</td><td><strong>+3.6</strong> [2.2; 5.0]</td></tr>
<tr><td>vs Gemini few-shot</td><td>+5.7</td><td><strong>+3.0</strong> [1.6; 4.4]</td></tr>
<tr><td>vs <code>nickprock</code></td><td>+0.2</td><td>+0.3 [−0.1; 0.9]</td></tr>
</tbody>
</table>

<table class="compatta">
<thead><tr><th>System</th><th>PER</th><th>LOC</th><th>ORG</th><th>MISC</th></tr></thead>
<tbody>
<tr><td>BERT ft (3 seeds)</td><td>0.984</td><td><strong>0.980</strong></td><td><strong>0.972</strong></td><td><strong>0.882</strong></td></tr>
<tr><td>Gemini zero-shot</td><td>0.981</td><td>0.927</td><td>0.893</td><td>0.636</td></tr>
<tr><td><code>osiria</code></td><td>0.971</td><td>0.875</td><td>0.753</td><td>0.714</td></tr>
</tbody>
</table>

> Removing MISC **halves** the gap: the hard part is not world knowledge, it is **annotation convention**. PER is almost solved by all; the gap opens on LOC, ORG and especially MISC, where LLMs over-predict (precision ≈ 0.4–0.56).

---

## How much do the examples help?

| Comparison | Few-shot gain | Sentences |
|---|---|---|
| Gemini | +0.9 [0.2; 1.7] | 500 |
| Gemini | +0.5 [−0.3; 1.3] | 300 |
| Groq | +2.0 [0.8; 3.4] | 300 |

- examples help, but **little**: less than a point on Gemini
- on Groq, the weaker model, the effect is double
- cost: Gemini prompt from **226 to 571 tokens** for +0.9 F1
- **a single sample of examples**: the effect might change with different examples

> Plausible hypothesis: examples mostly help the weaker model. It is not a conclusion, it is a hint.

---

## Does the gap depend on the prompt?

First **300 sentences**, same models, T = 0: **paraphrases**, **indented JSON**, **example order**, **repetition** of the base.

<table class="compatta">
<thead><tr><th>Variant</th><th>Gemini zero</th><th>Gemini few</th><th>Groq zero</th><th>Groq few</th></tr></thead>
<tbody>
<tr><td>Base</td><td>0.898</td><td>0.903</td><td>0.866</td><td>0.886</td></tr>
<tr><td>Paraphrase 1</td><td>0.885</td><td>0.904</td><td>0.872</td><td>0.874</td></tr>
<tr><td>Paraphrase 2</td><td>0.900</td><td>0.905</td><td>0.883</td><td>0.876</td></tr>
<tr><td>Paraphrase 3</td><td>0.892</td><td>–</td><td>0.844</td><td>–</td></tr>
<tr><td>Base repetition</td><td>–</td><td>–</td><td>–</td><td>0.884</td></tr>
<tr><td>Indented JSON</td><td>0.901</td><td>–</td><td>0.875</td><td>0.878</td></tr>
</tbody>
</table>

- yardsticks on the same sentences: BERT seeds max − min **0.010** · gap from the base few-shot **0.067**
- max − min: Groq **0.039** (minimal prompt **−2.2**, paraphrase 2 **+1.7**) · Gemini **0.016**
- with the eight examples the paraphrases move the result by **≤ 1.2** points: the examples absorb the wording
- a poor prompt costs up to 2 points, the best gains ≤ 1.7: BERT stays **≥ 6.5 points** ahead

> The prompt matters more than a single run suggests, but **no formulation comes close to fine-tuning**.

---

## How much data is needed? The learning curve

<table class="due"><tr>
<td style="width:62%">
<figure>
<img src="slide/figura_curva_apprendimento.png" alt="Learning curve" style="max-height:400px">
</figure>
</td>
<td style="width:38%">
<table class="kpi verticale">
<tr><td><div class="num">3,000–3,700</div><div class="lab">sentences to beat Gemini zero-shot and few-shot</div></td></tr>
<tr><td><div class="num">44,000</div><div class="lab">sentences to get within 0.2 points of nickprock</div></td></tr>
<tr><td><div class="num">+0.5</div><div class="lab">points from 44,000 to 88,400: the plateau is reached</div></td></tr>
</table>
<div class="nota">Curve: mean ± sd over 3 seeds, logarithmic scale.</div>
</td>
</tr></table>

> **You do not need the whole dataset**: 500 → 2,000 sentences are worth +30 points, beyond 44,000 every doubling yields half a point.

---

## Does the advantage depend on the encoder?

<table class="due"><tr>
<td>
<figure>
<img src="slide/figura_encoder.png" alt="Encoder comparison">
</figure>
</td>
<td>
<h3>Same protocol, only the model changes</h3>
<ul>
<li>Italian BERT <strong>0.970</strong> · XLM-R <strong>0.952</strong>: <strong>−1.7</strong> points [+0.6; +3.0]</li>
<li>XLM-R stays <strong>above all prompts</strong>: +4.9 zero-shot, +4.0 few-shot</li>
<li>but it is <strong>1.5 points below</strong> <code>nickprock</code> [−2.8; −0.2]</li>
<li>without MISC the advantage over Gemini few-shot falls to <strong>+1.2</strong> [−0.3; +2.8]: not significant</li>
</ul>
</td>
</tr></table>

> 0.952 is a **lower bound**: validation still rising and protocol not optimised. Part of the advantage depends on the encoder, not only on the paradigm.

---

## What the systems get wrong

<table class="due"><tr>
<td style="width:58%">
<figure>
<img src="slide/figura_errori.png" alt="Error categories">
</figure>
</td>
<td style="width:42%">
<h3>Who finds the 1,014 gold entities</h3>
<ul>
<li>all five: <strong>854</strong> (84.2%)</li>
<li>none: <strong>14</strong> (1.4%) → <strong>12</strong> with XLM-R</li>
<li>BERT recovers only "Baja" and "California": an annotation artefact, not knowledge</li>
<li>gold noise <strong>does not explain the gaps</strong></li>
</ul>
</td>
</tr></table>

> BERT ft and `nickprock` have an almost superimposed profile; prompts produce many more spurious entities. The gold ceiling is ≈ 0.993: differences of 1–2 tenths of a point are not interpretable.

---

## Why fine-tuning wins

<table class="tre"><tr>
<td>
<h3>1 · Conventions</h3>
<p>The gold follows the choices of whoever annotated WikiNEuRal: what counts as MISC, whether a title includes the article, whether "isola di" is part of the location.</p>
<p>A prompt cannot encode them in a few lines.</p>
</td>
<td>
<h3>2 · Structural consistency</h3>
<p>Token classification produces a valid BIO sequence by construction.</p>
<p>An LLM produces free text: overlapping entities, texts not found, formats to interpret.</p>
</td>
<td>
<h3>3 · Type calibration</h3>
<p>On PER, LOC and ORG prompting already learned the distinction from pre-training.</p>
<p>Fine-tuning refines it because it sees examples of the local convention.</p>
</td>
</tr></table>

> **When prompting is preferable**: no annotated data, new domain, entities that change continuously.

<div class="nota"><b>Cost</b> · 25 min training on RTX 4060, ~40 s inference on CPU, no quota. In a new domain the real item would be the hours of annotation.</div>

---

## Limitations

- **uncontrolled** comparison between families: architectures, data, quotas and parsing differ
- `nickprock`: inconsistent model card, uncertain data, possible overlap with the test set
- **a single few-shot sample** and a single prompt formulation
- intervals only on sentence variability; multiple comparisons not corrected
- benchmark with **only sentences containing entities**: optimistic precision
- silver and inconsistent gold: **F1 ceiling ≈ 0.993**
- pre-training on Wikipedia = same source as WikiNEuRal
- 3 seeds, fixed hyperparameters, a single additional encoder

---

## Conclusions

<div class="concl">
<p><b>1 · In-domain fine-tuning wins, but not because of "knowledge".</b> 0.970 against 0.912 of the best prompt; half of the gap is MISC, i.e. annotation conventions.</p>
<p><b>2 · Little data is needed.</b> 3,000–4,000 sentences to beat prompting, 44,000 for the plateau: the whole dataset is not needed.</p>
<p><b>3 · The level depends on the encoder.</b> XLM-RoBERTa stays above the prompts but 1.7 points below Italian BERT: the paradigm holds, the margin does not.</p>
<p><b>4 · The choice is practical.</b> Prompting without data and on new domains; fine-tuning with stable conventions, rigid format and local inference.</p>
</div>
