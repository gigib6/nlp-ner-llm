<div class="copertina">
<div class="ateneo">ALMA MATER STUDIORUM &middot; UNIVERSITY OF BOLOGNA</div>
<div class="corso">Master's Degree in Computer Science</div>
<hr>
<div class="titolo">Named Entity Recognition in Italian: prompting large language models against fine-tuned models</div>
<div class="sottotitolo">A controlled comparison on WikiNEuRal: zero-shot and few-shot prompting, fine-tuning of an Italian encoder, and a learning curve</div>
<div class="meta">
<p><b>Course:</b> Natural Language Processing</p>
<p><b>Academic year:</b> 2026/2027</p>
<p><b>Students:</b> Luigi Botrugno, Simone Samoggia</p>
<p><b>Instructor:</b> Prof. Fabio Tamburini</p>
<p><b>Exam session:</b> 17 December 2026</p>
</div>
<div class="anno">Project report</div>
</div>

[TOC]

# Abstract

This work compares two ways of approaching named entity recognition (NER) in Italian on the same benchmark: prompting large language models (LLMs) and fine-tuning an encoder. We use the Italian test split of WikiNEuRal, from which we draw a random subset of 500 sentences (seed 42), and we evaluate two LLMs available on free tiers, Gemini 3.1 Flash Lite and gpt-oss-120b (through Groq), in zero-shot and few-shot configuration with eight examples. As a reference we fine-tune `dbmdz/bert-base-italian-cased` on the official `train_it` split (88,400 sentences), selecting the checkpoint on 2,000 sentences of `val_it` and never using the test set for model choices; we also evaluate two BERT models already fine-tuned and downloaded from Hugging Face. The main metric is entity-level F1 with exact match, accompanied by paired bootstrap confidence intervals and by three variants: without MISC, with partial match, and on boundaries only.

The best LLM reaches F1 0.912 (Gemini few-shot); the BERT we train reaches 0.970 (mean 0.9695 ± 0.0025 over three seeds), statistically matches the best public model (`nickprock`, 0.967) and beats prompting by 5.7–6.6 points. The advantage halves when MISC is removed: the hard part of the task consists of annotation conventions that a prompt does not convey. The error analysis shows nearly identical profiles for our model and `nickprock`, and that only 1.4% of the gold entities are found by none of the five systems. The project also includes a learning curve from 500 to 88,400 sentences with three seeds and a comparison with a second multilingual encoder (XLM-RoBERTa, 0.952): the advantage of the supervised paradigm remains, but part of the margin depends on the encoder.

# 1. Introduction

Named entity recognition (NER) consists in locating proper names in text and assigning them a type, for example person, location or organisation. It is a sequence-labeling task: each token receives a label and evaluation happens at the entity level, not at the token level. The scheme adopted in this work is BIO, in which `B-` opens an entity, `I-` continues it and `O` marks the outside.

In recent years the way of approaching NER has split into two families. The first is **supervised fine-tuning** of an encoder pre-trained on an annotated dataset [Devlin et al., 2019]: the model learns the notion of entity from the data and produces the labels directly. The second is **prompting** a large language model: one describes the task in natural language, possibly provides a few examples (few-shot) [Brown et al., 2020], and reads the generated answer. The second family promises to solve the task without annotated data; the first requires annotations, but produces models that are small, fast and cheap.

The comparison between the two families is often made in an uncontrolled way: different models, different data, different metrics, no estimate of uncertainty. This work tries to make it controlled. All systems are evaluated on the same 500 sentences, with the same evaluation function, with the same parsing procedure and with confidence intervals computed on the same resamples. Fine-tuning is trained on the official training split of the dataset, with no exact overlap with the test set, and the checkpoint is chosen on validation only.

The general question is therefore: **on a fixed Italian benchmark, how much is in-domain supervised training worth compared with prompting, and is the gap solid enough to survive a statistical analysis and an error analysis?** More specific questions about the amount of data needed and about the dependence on a single encoder are added to this one.

## 1.1 Research questions

The work is organised around five questions.

1. **RQ1.** How hard is WikiNEuRal for a zero-shot and few-shot prompting model in Italian, and how much do the examples help?
2. **RQ2.** How much does fine-tuning an Italian encoder on the official training split add, and is the difference statistically significant?
3. **RQ3.** Does the advantage of fine-tuning survive when `MISC`, the most heterogeneous and noisiest type, is removed?
4. **RQ4.** How does the quality of fine-tuning change as the amount of training data grows?
5. **RQ5.** Do the two approaches get the same things wrong, or do they have different error profiles?

## 1.2 Contributions

The main contributions are five.

- A **controlled benchmark** of 500 sentences drawn from `test_it` of WikiNEuRal, in random order and with an explicit check that no sentence appears in `train_it` or `val_it`.
- The evaluation of **two model families** on the same sentences: zero-shot and few-shot prompting (Gemini 3.1 Flash Lite, Groq gpt-oss-120b) and supervised models (a BERT model we fine-tune ourselves, plus two public models used as references).
- A **statistically grounded comparison**: bootstrap confidence intervals and paired resampling by sentence, instead of comparing point F1 values alone.
- A **learning curve** measuring F1 as the training set grows, from 500 to 88,400 sentences, with three seeds per size and nested subsets.
- An **automatic and reproducible error analysis**: error categories, type confusions, entities shared and not shared between systems, with an explicit discussion of annotation noise.

Section 2 describes the data, Section 3 the systems and the method, Section 4 the metrics, Section 5 the results, Section 6 the error analysis, Section 7 discusses results and limitations, Section 8 concludes and Section 9 describes reproducibility.

# 2. Data

## 2.1 WikiNEuRal

We use WikiNEuRal [Tedeschi et al., 2021], a multilingual corpus for NER built from Wikipedia with automatic annotation (silver standard). The Italian version is distributed on Hugging Face as `Babelscape/wikineural` and is split into three parts: `train_it` with 88,400 sentences, `val_it` with 11,050 and `test_it` with 11,069. Entities are of four types (PER, LOC, ORG, MISC) with a nine-label BIO scheme: `O`, `B-PER`, `I-PER`, `B-ORG`, `I-ORG`, `B-LOC`, `I-LOC`, `B-MISC`, `I-MISC`. Sentences are short (28.3 tokens on average) and 88% of the tokens fall outside any entity, so the task is relatively sparse. MISC collects everything that is not a person, location or organisation: in the sentences we observed they are titles of works, television programmes, space missions, events.

Annotation is semi-automatic: entities are propagated from existing resources and aligned on Wikipedia. This origin has two consequences that must be kept in mind throughout the evaluation. The first is that the gold contains **noise**: disputed boundaries, ambiguous types, titles annotated only in part. The second is that the test set is not a "clean" sample of general language, but a sample of encyclopaedic sentences with specific annotation conventions. This is exactly what makes the comparison with prompting interesting: part of the signal is not world knowledge, it is a convention of the dataset.

## 2.2 Subsets used

To contain time and quota we evaluated a random subset of 500 test sentences (seed 42). The order of the sentences remains random, so every prefix (for example the first 300) is itself a random sample. Groq was evaluated only on the first 300 sentences because of the daily token limit, and comparisons between systems are always made on the same sentences.

| Type | 500 sentences | first 300 sentences |
|---|---|---|
| LOC | 452 | 262 |
| PER | 363 | 223 |
| MISC | 120 | 71 |
| ORG | 77 | 53 |
| Total | 1,012 | 609 |

<p class="didascalia"><b>Table 1.</b> Entities by type in the subset, counted on the <code>B-</code> tags.</p>

`seqeval` counts 1,014 entities (610 on the first 300) because two MISC entities start with an `I-` tag not preceded by a `B-`, which is treated as the beginning of a new entity. All sentences in the subset contain at least one entity, and ORG is poorly represented (77 entities): the per-type F1 on ORG is therefore noisy.

To develop the prompts and the alignment code we used a development set of 50 sentences from the validation split (seed 7). The eight few-shot examples (two per type) come from the training split (seed 11): sentences of 8–25 tokens in which every entity starts with a capital letter or a digit. The filter was introduced after seeing that an early extracted example had a blatantly noisy annotation (an adjective labelled MISC). The test set was used only for the final runs with frozen prompts. We declare two exceptions: we looked at 10 test sentences to check the answer format and, after seeing them, we made the JSON compact (one line) to reduce tokens; the content of the prompt was not modified on the basis of the test results.

## 2.3 Validity checks

Before training any model we verified that the benchmark was not contaminated:

- **0** of the 500 test sentences appear in `train_it` or in `val_it`;
- **0** sentences are shared between `train_it` and `val_it`;
- **0** duplicates inside `train_it`.

The check is made on exact equality of the token sequence (`src/controlla_contaminazione.py`). A looser check, ignoring case and punctuation, finds a single test sentence (id 722, "Da qui proseguirono fin sotto le mura di Calcedonia .") present in training with "Calcedonia" in quotes and the same annotation: it concerns one entity out of 1,014 and does not fall among the first 300 sentences, so its effect on the results is negligible. The check cannot rule out the "conceptual" overlap between the pre-training of an encoder (which has seen Italian Wikipedia) and WikiNEuRal, which is built from Wikipedia: it is a limitation that cannot be removed with the available data and is discussed in Section 7.

We also measured sentence length in subwords. The maximum is 425 subwords, the 99th percentile 91 and the 99.9th percentile 132. With `max_len = 384` **a single sentence** out of 88,400 is truncated, so truncation is not a confounding factor.

## 2.4 Noise in the gold

Being a silver corpus, the gold is not perfect. In the subset we found:

- **2 MISC entities starting with an `I-` tag**, for example "Bibbia" and "Guinness" (of "Guinness dei primati");
- **5 pairs of adjacent entities of the same type** (`B-` followed by `B-`) that a natural reading would consider a single entity: "Lo" and "squalo", "Mondiali" and "2006", "Nord" and "Europa", "Ray-Ban" and "Aviator", "Baja" and "California";
- **titles annotated with the first word only** ("Lo", "I", "Prima") and inconsistent boundaries on prefixes: "isola di Zanzibar" and "fiume Tago" are annotated without the prefix, "castello di Clearwell" and "massacro di Nanchino" with the prefix;
- **ambiguous types**: "Regan", "RAM", "Peter Pan" can reasonably be annotated in more than one way.

We did not correct the gold, in order to keep the comparison with other work on the same dataset. For the five pairs, an ideal system returning the single entity would get five predictions wrong and miss ten gold entities: the maximum F1 would be about 0.993 (our estimate, assuming that each pair really is a single entity). This kind of noise therefore weighs about half a point, too little to explain the gaps between systems, but enough to make differences of one or two tenths of a point uninterpretable.

# 3. Systems and method

## 3.1 Systems compared

| System | Type | Access | Configurations | Sentences |
|---|---|---|---|---|
| Gemini 3.1 Flash Lite | proprietary LLM | Google AI Studio API, free tier | zero-shot, few-shot | 500 |
| gpt-oss-120b | open-weight LLM | Groq API, free tier, `reasoning_effort` low | zero-shot, few-shot | 300 |
| BERT ft WikiNEuRal (ours) | fine-tuned Italian BERT (base `dbmdz/bert-base-italian-cased`) | trained by us on `train_it`, local inference | 3 seeds (0, 1, 2) | 500 |
| XLM-RoBERTa ft WikiNEuRal (ours) | fine-tuned multilingual encoder (base `xlm-roberta-base`) | trained by us on `train_it`, same protocol | 2 seeds (0, 1) | 500 |
| nickprock/bert-italian-finetuned-ner | fine-tuned Italian BERT | Hugging Face, CPU inference | – | 500 |
| osiria/bert-italian-cased-ner | fine-tuned Italian BERT | Hugging Face, CPU inference | – | 500 |

<p class="didascalia"><b>Table 2.</b> The systems evaluated: two LLMs in two configurations, two encoders trained by us and two public reference models. XLM-RoBERTa is used for the encoder comparison (Section 5.6).</p>

We chose Gemini 3.1 Flash Lite because, on the free tier, the other available Flash models were limited to 5 requests per minute and 20 per day, insufficient for 500 sentences; this model allows 15 requests per minute and 500 per day. For Groq the binding limit is 200,000 tokens per day (30 requests per minute), hence the choice of evaluating it on 300 sentences. All calls use temperature 0.

## 3.2 Prompts

The zero-shot prompt (full text in the appendix) describes the task, lists the four types with a short definition (MISC: other named entities, such as works, programmes, products, events, missions) and asks for a JSON array of objects with the fields `text` (exact text of the entity in the sentence) and `type`, on a single line, or `[]` if there are no entities. The sentence is provided as the sequence of its tokens separated by spaces: this simplifies alignment, but the model sees punctuation already separated from words.

The few-shot prompt is identical, with the eight examples appended (sentence and answer in the same JSON format). The difference between the two configurations is therefore only the presence of the examples. The examples are a single random sample (seed 11): a different sample might give a different effect, and we could not verify this. Both prompts were **frozen** before evaluation on the test set: the only runs on the test set are the final ones.

## 3.3 From textual output to BIO tags

LLMs return text, the gold is annotated per token. To compare them we wrote a deterministic aligner, valid for all systems, with these rules:

- the answer is read as JSON, tolerating code fences or text around the array;
- each entity is searched in the token sequence of the sentence, in the order in which the model lists them, at the first occurrence not yet occupied; exact matching is tried first, then matching that ignores case;
- the matched entity receives the `B-` and `I-` tags of the type indicated by the model;
- entities that cannot be aligned are discarded and counted separately, in two classes: **overlapping** (the text is there, but the positions are already occupied, as in a nested entity or a word listed with two types) and **absent** (the text does not appear in the sentence, because it was modified or invented).

In no run did we detect invalid JSON. Discards are less than 1.6% of the predicted entities in every run (at most 10 out of 647 for Groq zero-shot; for Gemini zero-shot on the 500 sentences 4 out of 1,056, all absent). Since discarded entities do not enter the predictions, this choice slightly favours the LLMs; the effect is limited by the low numbers. Two examples of absent entities: "Prima guerra mondiale", reconstructed by the model from the coordination "Prima e Seconda guerra mondiale", and "Partito Ba' th", where in the sentence the tokens are "Ba", "'", "th" separated.

## 3.4 Fine-tuning the encoder

The supervised model is `dbmdz/bert-base-italian-cased` [Schweter, 2019], a BERT base pre-trained on Italian text, with a token classification head over nine labels. The protocol is as follows.

- **Data**: the complete `train_it` (88,400 sentences); validation on 2,000 sentences drawn from `val_it` (seed 123), used only for early stopping. The test set is never used to choose hyperparameters or checkpoints.
- **Tokenisation**: word-level with `is_split_into_words=True`, `max_len = 384`. The first subword of each word receives the label, subsequent subwords receive `-100` and do not contribute to the loss. In this way a word produces a single prediction and the conversion to BIO is trivial.
- **Optimisation**: AdamW [Loshchilov and Hutter, 2019], learning rate 3e-5, weight decay 0.01, linear schedule with 10% warmup, gradient clipping at 1.0, batch 32, bf16 mixed precision. The implementation uses the Transformers library [Wolf et al., 2020].
- **Selection**: 4 epochs, early stopping with patience 2 on the entity-level F1 computed on the 2,000 validation sentences. The best-epoch checkpoint is saved, not the last one.
- **Hardware**: one RTX 4060 Laptop with 8 GB. One epoch takes about 6.3 minutes (about 240 sentences per second), so a full run of 4 epochs lasts about 25 minutes.

The duration was fixed with an ablation. At 6 epochs validation rises 0.939 → 0.946 → 0.949 → 0.952 → 0.954 → 0.955; at 4 epochs it rises 0.937 → 0.947 → 0.950 → 0.955. The final difference is 0.0001, that is nothing, while the cost is 50% higher (37 minutes against 25): we therefore adopt 4 epochs. The 6-epoch run remains as a control on training duration and shows that, in the observed range, there is no overfitting: the best checkpoint is the last one. Saturation at about 0.955 is a fact of the dataset, not of the number of epochs.

There are three seeds (0, 1, 2) for the main result and for every point of the learning curve. The seed controls the initialisation of the head, the batch order and dropout; the training subsets are nested (same `subset_seed`), so the 5,000-sentence point is a prefix of the 10,000-sentence point and the differences along the curve reflect only the amount of data.

## 3.5 Public reference models

To place the result in a broader context we evaluated two fine-tuned models available on Hugging Face. We did not train them; they serve two purposes: to check that the pipeline produces plausible numbers and to show what happens when the same encoder is trained on different data.

**nickprock/bert-italian-finetuned-ner.** The model card states training on WikiNEuRal, but the model has 33 fine-grained labels (PER, LOC, ORG, MISC and twelve additional types, including ANIM, BIO, EVE, MEDIA, TIME), which do not correspond to the four types of the dataset; the card is therefore unreliable and the training data remain uncertain. To make it comparable we mapped every type other than PER, LOC and ORG to MISC: this is our choice, and it should be considered a limitation.

**osiria/bert-italian-cased-ner.** It has labels without a BIO scheme (O, PER, LOC, ORG, MISC). We built the entities by merging consecutive tokens with the same type, which merges two adjacent entities of the same type. According to the card, it is trained on WikiNER and on a dataset built by the authors, not on WikiNEuRal: with respect to the test set it is an "away" comparison.

For both we verified that the F1 computed directly on the tags matches the one computed by our pipeline (0.967 and 0.877).

# 4. Evaluation

## 4.1 Metrics

Metrics are computed at the entity level with `seqeval` [Nakayama, 2018], in the CoNLL convention [Tjong Kim Sang and De Meulder, 2003]. We report:

- **exact match**: a predicted entity is correct if boundaries and type coincide with those of the gold (micro precision, recall and F1);
- **partial match**: a predicted entity is correct if it has the same type and at least one token in common with a gold entity not yet matched (one-to-one matching);
- **boundaries only**: exact boundaries, type ignored;
- **without MISC**: MISC entities are ignored both in the gold and in the predictions (no additional calls to the models).

The main metric is entity-level F1 with exact match,
<span style="white-space:nowrap"><i>F</i><sub>1</sub> = 2<i>PR</i>/(<i>P</i>+<i>R</i>)</span>,
where <i>P</i> = TP/(TP+FP) and <i>R</i> = TP/(TP+FN) count entities, not tokens.

The function was verified with three control cases: gold against gold gives F1 = 1.0; an all-`O` prediction gives F1 = 0.0; the without-MISC variant on gold against gold gives F1 = 1.0. These tests rule out conversion errors between indices, tags and JSON, which are the most common source of wrong numbers in pipelines of this kind.

The metrics are not additive: a type error is partial but not exact, a boundary error can be partial and not exact. Their combination tells whether a system gets the type wrong, the boundaries wrong, or both.

## 4.2 Paired bootstrap

The 95% confidence intervals are obtained with the bootstrap [Efron and Tibshirani, 1993]: 2,000 resamples of the sentences with replacement (seed 0). Resampling is **paired**: the same resamples are used for all systems, so as to estimate F1 differences between pairs of systems on the same sentences. The variability due to sentence difficulty cancels out in the difference, and the interval is narrower and more honest than the one that would be obtained by treating the two F1 values as independent.

The interval covers **only** the variability of the sentence sample: it does not cover the variability of prompts, of LLM versions or of fine-tuning seeds. For this reason the main fine-tuning result is also reported as mean ± standard deviation over three seeds, and seed comparisons are kept distinct from system comparisons.

## 4.3 Multiple comparisons

With seven systems one can make twenty-one pairwise comparisons; reporting many of them at 95% without correction increases the probability of at least one false positive. We do not apply a formal correction, but we adopt two precautions: (i) the comparisons declared as main are few and pre-specified (fine-tuning against the two prompts, against the strongest public model and the without-MISC control); (ii) borderline intervals are read as "no evidence of a difference" and not as "no difference". Section 7 discusses this point among the limitations.

# 5. Results

## 5.1 Main results on the 500 sentences

| System | P | R | F1 (exact) | F1 without MISC | F1 partial | F1 boundaries only |
|---|---|---|---|---|---|---|
| BERT ft WikiNEuRal (mean 3 seeds) | 0.971 | 0.968 | **0.970**&nbsp;[0.959;&nbsp;0.979] | 0.981&nbsp;[0.974;&nbsp;0.988] | 0.978 | 0.980 |
| BERT nickprock | 0.969 | 0.965 | 0.967&nbsp;[0.956;&nbsp;0.978] | 0.978&nbsp;[0.968;&nbsp;0.986] | 0.976 | 0.979 |
| Gemini few-shot | 0.900 | 0.925 | 0.912&nbsp;[0.893;&nbsp;0.931] | 0.951&nbsp;[0.937;&nbsp;0.965] | 0.934 | 0.944 |
| Gemini zero-shot | 0.887 | 0.920 | 0.903&nbsp;[0.883;&nbsp;0.923] | 0.946&nbsp;[0.930;&nbsp;0.960] | 0.925 | 0.936 |
| BERT osiria | 0.857 | 0.897 | 0.877&nbsp;[0.852;&nbsp;0.898] | 0.901&nbsp;[0.879;&nbsp;0.920] | 0.926 | 0.907 |

<p class="didascalia"><b>Table 3.</b> Results on the 500-sentence benchmark (exact match). 95% bootstrap CI with 2,000 paired resamples. The benchmark contains only sentences with at least one entity, so precision is optimistic with respect to unrestricted text.</p>

The fine-tuned model reaches F1 **0.970** (mean of three seeds: 0.972, 0.967 and 0.970), against 0.967 for `nickprock`, 0.912 for few-shot and 0.903 for zero-shot. The difference with respect to `nickprock` is **+0.2 points** with interval [−0.3; +0.8]: it is not significant, and the two systems should be considered on a par. The difference with respect to prompting is instead large and significant: **+6.6 points** on Gemini zero-shot [+4.8; +8.5] and **+5.7** on few-shot [+4.0; +7.4]. With respect to `osiria`, trained on different data, the gap is **+9.3 points** [+7.3; +11.8].

The interesting fact is not only the absolute value, but the fact that the gap shrinks considerably when MISC is removed: **+3.6** points on zero-shot [+2.2; +5.0], **+3.0** on few-shot [+1.6; +4.4] and **+0.3** on `nickprock` [−0.1; +0.9]. Half of the advantage of fine-tuning therefore lies in the "other" type, where the prompt has no stable operational definition and the few-shot example is not enough.

The two public models differ from each other by 9.1 points ([+7.0; +11.5]): fine-tuning alone does not determine the result. What counts is which data and which conventions the model has seen. Gemini is 2.7 points above `osiria` (zero-shot, [+0.3; +5.2]) and 3.6 (few-shot, [+1.4; +6.0]) with exact match, but with partial match `osiria` reaches 0.926, on a par with Gemini zero-shot (0.925); this difference was not tested with the bootstrap.

The three seeds on the full size give 0.9719, 0.9669 and 0.9698, that is **0.9695 ± 0.0025**: initialisation variability is small compared with the measured gaps and does not call any of them into question. It remains distinct from the uncertainty over sentences, however: the intervals in Table 3 cover the sampling of the 500 sentences, not the choice of seed. For this reason the row of our model reports the mean over seeds and a bootstrap interval computed on the mean itself, while the standard deviation between seeds is declared separately. Variability is concentrated on MISC (sd 0.011, over 120 entities) and on ORG (sd 0.004); on PER and LOC it does not exceed 0.002. The "other" type is therefore also the least stable to train, consistent with its definition by exclusion.

## 5.2 Comparison on the same 300 sentences

On the first 300 sentences all systems can be compared, including Groq.

| System | F1 (exact) [95% CI] | F1 partial | F1 boundaries only |
|---|---|---|---|
| BERT ft WikiNEuRal (mean 3 seeds) | 0.970 [0.956; 0.981] | 0.980 | 0.980 |
| BERT nickprock | 0.969 [0.955; 0.981] | 0.977 | 0.980 |
| Gemini few-shot | 0.903 [0.876; 0.928] | 0.929 | 0.937 |
| Gemini zero-shot | 0.898 [0.871; 0.923] | 0.924 | 0.934 |
| Groq few-shot | 0.886 [0.860; 0.911] | 0.919 | 0.928 |
| BERT osiria | 0.870 [0.835; 0.901] | 0.915 | 0.905 |
| Groq zero-shot | 0.866 [0.838; 0.893] | 0.895 | 0.916 |

<p class="didascalia"><b>Table 4.</b> Results on the first 300 sentences, the only subset on which all systems are available. Groq was evaluated only here because of quota limits.</p>

The fine-tuned model confirms the advantage on this subset as well. With respect to Groq the gap is **+10.4** points on zero-shot [+7.8; +13.0] and **+8.4** on few-shot [+6.1; +10.8]. Groq is the weakest system in the battery, but it is worth noting that it is also the one with the tightest quota constraints and the hardest output format to parse.

Between the two LLMs, Gemini beats Groq in zero-shot by 3.2 points ([+1.3; +5.2]); in few-shot the gap is 1.7 points ([−0.2; +3.6]), not significant. Groq in zero-shot is statistically indistinguishable from `osiria` (difference −0.4 points, [−3.6; +3.0]). The comparison between Gemini and Groq is not controlled: providers, sizes and the reasoning parameter (set to low on Groq) are different.

## 5.3 Effect of the examples

The examples improve Gemini's results by 0.9 points on the 500 sentences (interval [+0.2; +1.7]) and by 0.5 on the first 300 (interval [−0.3; +1.3], not significant). For Groq the improvement is 2.0 points on the 300 sentences ([+0.8; +3.4]). On MISC alone few-shot helps Groq (F1 from 0.515 to 0.581 on the 300 sentences) and helps Gemini only slightly: from 0.636 to 0.654 on the 500 sentences, while on the first 300 it falls from 0.596 to 0.586. For Gemini the effect on MISC is therefore within the variability of the sample.

The picture is consistent with the hypothesis that the examples serve mostly the weaker model, but the data do not allow us to say so with certainty, because we used a single sample of examples. It should be noted that on the development set (50 sentences) Gemini seemed to improve by 2.3 points, while on the test set the gain is much smaller: 50 sentences are too few to choose between prompts. This is an argument for the need for a systematic study of prompt robustness (Section 5.7).

## 5.4 Results by type

| System | Sentences | PER | LOC | ORG | MISC |
|---|---|---|---|---|---|
| BERT ft WikiNEuRal (mean 3 seeds) | 500 | 0.984 | 0.980 | 0.972 | 0.882 |
| BERT nickprock | 500 | 0.985 | 0.976 | 0.955 | 0.889 |
| Gemini zero-shot | 500 | 0.981 | 0.927 | 0.893 | 0.636 |
| Gemini few-shot | 500 | 0.981 | 0.938 | 0.893 | 0.654 |
| BERT osiria | 500 | 0.971 | 0.875 | 0.753 | 0.714 |
| Groq zero-shot | 300 | 0.962 | 0.906 | 0.840 | 0.515 |
| Groq few-shot | 300 | 0.971 | 0.909 | 0.870 | 0.581 |

<p class="didascalia"><b>Table 5.</b> F1 by type (exact match). Gemini and the supervised models are evaluated on the 500 sentences, Groq on the first 300.</p>

PER is almost solved by all systems (F1 between 0.96 and 0.99). The gap between fine-tuning and prompting opens on LOC (0.980 against 0.927), on ORG (0.972 against 0.893) and above all on MISC (0.882 against 0.636). Fine-tuning does not "know more" about the world: it has learned the **annotation conventions** of the dataset, which are the part a prompt cannot convey in a few lines.

The difference lies in MISC: among the LLMs the precision on MISC is about 0.44–0.60 (0.559 for Gemini zero-shot on the 500 sentences, with recall 0.738), that is, the LLMs assign MISC much more often than the gold. `osiria` has recall 0.909 but precision 0.642 on ORG: even a supervised model, if trained on different conventions, gets the type wrong in the same way.

The mean by type hides a different variability: on PER, LOC and ORG the three seeds vary by 0.002–0.004, on MISC by 0.011. On MISC the gap with respect to Gemini (about 25 points) remains an order of magnitude larger than the variability between seeds.

## 5.5 Learning curve

The curve measures F1 on the benchmark as the training sentences grow, from 500 to 88,400, with three seeds per size and nested subsets (subset_seed 0). The purpose is to answer two questions: how many annotated sentences are needed to reach the prompting systems, and where the curve saturates.

The sizes are 500, 1,000, 2,000, 5,000, 10,000, 20,000, 44,000 and 88,400 sentences. For each size we train three seeds with the same protocol as Section 3.4 (4 epochs, early stopping patience 2 on 2,000 validation sentences), select the checkpoint on validation and evaluate on the 500 test sentences. Validation is never used to choose the size, only to stop training: the curve is therefore an honest measure of how well the model generalises. We report mean and standard deviation between seeds, and compare the curve with three horizontal lines: Gemini zero-shot (0.903), Gemini few-shot (0.912) and `nickprock` (0.967).

<figure>
<img src="figura_curva_apprendimento.png" alt="Learning curve">
<figcaption><b>Figure 1.</b> F1 on the 500-sentence benchmark as a function of the number of training sentences (logarithmic scale), mean ± standard deviation over three seeds. The horizontal lines are the references: Gemini zero-shot, Gemini few-shot and nickprock.</figcaption>
</figure>

**Results.** The full grid comprises 23 runs (the eight sizes × three seeds, minus the 88,400 run of seed 0 already executed) and required about 2.5 hours of GPU, more than half of it in the two final sizes. Table 6 reports mean and standard deviation between seeds.

| n_train | F1 val (mean ± sd) | F1 test (mean ± sd) | best epoch | time/run |
|---|---|---|---|---|
| 500 | 0.5543 ± 0.0109 | 0.5854 ± 0.0161 | 4 | ~1 min |
| 1,000 | 0.7808 ± 0.0203 | 0.7969 ± 0.0071 | 4 | ~1.5 min |
| 2,000 | 0.8834 ± 0.0064 | 0.8861 ± 0.0003 | 4 | ~1.5 min |
| 5,000 | 0.9191 ± 0.0021 | 0.9249 ± 0.0018 | 4 | ~2 min |
| 10,000 | 0.9285 ± 0.0004 | 0.9444 ± 0.0039 | 4 | ~3 min |
| 20,000 | 0.9392 ± 0.0021 | 0.9538 ± 0.0031 | 4 | ~6 min |
| 44,000 | 0.9485 ± 0.0024 | 0.9646 ± 0.0045 | 3–4 | ~12 min |
| 88,400 | 0.9546 ± 0.0015 | 0.9695 ± 0.0025 | 4 | ~24 min |

<p class="didascalia"><b>Table 6.</b> Learning curve: F1 on validation (2,000 sentences) and test (500 sentences) per training size, mean ± standard deviation over three seeds. The "best epoch" column reports the epoch chosen by early stopping (3 for seed 0 at 44,000, 4 in all other runs).</p>

The curve has the expected shape, with three clearly distinct regimes.

**The first stretch is vertical.** From 500 to 2,000 sentences F1 goes from 0.585 to 0.886, that is +30 points in three doublings. At 500 sentences the model has seen on average little more than one entity per sentence and the standard deviation is at its maximum (0.016): the three seeds give 0.588, 0.568 and 0.600, so the choice of seed weighs more than it will over the rest of the curve. At 2,000 sentences the three seeds give 0.8859, 0.8862 and 0.8864: the standard deviation collapses to 0.0003, but this is a coincidence, not a law. With three seeds the estimate of variability is itself noisy, and the value should be read as "at 2,000 sentences variability is already small", not as "it is nil".

**The second stretch is the one that answers the practical question.** Gemini zero-shot (0.903) is overtaken between 2,000 and 5,000 sentences, at about 3,000; Gemini few-shot (0.912) at about 3,700. Rounding up, **3,000–4,000 annotated sentences are enough to beat prompting**, that is 3–4% of the official training set. At 5,000 sentences F1 is 0.925 and at 10,000 it is 0.944: prompting has already been overtaken by 2–3 points.

**The third stretch is the run towards `nickprock`.** At 20,000 sentences F1 is 0.954, still 1.3 points below the public model; at 44,000 it is 0.9646, 0.2 points away and within the uncertainty between seeds; at 88,400 it is 0.9695. The nominal crossing with `nickprock` falls around 60,000 sentences, but the difference at 44,000 is already compatible with parity. From 20,000 to 44,000 the curve gains 1.1 points, from 44,000 to 88,400 only 0.5: **the plateau is at about 0.965–0.970 and is reached with half of the dataset**. Doubling the data from 44,000 to 88,400 costs twice the time per run (24 minutes against 12) for half a point of F1.

The distance between validation and test is systematic and amounts to 1.5–3 points, always in favour of the test set. It is not an error: the benchmark contains only sentences with at least one entity, while validation is an unfiltered sample and therefore includes easy sentences without entities. This is why all model decisions are made on validation and the test set is used only to measure: had we selected on the test set, the reported F1 would be optimistic by the same amount.

One limitation of the curve must be declared: the hyperparameters are fixed for all sizes. This is the right choice for comparing sizes, because changing the learning rate or the number of epochs per size would make the curve a collection of different models; but it penalises small sizes, which with a higher learning rate or more epochs might do better. The curve should therefore be read as a lower bound on the quality achievable with n sentences, not as the optimal quality for every n.

## 5.6 Encoder comparison (XLM-RoBERTa)

The comparison between model families is confounded by the fact that the two approaches use different models. To separate the effect of the **paradigm** from that of the **single encoder**, we repeat fine-tuning with **XLM-RoBERTa** (`xlm-roberta-base`) [Conneau et al., 2020], a multilingual model with RoBERTa architecture and SentencePiece tokenizer. The experiment changes neither data, hyperparameters, seeds nor evaluation protocol: only the starting model changes.

The hypothesis to test is that the advantage of fine-tuning does not depend on `dbmdz/bert-base-italian-cased`. If XLM-RoBERTa obtains a similar F1, the result is robust to the model; if it obtains much less, the comparison with prompting should be read as the comparison between a specific pipeline and LLMs, not between two paradigms. The different tokenizer (`▁` prefixes, more granular subwords, absence of `token_type_ids`) requires checking word–subword alignment before training: our `addestra_ft.py` already handles the absence of `token_type_ids` in the collator.

**Results.** Two runs (seed 0 and 1) on the full size, with the same protocol. Table 7 reports the metrics.

| System | P | R | F1 exact | F1 without MISC | F1 partial | F1 boundaries only |
|---|---|---|---|---|---|---|
| BERT ft (mean 3 seeds) | 0.971 | 0.968 | **0.970&nbsp;±&nbsp;0.0025** | 0.981 | 0.978 | 0.980 |
| XLM-RoBERTa (seed 0) | 0.955 | 0.959 | 0.957 | 0.967 | 0.970 | 0.974 |
| XLM-RoBERTa (seed 1) | 0.942 | 0.955 | 0.948 | 0.961 | 0.966 | 0.966 |
| XLM-RoBERTa (mean ± sd) | 0.948&nbsp;±&nbsp;0.009 | 0.957&nbsp;±&nbsp;0.003 | **0.952&nbsp;±&nbsp;0.006** | 0.964&nbsp;±&nbsp;0.005 | 0.968&nbsp;±&nbsp;0.003 | 0.970&nbsp;±&nbsp;0.006 |

<p class="didascalia"><b>Table 7.</b> Encoder comparison: <code>dbmdz/bert-base-italian-cased</code> (3 seeds) and <code>xlm-roberta-base</code> (2 seeds), same procedure and same data.</p>

<figure>
<img src="figura_encoder.png" alt="Encoder comparison">
<figcaption><b>Figure 2.</b> Exact F1 on the 500-sentence benchmark for the two encoders. Points are individual seeds, bars are mean ± standard deviation; the dashed line is <code>nickprock</code> (0.967). Vertical axis truncated at 0.93.</figcaption>
</figure>

XLM-RoBERTa obtains **0.9524 ± 0.0061**, that is **1.7 points below** the Italian BERT (difference +1.7 in favour of BERT, interval [+0.6; +3.0]) and **1.5 points below** `nickprock` [−2.8; −0.2]. It remains, however, above all prompting systems: **+4.9** on Gemini zero-shot [+2.9; +7.0], **+4.0** on few-shot [+2.0; +5.9] and **+7.6** on `osiria` [+5.5; +10.0].

The result partly falsifies the initial hypothesis, and it must be stated clearly: **the advantage of fine-tuning is not entirely an effect of the paradigm, part of it depends on the encoder**. The supervised paradigm remains superior to prompting even with XLM-RoBERTa, but the margin shrinks, and without MISC the advantage over Gemini few-shot falls to +1.2 points [−0.3; +2.8], not significant. The main comparison should therefore be read as the comparison between **two pipelines** (an Italian BERT trained in-domain against prompt-guided LLMs), not as a pure measure of "supervised against prompting".

Why XLM-RoBERTa does worse cannot be separated with the available data, but three hypotheses are plausible. (i) Multilingual pre-training distributes capacity over about a hundred languages, whereas `dbmdz` is trained on Italian only. (ii) The SentencePiece tokenizer with 250,000 units segments Italian words differently and changes the granularity of the representations. (iii) The protocol was kept identical to isolate the model, but XLM-RoBERTa has 278M parameters against 110M and might require a different learning rate or number of epochs: validation is still at its maximum at the last epoch (0.9498 and 0.9503), so there is no saturation and training was not optimised for this model. The choice not to optimise it is correct for the comparison, but it makes 0.952 a **lower bound** on the quality achievable with XLM-RoBERTa.

The gap by type is concentrated on ORG (0.918 against 0.972) and LOC (0.963 against 0.980); on PER (0.976 against 0.984) and MISC (0.868 against 0.882) it is below one and a half points. With 77 ORG entities per seed, however, the per-type difference is noisy and should be read as an indication.

One technical detail worth declaring: XLM-RoBERTa does not fit in the 8 GB of the GPU with batch 32, so it was trained with micro-batch 8 and gradient accumulation over 4 steps. The effective batch remains 32 and the schedule (learning rate, warmup, epochs) is identical to that of BERT; only the way memory is used changes, not the optimisation.

## 5.7 Prompt robustness

All prompting results in the previous sections refer to a single prompt per configuration, written by us and frozen before the test, and to a single sample of examples. Part of the gap with fine-tuning could therefore depend on an unfortunate formulation. To measure it we evaluate some variants on the first 300 sentences of the benchmark, with the same models, the same temperature (0), the same eight examples and the same alignment and evaluation procedure:

- three **paraphrases** of the zero-shot prompt: longer definitions and a different order of the types (paraphrase 1), instructional style with examples inside the definition of the types (paraphrase 2), minimal prompt (paraphrase 3);
- the **output format**: indented multi-line JSON instead of the compact array, in zero-shot and in few-shot;
- the **order of the examples**: the same eight examples shuffled (seed 999) instead of the original order, which presents them two per type in the order PER, LOC, ORG, MISC;
- an identical **repetition** of the original few-shot prompt, to estimate how much the result changes between two runs of the same prompt at temperature 0.

The texts are in `src/prompt_variants.json` and `src/prompts.py`; the summary is recomputed with `src/riassumi_varianti.py`.

For each configuration we measure the **dispersion across formulations**, that is the difference between the highest and the lowest F1, and we compare it with two references computed on the same 300 sentences: the standard deviation across the three fine-tuned BERT seeds (0.974, 0.964 and 0.972, hence about 0.005) and the gap between BERT (mean 0.970) and the best prompt (Gemini few-shot, 0.903), that is 0.067. If the dispersion stays below 0.01 the formulation does not explain the gap; between 0.01 and 0.03 part of the gap depends on the prompt and must be declared; above 0.05 the main comparison must be resized. Each variant is also compared with the base prompt of the same configuration with the paired bootstrap of Section 4.2.

| Variant | Gemini zero-shot | Gemini few-shot | Groq zero-shot | Groq few-shot |
|---|---|---|---|---|
| Base (original) | 0.898 | 0.903 | 0.866 | 0.886 |
| Paraphrase 1 | 0.885 | – | 0.872 | – |
| Paraphrase 2 | 0.900 | – | 0.883 | – |
| Paraphrase 3 | – | – | 0.844 | – |
| Example order 1 (repetition of base) | – | – | – | – |
| Example order 2 | – | – | – | – |
| Pretty format | – | – | 0.875 | – |

<p class="didascalia"><b>Table 8.</b> Exact F1 per prompt variant on the first 300 sentences. The "Base" row reports the values of Table 4. "–": variant not planned or not executed because of quota limits. The base repetition uses the same few-shot prompt and measures the variability between two runs.</p>

With Groq zero-shot the five formulations (base prompt, three paraphrases, indented JSON) range from 0.844 to 0.883: the dispersion is 0.039, eight times the variability across BERT seeds and more than half of the gap with fine-tuning. It thus exceeds the band that must be declared, but remains below the 0.05 threshold beyond which the comparison should be resized. The differences demonstrable from the base prompt are two and go in opposite directions: paraphrase 2 gains 1.7 points (interval [+0.2; +3.4]), the minimal prompt of paraphrase 3 loses 2.2 ([−3.8; −0.7]); paraphrase 1 (+0.6 [−0.5; +1.6]) and the indented JSON (+0.9 [−0.4; +2.3]) remain within the margin of uncertainty. With Gemini zero-shot, on the three formulations complete so far, the dispersion is 0.015: paraphrase 1 loses 1.4 points ([−2.4; −0.4]) and paraphrase 2 is on a par with the base prompt (+0.1 [−0.9; +1.2]). Dispersion mostly measures how much is lost with a poorer or less precise prompt. What matters for the gap, however, is how much is gained with a better one, and the maximum gain is 1.7 points with Groq and zero with Gemini: the best formulation remains 7 points away from BERT with Gemini (0.900) and almost 9 with Groq (0.883). The prompt matters, more than the interval of a single run would show, but no formulation comes close to fine-tuning. **[TO BE COMPLETED when Gemini paraphrase 3 and the repetition finish: final Gemini dispersion and outcome of the repetition.]**

Formulations change not only the model, but also what the aligner manages to recover. Paraphrases 1 and 3 do not ask to report the text "exactly as it appears in the sentence": with Groq the entities discarded because absent from the sentence go from 2 to 11 with paraphrase 1 and to 18 with the minimal prompt, out of 650–690 predicted (6 with paraphrase 2, 4 with the indented JSON), while those discarded because overlapping remain between 7 and 10 in all variants. With Gemini the effect is smaller: the absent ones go from 3 to 6 with paraphrase 1 and to 4 with paraphrase 2. Part of the differences between variants is therefore an effect of converting the output into tags, not of the model's ability to recognise entities.

The experiment has precise limits. The variants were written by us, like the original prompt, and do not cover the space of possible formulations; the order of the examples changes but not their choice, so there is still a single sample of examples. Robustness is measured mostly on zero-shot: the paraphrases concern only that prompt, and for few-shot the variants executed are few. The 300 sentences give wide confidence intervals, within which differences below one point are not distinguishable; each variant is run once, except for the base repetition, and not all combinations were executed because of quota limits. Finally, the variants were run in December and the base runs in early October: a model update on the provider side would be confused with the effect of the formulation, and this is another reason why the base repetition is included.

## 5.8 Costs

| System | Prompt tokens | Response tokens | Time per run |
|---|---|---|---|
| BERT ft (training) | – | – | ~25 min on RTX 4060 |
| BERT ft (inference) | – | – | ~40 s on CPU for 500 sentences, no quota |
| Gemini zero-shot | 226 | 25 | ~40 min for 500 sentences (15 requests per minute) |
| Gemini few-shot | 571 | 25 | ~40 min for 500 sentences (15 requests per minute) |
| Groq zero-shot | 300 | 78 | ~25 min for 300 sentences |
| Groq few-shot | 639 | 77 | ~40 min for 300 sentences (7 s pause), but ~215,000 tokens: more than the daily quota |

<p class="didascalia"><b>Table 9.</b> Indicative costs. Fine-tuning has an initial cost but inference is local, free and reproducible; prompting has zero training cost but depends on quotas and on an external service.</p>

For Gemini few-shot more than doubles the prompt tokens for a gain below one point. For Groq the response tokens are more than triple, probably because they include the model's reasoning (we did not verify this). BERT models process the 500 sentences in about 40 seconds on CPU, with no quotas or costs; on the free tier a Gemini run instead requires about 40 minutes because of the requests-per-minute limit, and a Groq few-shot run alone exceeds the daily token quota. The economic comparison must however be read with care: the cost of fine-tuning includes the hours of annotation, which in our case are free because the dataset already exists; in a new domain they would be the main item.

# 6. Error analysis

## 6.1 Error categories

Every predicted entity (after alignment) is compared with the gold and classified as: correct; spurious (no gold entity overlaps); wrong type (same boundaries, different type); wrong boundaries (same type, different but overlapping boundaries); wrong boundaries and type. Gold entities with no overlapping prediction are counted as missing. We applied the analysis to Gemini (zero-shot and few-shot, 500 sentences), to Groq zero-shot (300 sentences) and to the three supervised models (500 sentences).

| Category | BERT ft (500) | nickprock (500) | Gemini zero (500) | Gemini few (500) | Groq zero (300) | osiria (500) |
|---|---|---|---|---|---|---|
| Correct predictions | 984 | 979 | 933 | 938 | 540 | 910 |
| Wrong type (same boundaries) | 9 | 12 | 34 | 32 | 31 | 31 |
| Wrong boundaries (same type) | 8 | 9 | 23 | 22 | 18 | 51 |
| Wrong boundaries and type | 3 | 3 | 7 | 7 | 8 | 10 |
| Spurious (no overlapping gold entity) | 7 | 7 | 55 | 43 | 40 | 60 |
| Missing gold entities | 6 | 6 | 10 | 8 | 9 | 6 |

<p class="didascalia"><b>Table 10.</b> Error categories. For Gemini and Groq, entities discarded by alignment are excluded (4 for Gemini zero-shot, 2 for Gemini few-shot, 10 for Groq).</p>

<figure>
<img src="figura_errori.png" alt="Error categories per system">
<figcaption><b>Figure 3.</b> Percentage composition of the classified items per system. The green part is the share of correct entities; the other components are the error categories. Prompting systems produce many more spurious entities and many more type errors; our model and <code>nickprock</code> have a nearly identical profile, while <code>osiria</code> approaches the prompting systems in the number of spurious entities.</figcaption>
</figure>

The profile of our model is almost superimposed on that of `nickprock`: same quantities, same categories. This is strong evidence that the two models learned the same conventions of the gold. The residual errors are few and concentrated in ambiguous cases: "Regan" and "RAM" annotated as MISC but predicted as PER or ORG, "Sky" as ORG instead of MISC, and some debatable boundaries ("Port-Cros ?" with the question mark included, "Maine e Loira" instead of "Maine").

The most frequent type confusions are: for Gemini zero-shot LOC predicted as MISC (13 cases), LOC as ORG (8), MISC as ORG (5) and PER as MISC (3); for Gemini few-shot LOC as MISC (11), MISC as ORG (7) and LOC as ORG (6); for Groq LOC as MISC (13), LOC as ORG (4), MISC as PER (3) and MISC as ORG (3); for `osiria` LOC as MISC (9) and ORG as MISC (5); for `nickprock` the cases are few (12 in total), with MISC confused with ORG (3) and with PER (2). Except for `nickprock`, the most frequent type error is a gold location predicted as MISC.

For Gemini few-shot mainly reduces spurious entities (from 55 to 43) and, to a lesser extent, missing ones (from 10 to 8) and type errors (from 34 to 32), with 5 more correct predictions (from 933 to 938). The LOC-to-MISC confusion falls from 13 to 11 cases and LOC-to-ORG from 8 to 6, but MISC-to-ORG rises from 5 to 7. This is consistent with a limited effect of the examples, which discourage some of the unrequested entities without correcting the differences in convention. We did not test these differences with the bootstrap.

The table refers to seed 0; seeds 1 and 2 have the same profile with small oscillations: correct 980–984, wrong type 9–13, wrong boundaries 8–10, boundaries and type 2–3, spurious entities 6–7, missing entities 6–8. The difference of five correct entities between seed 0 (984) and seeds 1 and 2 (980) is of the same order as the difference between seeds and `nickprock`, and confirms that the comparison between the two models should be read as parity. The qualitative profiles (almost no spurious entities, few type and boundary errors) are identical across the three seeds.

## 6.2 LLM errors

The LLM errors we observed (Gemini and Groq on the test set, Gemini on the development set) fall into three families.

**Too many MISC on common words.** Among the spurious cases appear words such as "visigota", "settimana santa", "clinamen", "anagrafe pubblica degli eletti", "Coniche", and "papa" labelled PER. They are largely common nouns or adjectives: plausible model errors, which explain the low precision on MISC (Section 5.4). We cannot exclude that some are legitimate entities not annotated by the gold, because we did not manually classify these cases.

**Boundary and title conventions.** The gold sometimes includes the prefix and sometimes not. The model returns "Clearwell" where the gold has "castello di Clearwell", "Nanchino" (LOC) where the gold has "massacro di Nanchino" (MISC), "Nicomedia" where the gold has "Antimo di Nicomedia" (PER), "Beata Vergine Maria" (PER) where the gold has "Natività della Beata Vergine Maria" (MISC). On titles, the model returns "Lo squalo ( Jaws )" in full while the gold annotates only "Lo": here the model's answer is more sensible than the annotation.

With Gemini a systematic case appears on event names: the gold includes the year in the name ("Gran Premio di Spagna 1951", "Campionato europeo di Formula 2 1981") while the model excludes it, and includes generic words that the model omits ("lago di Ocrida", "battaglia di Fort Pillow"). Convention differences therefore appear in both LLMs and are not corrected by the examples in the prompt: Gemini's boundary errors fall only from 23 to 22 with few-shot.

**Type ambiguity.** "Peter Pan" as a video-game character (PER in the model, MISC in the gold), "Aeroporto Internazionale Julius Nyerere" (ORG against LOC), "Hollywood Walk of Fame" (MISC against LOC), "Lincestide" (MISC against LOC), "Regan" (PER against MISC), and the names of ancient peoples "Olcadi" and "Carpetani" (MISC in the model, LOC in the gold).

On the development set with Gemini zero-shot we also observed cases linked to the limits of the BIO scheme: a title containing a person's name (the model lists both the title and the person, but the BIO scheme does not represent nested entities and the second is discarded as overlapping), a word listed with two different types ("Elisa" as a person and as an album title) and a long street name, "Strada statale 275 di Santa Maria di Leuca", split by the model into two entities.

## 6.3 Fine-tuned model errors

Our model makes few mistakes, and some of the errors are artefacts of token classification: "Port-Cros ?" and "Maine e" (the location tag extends to punctuation and to a conjunction), "Ray-Ban Aviator" against the gold "Ray-Ban". An LLM does not make errors of this kind: its errors are semantic (wrong type or unrequested entities). In some cases the model is **more complete than the gold**: for "Lo squalo (Jaws)" it predicts the whole title while the gold annotates only "Lo"; for "Crist di Cynewulf" it predicts the whole expression while the gold annotates only "Crist". These cases are counted as boundary errors, but they are probably gold errors.

`nickprock` has a nearly identical profile: 979 correct, 12 type errors, 9 boundary errors, 7 spurious entities. The difference with our model (980–984 correct across the three seeds) is one to five entities out of 1,014, compatible with the statistical parity measured with the bootstrap. This is an indication that the advantage of fine-tuning does not depend on a particular training recipe, but on having seen data with the same conventions.

`osiria` produces 60 spurious entities (among them common nouns such as "partito", "repubblica", "elezioni", labelled ORG or MISC) and 51 boundary errors: "isola di Zanzibar" and "fiume Tago" where the gold has only the name, but also truncated entities ("National Guard of the" instead of "National Guard of the United States", "Il gabinetto del dottor" instead of "Il gabinetto del dottor Caligari"). We hypothesise that this depends on different annotation conventions in its training data, but we have not seen those data; the fact that with partial match `osiria` reaches 0.926 (against 0.877 with exact match) is consistent with this hypothesis.

## 6.4 Shared errors and gold noise

To understand how much of the disagreement depends on the gold, we counted, on the 500 sentences, how many gold entities are found (exact match) by each of the five systems available on the 500 sentences (our BERT, Gemini zero-shot and few-shot, `nickprock`, `osiria`).

| Found by | Entities | % |
|---|---|---|
| all 5 systems | 854 | 84.2% |
| 4 systems | 73 | 7.2% |
| 3 systems | 42 | 4.1% |
| 2 systems | 25 | 2.5% |
| 1 system | 6 | 0.6% |
| **no system** | **14** | **1.4%** |

<p class="didascalia"><b>Table 11.</b> Distribution of the 1,014 gold entities by number of systems that recognise them (exact match).</p>

The important fact is that the supervised model recovers **two** of the sixteen entities that the four previous systems did not find: "Baja" and "California" (ID 9038), which the gold splits into two adjacent LOC entities. It is the only case in which BERT finds something that no one else finds, and it is not a recovery of knowledge: it is the correct reading of an annotation artefact. The 14 entities that remain unfound by anyone are "Regan", "Lo", "squalo", "I", "RAM", "Maine", "Slávičie", "Crist", "Brasile", "Ray-Ban", "Aviator", "Sarmati", "Iazigi" and "Mitridate": ambiguous cases or gold errors. Six of them belong to pairs of adjacent entities ("Lo"/"squalo", "Ray-Ban"/"Aviator", "Sarmati"/"Iazigi") that the systems tend to return as a single entity. Adding XLM-RoBERTa as a sixth system brings the entities found by no one down to **12 out of 1,014 (1.2%)**: the two recovered are "Maine" and "Slávičie", two boundary cases that no other system returns exactly. The picture does not change: the part of the noise recoverable with more supervision remains marginal, and the entities found by all drop from 84.2% to 83.5% only because the sixth system is an additional constraint.

This resizes the hypothesis that gold noise is the main explanation for the errors of prompting systems: part of the noise is not recoverable even by a model trained on the same data. The value 1.4% (1.2% with six systems) is a lower bound and an indication, not an estimate of the noise: an entity annotated badly but found by chance by a system does not appear, and different systems can be wrong together for other reasons (ambiguous names, widespread conventions). The prudent conclusion is that most errors are system-specific, while differences in convention on boundaries and on MISC explain part of the rest.

# 7. Discussion and limitations

## 7.1 Answers to the research questions

**1. LLMs against fine-tuned models (RQ1, RQ2).** The best fine-tuned model (0.970, standard deviation 0.0025 over three seeds) beats the best LLM (Gemini few-shot, 0.912) by 5.7 points, and about half of the gap lies in MISC. The strongest public model (0.967) is on a par with ours: the advantage of fine-tuning is therefore reproducible with a documented training procedure and without exact overlap with the test set. A prompt-guided LLM approaches fine-tuned models on PER and, to a lesser extent, on LOC and ORG; on MISC, which depends on the conventions of the dataset, the model that has seen data similar to the test set has a clear advantage.

**2. Effect of the examples (RQ1).** Few-shot helps Gemini little (+0.9 points on the 500 sentences, with a prompt more than twice as long) and Groq more (+2.0 on the 300 sentences). It is compatible with the hypothesis that the examples serve mostly the weaker model, but it remains a hypothesis: we have a single sample of examples.

**3. Differences between LLMs (RQ1).** Gemini 3.1 Flash Lite beats gpt-oss-120b in zero-shot (+3.2 points) while in few-shot the gap is not significant (+1.7). The comparison is not controlled (different providers, sizes and settings).

**4. How much data is needed (RQ4).** The learning curve (Section 5.5) shows that fine-tuning beats Gemini zero-shot and few-shot already with **about 3,000–4,000 sentences** (at 3,000 and 3,700 respectively), that is 3–4% of the official training set. At 44,000 sentences it is 0.2 points from `nickprock` and within the uncertainty between seeds; the nominal crossing falls around 60,000. The curve saturates in the last stretch (44,000 → 88,400: +0.5 points). The practical message: the advantage of the supervised paradigm does not require the whole dataset.

**5. Model or gold errors (RQ3, RQ5).** Only 1.4% of the gold entities are found by no system, so the most evident gold noise does not explain the gaps. However, partial match reduces the gap between systems by 2–5 points and the error categories indicate that boundaries, titles and MISC depend on conventions. F1 with exact match therefore measures in part how much a system has seen the conventions of the dataset, and it should always be reported together with partial match. The error profile of our model is almost identical to that of `nickprock` and very different from that of the LLMs: the two approaches do not get the same things wrong.

## 7.2 What the comparison actually measures

The 6–7 point gap does not arise from superior "world knowledge": on well-defined types prompting is already at 0.98 F1, and the supervised model recovers almost none of the entities that no system finds. The advantage arises from three different mechanisms, which the analysis allows us to separate.

The first is learning the **annotation conventions**. The gold does not follow an abstract definition of entity: it follows the choices of whoever annotated WikiNEuRal. What MISC is, whether a title includes the article, whether a prefix such as "isola di" is part of the location, are decisions that the dataset encodes implicitly and that a prompt cannot convey in a few lines. The proof is that the gap is concentrated on MISC (0.882 against 0.636) and halves when MISC is removed.

The second is the **structural consistency of the output**. A token classification model produces by construction a valid BIO sequence: each token has a single label, entities do not overlap, boundaries are compatible with the scheme. An LLM produces free text, and parsing must resolve overlapping entities, texts not found, different formats. The spurious errors of prompting systems (55 for Gemini zero-shot against 7 for BERT) are largely an effect of this misalignment: the model lists plausible entities that the gold does not contain, or lists them in an order that makes alignment ambiguous.

The third is **type calibration**. On PER, LOC and ORG prompting has already learned the distinction from pre-training; fine-tuning refines it (ORG from 0.893 to 0.972) because it sees examples of the domain and of the local convention. On MISC, where the category is defined by exclusion, fine-tuning has a structural advantage: it can learn from examples what the dataset considers "other", whereas the prompt must describe it in words.

These mechanisms also explain **when prompting is preferable**. If there are no annotated data, if the domain is new, if entities change continuously (products, events, emerging proper names), fine-tuning requires an annotation cycle that prompting eliminates. If the task requires a rigid format, on the other hand, prompting requires parsing and validation work that erodes much of the advantage. And if the prompting model is much larger than the one used here, part of the gap might close: this experiment does not completely separate the effect of the paradigm from that of model size, and should be read as a comparison between practicable pipelines, not between architectures.

## 7.3 Internal validity

Three choices strengthen internal validity. The prompts were developed only on the dev set and frozen before the test; the checkpoint is chosen on validation only; evaluation uses the same function for all systems. The paired bootstrap accounts for sentence variability and comparisons are made on the same 500 sentences, with Groq's 300 sentences as a random prefix of the same 500.

Three problems remain. The first is that the test set contains only sentences with at least one entity, so precision is optimistic and does not measure hallucinations on text without entities. The second is that the prompts were written by a single person: Section 5.7 measures the sensitivity to formulation, but its variants were written by us as well and do not cover the space of possible formulations. The third is that multiple comparisons are not formally corrected.

## 7.4 External validity

WikiNEuRal is built from Italian Wikipedia, and the BERT used is pre-trained on the same source. It is not possible to exclude that pre-training has seen texts from which the gold derives. This is a structural limitation of the comparison between pre-trained encoders and datasets built from the same source, not removable with the available data; it should be noted, however, that it also applies to the public models and that the gap with respect to prompting is large and consistent across all types.

A second limitation is language and domain: the results hold for encyclopaedic Italian. They do not necessarily transfer to clinical, legal or social texts, where vocabulary and annotation conventions are different.

## 7.5 Limitations

- **Uncontrolled comparison between families**: architecture, data, output conversion and quotas are different. The second encoder (Section 5.6) reduces the problem but does not eliminate it: XLM-RoBERTa is 1.7 points below the Italian BERT, so the absolute level of fine-tuning also depends on the chosen model.
- **`nickprock`**: model card inconsistent with the labels, uncertain training data, possible overlap with the test set that cannot be verified, mapping to four types chosen by us.
- **A single sample of few-shot examples** and a single run per configuration: temperature 0 does not guarantee identical results across runs.
- **Confidence intervals** only on sentence variability; pairwise comparisons are many and not corrected for multiple testing.
- **No sentence without entities** in the benchmark: we do not measure the tendency to invent entities where there are none.
- **Silver and inconsistent gold**: F1 with exact match has a ceiling below 1 (≈0.993). We did not manually classify a sample of errors, so we cannot say how many apparent errors are gold errors: agreement between systems is an indirect indicator.
- **Alignment rules** (discarding overlapping and absent entities, second attempt ignoring case) slightly favour the LLMs.
- **Small dev set** (50 sentences): not enough to choose between prompts.
- **Free models and quotas** change over time: the results refer to November 2026.
- **Fine-tuning**: a single hyperparameter configuration, chosen before seeing the test set and not optimised with a grid. The curve uses the same hyperparameters for all sizes: this is the right choice for comparing sizes, but it penalises small sizes, which would probably require a different learning rate or number of epochs. The three seeds measure initialisation variability, not configuration variability.
- **Pretraining on Wikipedia**: the overlap with WikiNEuRal cannot be verified and cannot be removed with the available data.
- **Learning curve**: fixed hyperparameters for all sizes; no tuning per size; 3 seeds measure initialisation variability, not configuration variability.
- **Prompt robustness**: only 300 sentences (not 500) because of quota limits; only 3 zero-shot paraphrases; only Gemini and Groq; variance estimated on a small sample.
- **Second encoder**: only XLM-RoBERTa tested (2 seeds), with the protocol of the Italian BERT and without specific tuning (validation still rising at the last epoch); other Italian encoders (UmBERTo, GilBERTo, Italian ELECTRA) were not tested.

# 8. Conclusions

On Italian NER, LLMs guided only by a prompt reach F1 around 0.87–0.91 with exact match (0.92–0.95 without MISC), a result close to that of a BERT model fine-tuned without affinity to the test set (0.877) but below an in-domain fine-tuned model (0.970). Examples in the prompt give a modest gain and depend on the model. The greatest uncertainty concerns the MISC category and annotation conventions: partial match and the shared-error analysis show that part of the gaps is not model quality.

The fine-tuned model matches a public model of the same encoder (`nickprock`, 0.967) with a documented training procedure and no exact overlap with the test set. The error analysis shows nearly identical profiles: same categories, same quantities, same ambiguous cases. Gold noise limits the achievable ceiling to about 0.993 and explains part of the residual errors, but not all of them: the entities that no system finds remain 12 out of 1,014 even including the second encoder.

The learning curve shows that fine-tuning beats prompting already with about 3,000–4,000 sentences and saturates beyond 44,000: the whole dataset is not necessary to reach the plateau.

The second encoder confirms the sign but reduces the margin: XLM-RoBERTa, with the same protocol, obtains 0.952, still 4.0 points above Gemini few-shot but 1.7 below the Italian BERT. Part of the advantage therefore depends on the encoder and on its tuning, not only on the paradigm.

The prompt-robustness study shows that formulation moves the result by up to 3.9 points on Groq, more than the interval of a single run would suggest, but that no variant comes close to fine-tuning: the best formulation still loses 7 to 9 points.

In practice, an LLM is a solution without training and without annotated data, but it costs more tokens and time than a modest-sized BERT running on CPU; the choice depends on how much annotation conventions are controlled and on how much data and resources are available. The work leaves three developments: extending the prompt-robustness study to more paraphrases and to few-shot, to separate model quality from formulation quality; the specific optimisation of XLM-RoBERTa, which with the Italian BERT protocol did not saturate and might recover part of the gap; evaluation on domains other than Wikipedia, where the advantage of pre-training on the same source is no longer a confounding factor.

# 9. Reproducibility

The main scripts are: `crea_sottoinsieme.py`, `crea_dev.py` and `crea_esempi.py` (data and seeds), `esegui.py` (LLM calls, with resume after interruptions), `esegui_hf.py` (fine-tuned models), `allinea.py` (from textual output to tags), `valutazione.py`, `valuta_run.py`, `match_parziale.py`, `bootstrap.py` and `bootstrap_multiseed.py`, `analisi_errori.py` and `errori_condivisi.py`. For fine-tuning: `addestra_ft.py` (one run), `griglia_ft.sh` (learning grid), `secondo_encoder.sh` (XLM-RoBERTa), `riassumi_griglia.py` and `riassumi_seed.py` (aggregation), `figura_curva.py`, `figura_encoder.py` and `figura_errori.py` (figures).

All seeds are fixed (42 for the test set, 7 for development, 11 for the examples, 0 for the bootstrap, 123 for fine-tuning validation, 0–2 for the training seeds). API keys are not in the repository: every user uses their own. Outputs are in `outputs/` in JSONL format, with one record per sentence containing the identifier, the model, the raw answer and the predicted tags. Metrics are recomputed from the JSONL files with the evaluation scripts, without manual steps.

The main commands are the following.

<pre><code># fine-tuning (one run)
.venv/bin/python src/addestra_ft.py --n_train 0 --n_val 2000 \
    --epoche 4 --lr 3e-5 --batch 32 --seed 0 --out modelli/ft_s0

# predictions and metrics on the benchmark
.venv/bin/python src/esegui_hf.py --modello modelli/ft_s0 \
    --dati data/test_subset.jsonl --n 500 --out outputs/test_ft_s0.jsonl
.venv/bin/python src/valuta_run.py outputs/test_ft_s0.jsonl

# paired bootstrap comparison
.venv/bin/python src/bootstrap.py outputs/test_ft_s0.jsonl \
    outputs/test_fine_tuned_nickprock.jsonl --n 500 --b 2000

# learning curve (3 seeds, nested subsets)
bash src/griglia_ft.sh 4
.venv/bin/python src/riassumi_griglia.py
.venv/bin/python src/figura_curva.py

# second encoder (XLM-RoBERTa, 2 seeds, full size)
bash src/secondo_encoder.sh
.venv/bin/python src/figura_encoder.py

# report compilation
.venv/bin/python src/compila_relazione.py</code></pre>

Versions used: Python 3.15, PyTorch 2.15.0+cu132, Transformers 5.19.0, seqeval, datasets. Hardware: RTX 4060 Laptop with 8 GB, driver 615.78.08. Free-tier limits and model names refer to November 2026.

# Appendix A. Zero-shot prompt

Text of the zero-shot prompt (in the repository, file `src/prompts.py`). The few-shot prompt appends the line `Esempi:` followed by eight pairs in the format `Frase: ...` and `Risposta: [...]` (file `src/esempi_few_shot.json`). The prompt is reproduced verbatim in Italian, the language in which it was submitted to the models.

```
Sei un sistema di Named Entity Recognition per l'italiano.
Estrai dalla frase tutte le entità nominate e classificale in uno di questi tipi:
- PER: persone
- LOC: luoghi (città, paesi, regioni, fiumi, monti, ecc.)
- ORG: organizzazioni (società, enti, partiti, squadre, ecc.)
- MISC: altre entità nominate (opere, programmi, prodotti, eventi, missioni, ecc.)

Rispondi solo con un array JSON di oggetti con i campi "text" (il testo esatto come compare nella frase) e "type" (PER, LOC, ORG o MISC).
Scrivi l'array compatto, su una sola riga.
Se nella frase non ci sono entità, rispondi con [].
Non aggiungere altro testo.
```

# References

<p class="voce">Babelscape. <i>WikiNEuRal</i>. Hugging Face dataset, https://huggingface.co/datasets/Babelscape/wikineural.</p>

<p class="voce">Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., et al. (2020). Language Models are Few-Shot Learners. <i>Advances in Neural Information Processing Systems</i> 33 (NeurIPS 2020).</p>

<p class="voce">Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzmán, F., Grave, E., Ott, M., Zettlemoyer, L., Stoyanov, V. (2020). Unsupervised Cross-lingual Representation Learning at Scale. <i>ACL 2020</i>.</p>

<p class="voce">Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. <i>NAACL-HLT 2019</i>.</p>

<p class="voce">Efron, B., Tibshirani, R. J. (1993). <i>An Introduction to the Bootstrap</i>. Chapman & Hall.</p>

<p class="voce">Google. <i>Gemini 3.1 Flash Lite</i>. API documentation and rate limits.</p>

<p class="voce">Groq. <i>openai/gpt-oss-120b</i>. API documentation and rate limits.</p>

<p class="voce">Hugging Face. <i>nickprock/bert-italian-finetuned-ner</i>. Model card, https://huggingface.co/nickprock/bert-italian-finetuned-ner.</p>

<p class="voce">Hugging Face. <i>osiria/bert-italian-cased-ner</i>. Model card, https://huggingface.co/osiria/bert-italian-cased-ner.</p>

<p class="voce">Loshchilov, I., Hutter, F. (2019). Decoupled Weight Decay Regularization. <i>ICLR 2019</i>.</p>

<p class="voce">Nakayama, H. (2018). <i>seqeval: A Python framework for sequence labeling evaluation</i>. Software, https://github.com/chakki-works/seqeval.</p>

<p class="voce">Schweter, S. (2019). <i>Italian BERT and ELECTRA models</i>. https://github.com/dbmdz/berts, model <code>dbmdz/bert-base-italian-cased</code>.</p>

<p class="voce">Tedeschi, S., Maiorca, V., Campolungo, N., Cecconi, F., Navigli, R. (2021). WikiNEuRal: Combined Neural and Knowledge-based Silver Data Creation for Multilingual NER. <i>Findings of EMNLP 2021</i>.</p>

<p class="voce">Tjong Kim Sang, E. F., De Meulder, F. (2003). Introduction to the CoNLL-2003 Shared Task: Language-Independent Named Entity Recognition. <i>CoNLL 2003</i>.</p>

<p class="voce">Wolf, T., Debut, L., Sanh, V., Chaumond, J., Delangue, C., Moi, A., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. <i>EMNLP 2020: System Demonstrations</i>.</p>
