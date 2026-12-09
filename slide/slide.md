<!-- layout: copertina -->
<div class="occhiello">Alma Mater Studiorum – University of Bologna, Natural Language Processing 2026/27</div>

# Named Entity Recognition in Italian: prompting vs fine-tuning

<div class="sottotitolo">A controlled comparison on WikiNEuRal: zero-shot and few-shot LLM prompting, fine-tuned encoders, learning curve</div>

<div class="autori">Luigi Botrugno, Simone Samoggia</div>
<div class="data">Exam session: 17 December 2026</div>

---

## The problem

**Named Entity Recognition**: find proper names and assign them a type.

Four types:

- **PER**: people
- **LOC**: locations
- **ORG**: organisations
- **MISC**: everything else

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

<div class="rq"><div class="simbolo">?</div><p>Research questions: how hard the task is for prompting, how much fine-tuning adds, whether the gap holds without MISC, how much data is needed, and whether the two approaches make the same errors.</p></div>

---

## Data: Italian WikiNEuRal

**Silver standard** corpus built from Wikipedia: automatic annotation, hence specific conventions and some noise.

| Split | Sentences | Use |
|---|---|---|
| `train_it` | 88,400 | training |
| `val_it` | 11,050 | 2,000 sentences for early stopping |
| `test_it` | 11,069 | 500 sampled (seed 42) |

**Benchmark**: 500 sentences, 1,014 entities (LOC 452, PER 363, MISC 120, ORG 77)

**Checks**: no test sentence in train or validation, prompts frozen before the test, checkpoint chosen on validation only

**Noisy gold**: 2 MISC starting with `I-` and 5 adjacent `B-`/`B-` pairs, so the F1 ceiling is about 0.993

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
<li>Free output parsed as JSON (<code>text</code>, <code>type</code>)</li>
<li>Deterministic alignment to tokens, then BIO tags</li>
<li>Unalignable entities discarded and counted: less than 1.6%</li>
<li>No invalid JSON in the final runs</li>
</ul>
</td>
<td>
<h3>Fine-tuning</h3>
<ul>
<li>4 epochs, lr 3e-5, batch 32, <code>max_len</code> 384</li>
<li>Early stopping, patience 2, on 2,000 sentences</li>
<li>3 seeds (0, 1, 2), bf16 mixed precision</li>
<li>One full run: about 25 min on an RTX 4060</li>
</ul>
</td>
</tr></table>

**Metrics**: exact entity-level F1 (`seqeval`), plus without MISC, partial match and boundaries only

**Uncertainty**: paired bootstrap, 2,000 resamples + standard deviation across seeds

---

## Main results

<table>
<thead><tr><th>System</th><th>F1 exact</th><th>95% CI</th></tr></thead>
<tbody>
<tr class="migliore"><td>BERT ft WikiNEuRal (ours, 3 seeds)</td><td>0.970 ± 0.003</td><td>[0.959; 0.979]</td></tr>
<tr><td><code>nickprock</code></td><td>0.967</td><td>[0.956; 0.978]</td></tr>
<tr><td>Gemini few-shot</td><td>0.912</td><td>[0.893; 0.931]</td></tr>
<tr><td>Gemini zero-shot</td><td>0.903</td><td>[0.883; 0.923]</td></tr>
<tr><td><code>osiria</code></td><td>0.877</td><td>[0.852; 0.898]</td></tr>
</tbody>
</table>
<div class="nota">F1 = 2PR / (P + R), the harmonic mean of precision P (share of predicted entities that are correct) and recall R (share of gold entities found). An entity counts as correct only if its boundaries and type both match the gold. From 0 to 1: the higher, the better.</div>

- vs `nickprock`: +0.2 points [−0.3; +0.8], statistical parity
- vs Gemini: +5.7 few-shot [+4.0; +7.4] and +6.6 zero-shot [+4.8; +8.5], significant
- variability across seeds: 0.0025, an order of magnitude below the gaps

> The same encoder, trained in-domain, matches the best public model.

---

## Where the gap opens: half of it is MISC

<table class="compatta">
<thead><tr><th>Comparison</th><th>F1 exact</th><th>Without MISC</th></tr></thead>
<tbody>
<tr><td>vs Gemini zero-shot</td><td>+6.6</td><td>+3.6 [2.2; 5.0]</td></tr>
<tr><td>vs Gemini few-shot</td><td>+5.7</td><td>+3.0 [1.6; 4.4]</td></tr>
<tr><td>vs <code>nickprock</code></td><td>+0.2</td><td>+0.3 [−0.1; 0.9]</td></tr>
</tbody>
</table>
<div class="nota">Difference in F1 points, our BERT minus the other system: the higher, the larger the advantage of fine-tuning.</div>

<table class="compatta">
<thead><tr><th>System</th><th>PER</th><th>LOC</th><th>ORG</th><th>MISC</th></tr></thead>
<tbody>
<tr><td>BERT ft (3 seeds)</td><td><strong>0.984</strong></td><td><strong>0.980</strong></td><td><strong>0.972</strong></td><td><strong>0.882</strong></td></tr>
<tr><td>Gemini zero-shot</td><td>0.981</td><td>0.927</td><td>0.893</td><td>0.636</td></tr>
<tr><td><code>osiria</code></td><td>0.971</td><td>0.875</td><td>0.753</td><td>0.714</td></tr>
</tbody>
</table>
<div class="nota">F1 by entity type: the higher, the better.</div>

> Removing MISC halves the gap: the hard part is not world knowledge but annotation convention. PER is almost solved by all; the gap opens on LOC, ORG and especially MISC, where LLMs over-predict (precision 0.44–0.60).

---

## How much do the examples help?

| Model | Few-shot gain over zero-shot |
|---|---|
| Gemini, 500 sentences | +0.9 [0.2; 1.7] |
| Gemini, same 300 sentences as Groq | +0.5 [−0.3; 1.3] |
| Groq, 300 sentences | **+2.0** [0.8; 3.4] |

<div class="nota">Gain in F1 points of the few-shot prompt over the zero-shot one, with 95% interval: the higher, the more the examples help; an interval that includes 0 means no clear gain.</div>

- examples help, but little: less than a point on Gemini
- on Groq, the weaker model, the effect is double
- cost: the Gemini prompt grows from 226 to 571 tokens for +0.9 F1
- a single sample of examples: the effect might change with different examples

> Plausible hypothesis: examples mostly help the weaker model. It is not a conclusion, it is a hint.

---

## Does the gap depend on the prompt?

First 300 sentences, same models, temperature 0: paraphrases, indented JSON and a repetition of the base prompt.

<table class="compatta">
<thead><tr><th>Variant</th><th>Gemini zero</th><th>Gemini few</th><th>Groq zero</th><th>Groq few</th></tr></thead>
<tbody>
<tr><td>Base</td><td>0.898</td><td>0.903</td><td>0.866</td><td><strong>0.886</strong></td></tr>
<tr><td>Paraphrase 1</td><td>0.885</td><td>0.904</td><td>0.872</td><td>0.874</td></tr>
<tr><td>Paraphrase 2</td><td>0.900</td><td><strong>0.905</strong></td><td><strong>0.883</strong></td><td>0.876</td></tr>
<tr><td>Paraphrase 3</td><td>0.892</td><td>–</td><td>0.844</td><td>–</td></tr>
<tr><td>Base repetition</td><td>–</td><td>–</td><td>–</td><td>0.884</td></tr>
<tr><td>Indented JSON</td><td><strong>0.901</strong></td><td>–</td><td>0.875</td><td>0.878</td></tr>
</tbody>
</table>

- yardsticks on the same sentences: BERT seeds max − min 0.010, gap from the base few-shot 0.067
- max − min: Groq 0.039 (minimal prompt −2.2, paraphrase 2 +1.7), Gemini 0.016
- with the eight examples the paraphrases move the result by at most 1.2 points
- a poor prompt costs up to 2 points, the best gains at most 1.7: BERT stays at least 6.5 points ahead

> The prompt matters more than a single run suggests, but no formulation comes close to fine-tuning.

---

## How much data is needed? The learning curve

<table class="due"><tr>
<td style="width:62%">
<figure>
<img src="slide/figura_curva_apprendimento.png" alt="Learning curve" style="max-height:400px">
</figure>
</td>
<td style="width:38%">
<ul>
<li>about 3,000 sentences beat Gemini zero-shot, about 3,700 few-shot</li>
<li>at 44,000 sentences the curve is within 0.2 points of <code>nickprock</code></li>
<li>from 44,000 to 88,400 only +0.5 points: the plateau is reached</li>
</ul>
<div class="nota">Curve: mean ± sd over 3 seeds, logarithmic scale.</div>
</td>
</tr></table>

> The whole dataset is not needed: from 500 to 2,000 sentences F1 gains 30 points, beyond 44,000 a doubling yields half a point.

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
<li>Italian BERT 0.970, XLM-R 0.952: −1.7 points [−3.0; −0.6]</li>
<li>XLM-R stays above all prompts: +4.9 zero-shot, +4.0 few-shot</li>
<li>but it is 1.5 points below <code>nickprock</code> [−2.8; −0.2]</li>
<li>without MISC the advantage over Gemini few-shot falls to +1.2 [−0.3; +2.8], not significant</li>
</ul>
</td>
</tr></table>

> 0.952 is a lower bound: validation still rising and protocol not optimised. Part of the advantage depends on the encoder, not only on the paradigm.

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
<li>all five systems: 854 (84.2%)</li>
<li>none: 14 (1.4%), 12 with XLM-R</li>
<li>BERT alone recovers only "Baja" and "California": an annotation artefact, not knowledge</li>
<li>gold noise does not explain the gaps</li>
</ul>
</td>
</tr></table>

> BERT ft and `nickprock` have an almost superimposed profile; prompts produce many more spurious entities. The gold ceiling is ≈ 0.993: differences of 1–2 tenths of a point are not interpretable.

---

## Why fine-tuning wins

<table class="tre"><tr>
<td>
<h3>Conventions</h3>
<p>The gold follows the choices of whoever annotated WikiNEuRal: what counts as MISC, whether a title includes the article, whether "isola di" is part of the location.</p>
<p>A prompt cannot encode them in a few lines.</p>
</td>
<td>
<h3>Structural consistency</h3>
<p>Token classification produces a valid BIO sequence by construction.</p>
<p>An LLM produces free text: overlapping entities, texts not found, formats to interpret.</p>
</td>
<td>
<h3>Type calibration</h3>
<p>On PER, LOC and ORG prompting already learned the distinction from pre-training.</p>
<p>Fine-tuning refines it because it sees examples of the local convention.</p>
</td>
</tr></table>

> Prompting is preferable when there are no annotated data, the domain is new or the entities change continuously.

<div class="nota">Cost: 25 min of training on an RTX 4060 and about 40 s of inference on CPU, with no quota. In a new domain the real cost would be the hours of annotation.</div>

---

## Limitations

- uncontrolled comparison between families: architectures, data, quotas and parsing differ
- `nickprock`: inconsistent model card, uncertain data, possible overlap with the test set
- a single sample of few-shot examples; prompt variants only on 300 sentences
- intervals only on sentence variability; multiple comparisons not corrected
- the benchmark contains only sentences with entities, so precision is optimistic
- silver and inconsistent gold, with an F1 ceiling of about 0.993
- the encoder was pre-trained on Wikipedia, the same source as WikiNEuRal
- 3 seeds, fixed hyperparameters, a single additional encoder

---

## Conclusions

1. **In-domain fine-tuning wins, but not because of knowledge.** 0.970 against 0.912 for the best prompt; half of the gap is MISC, that is annotation conventions.
2. **Little data is needed.** 3,000–4,000 sentences beat prompting and the curve flattens after 44,000.
3. **The level depends on the encoder.** XLM-RoBERTa stays above the prompts but 1.7 points below the Italian BERT: the paradigm holds, the margin is smaller.
4. **The wording of the prompt is not the explanation.** It moves the LLMs by a few points, never close to fine-tuning.
5. **The choice is practical.** Prompting without data and on new domains; fine-tuning with stable conventions, a rigid format and local inference.
