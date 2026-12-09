# Speaker notes

Expected duration: **15 minutes of speech, ~17–18 actual, cap 20**. 15 slides: each entry says what to say, not what to read, because the numbers are already on the slide. Slides 6–12 are the ones that can stretch: if time runs long, cut there.

| # | Slide | Time | What to say |
|---|---|---|---|
| 1 | Cover | 20 s | Introduction, title, authors. One sentence on the topic: two ways of doing NER, same benchmark. |
| 2 | The problem | 70 s | Define NER and BIO in 20 seconds. Then the point: the comparison is often made in an uncontrolled way; we make it controlled. State the five RQs. |
| 3 | Data | 60 s | WikiNEuRal is silver, built from Wikipedia. 500 sentences, 1,014 entities. Stress the checks: zero overlap, frozen prompts. The gold is noisy: ceiling 0.993. |
| 4 | Systems | 45 s | Five main systems plus XLM-R. Groq on 300 sentences because of quota. Same evaluation function for all. |
| 5 | Method | 60 s | Two columns: LLMs produce text, which must be parsed and aligned; BERT produces BIO directly. Mention paired bootstrap and 3 seeds. |
| 6 | Results | 75 s | The central number: 0.970 against 0.912. Parity with nickprock, significant difference with the prompts. Seed sd is 0.0025: much smaller than the gaps. |
| 7 | Gap and MISC | 90 s | Two steps: removing MISC halves the gap; by type, PER is almost solved by all and the hole is LOC, ORG and especially MISC, where LLMs over-predict. This is the interpretation slide. |
| 8 | Few-shot | 50 s | Examples help little and depend on the model. A single sample: caution. |
| 9 | Prompt robustness | 70 s | The question: does the gap depend on how the prompt is written? Variants on the same 300 sentences; compare the spread with two yardsticks: the spread across BERT seeds (max − min 0.010, sd 0.005) and the gap (0.067). Groq zero-shot spans 0.844–0.883 (3.9 points, three to four times the seed spread), Gemini 1.6 points. A poor prompt loses up to 2 points, but the best gains at most 1.7 and stays 6.5–9 points behind BERT. The nicest result: once the eight examples are there, the paraphrases move the result by at most about one point, so the examples absorb the wording. Mention the alignment effect (absent entities from 2 to 18 with the minimal prompt). |
| 10 | Curve | 80 s | Describe the shape: vertical, then the crossing with the prompts at 3,000–3,700 sentences, then the plateau at 44,000. Close on the practical message: the whole dataset is not needed. |
| 11 | Encoder | 80 s | Same protocol, only the model changes: XLM-R 0.952 against 0.970. The paradigm holds, the margin shrinks; without MISC the advantage over few-shot is not significant. 0.952 is a lower bound. |
| 12 | Errors | 70 s | BERT's profile is almost superimposed on nickprock; LLMs produce many more entities. The 1.4% found by no one drops to 1.2% with XLM-R. Noise does not explain the gaps. |
| 13 | Mechanisms | 80 s | Three mechanisms: conventions, structural consistency, calibration. Close with when prompting is preferable and with the cost (25 min training, 40 s inference). |
| 14 | Limitations | 50 s | Do not read them all: mention uncontrolled comparison, a single few-shot sample (robustness is measured, but on few variants), silver gold, a single additional encoder. |
| 15 | Conclusions | 70 s | Four points, one per sentence. Close on the message: fine-tuning learns conventions, not knowledge. Thank the audience and open the questions. |

Total speech: **~15 minutes**. The margin up to 20 is for pauses, pointing at figures and mid-talk clarification questions.

## Likely questions

- **"How significant is the advantage?"** +5.7 and +6.6 with bootstrap CIs that exclude zero; +0.2 on nickprock is parity.
- **"Why did you not correct the gold?"** To stay comparable with other work on WikiNEuRal; the estimated ceiling is 0.993.
- **"Does fine-tuning just have more data?"** No: the curve shows that 3–4k sentences are enough, and the gain holds with the same encoder. It is the learned convention.
- **"Does XLM-R weaken the thesis?"** It partly resizes it: the paradigm remains superior, but the absolute level depends on the encoder. Say it openly.
- **"Why not a larger model?"** It would not separate paradigm and size; it is declared among the limitations. The comparison is between practicable pipelines.
- **"Are the prompts robust?"** Section 5.7: three paraphrases, indented JSON and a repetition of the base, on the same 300 sentences. The spread must be compared like with like: max − min 0.039 against 0.010 across BERT seeds (sd 0.015 against 0.005), and with the gap (0.067). Groq zero-shot spans 3.9 points, but the best formulation still loses 6.5–9 points to BERT. In few-shot the wording barely matters: at most about one point, which is the effect of the examples.
- **"Why only 300 sentences?"** The free quota: Gemini 500 requests per day, Groq 200,000 tokens. These are the same 300 sentences on which every system, Groq included, is available, and the yardsticks are recomputed there as well.
- **"What does the base repetition measure?"** The same prompt run twice at temperature 0: it says how much the result changes with nothing changed. Variants are read net of that variability.
- **"Did you try a different order of the examples?"** The variant is implemented (`fs_ordine2`), but it was not run because of quota; it is declared in the limits. The base repetition measures run-to-run variability, not the effect of the order.
- **"What if the model changed since October?"** Base runs are from early October, variants from December. The base repetition answers it for Groq: 0.884 against 0.886, so the model did not change. On Gemini we could not repeat the base, and this is declared.
- **"Why do absent entities grow with paraphrase 1?"** It does not ask for the text "exactly as it appears in the sentence": the model rewrites more and the aligner cannot find it. Part of the difference is output conversion, not entity recognition.
- **"Could a better variant change the conclusions?"** Only if the gain approached the 6.7-point gap; with 300 sentences, differences below one point are not distinguishable (a single run has a ±2.5-point interval).
- **"How did you handle quotas?"** Gemini 500 requests/day, Groq 200k tokens/day on 300 sentences; automatic resume of runs.

## If time is short (10 minutes)

Keep: **1, 2, 3, 6, 7, 10, 11, 15**.

Skip or merge: 4 (name the systems aloud), 5 (method in the speech), 8, 9 (just "variants move the result but stay 6.5–9 points behind"), 12 (just "1.4% is found by no one"), 13 (one mechanism only, conventions), 14 (mention two limitations aloud).
