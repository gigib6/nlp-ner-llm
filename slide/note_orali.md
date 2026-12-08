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
| 9 | Curve | 80 s | Describe the shape: vertical, then the crossing with the prompts at 3,000–3,700 sentences, then the plateau at 44,000. Close on the practical message: the whole dataset is not needed. |
| 10 | Encoder | 80 s | Same protocol, only the model changes: XLM-R 0.952 against 0.970. The paradigm holds, the margin shrinks; without MISC the advantage over few-shot is not significant. 0.952 is a lower bound. |
| 11 | Errors | 70 s | BERT's profile is almost superimposed on nickprock; LLMs produce many more entities. The 1.4% found by no one drops to 1.2% with XLM-R. Noise does not explain the gaps. |
| 12 | Mechanisms | 80 s | Three mechanisms: conventions, structural consistency, calibration. Close with when prompting is preferable and with the cost (25 min training, 40 s inference). |
| 13 | Limitations | 50 s | Do not read them all: mention uncontrolled comparison, a single few-shot sample, silver gold, a single additional encoder. |
| 14 | Conclusions | 70 s | Four points, one per sentence. Close on the message: fine-tuning learns conventions, not knowledge. |
| 15 | Closing | 10 s | Thank the audience and open the questions. |

Total speech: **~15 minutes**. The margin up to 20 is for pauses, pointing at figures and mid-talk clarification questions.

## Likely questions

- **"How significant is the advantage?"** +5.7 and +6.6 with bootstrap CIs that exclude zero; +0.2 on nickprock is parity.
- **"Why did you not correct the gold?"** To stay comparable with other work on WikiNEuRal; the estimated ceiling is 0.993.
- **"Does fine-tuning just have more data?"** No: the curve shows that 3–4k sentences are enough, and the gain holds with the same encoder. It is the learned convention.
- **"Does XLM-R weaken the thesis?"** It partly resizes it: the paradigm remains superior, but the absolute level depends on the encoder. Say it openly.
- **"Why not a larger model?"** It would not separate paradigm and size; it is declared among the limitations. The comparison is between practicable pipelines.
- **"Are the prompts robust?"** A study is planned in Section 5.7 and not yet included; a single sample of examples is a declared limitation.
- **"How did you handle quotas?"** Gemini 500 requests/day, Groq 200k tokens/day on 300 sentences; automatic resume of runs.

## If time is short (10 minutes)

Keep: **1, 2, 3, 6, 7, 9, 10, 14, 15**.

Skip or merge: 4 (name the systems aloud), 5 (method in the speech), 8, 11 (just "1.4% is found by no one"), 12 (one mechanism only, conventions), 13 (mention two limitations aloud).
