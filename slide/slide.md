<!-- layout: copertina -->
<div class="occhiello">Alma Mater Studiorum · Università di Bologna · NLP 2026/27</div>

# Prompting vs fine-tuning per il NER in italiano

<div class="sottotitolo">Un confronto controllato su WikiNEuRal: LLM zero-shot e few-shot, encoder fine-tuned, curva di apprendimento</div>

<div class="autori">Luigi Botrugno · Simone Samoggia</div>
<div class="data">Appello del 17 dicembre 2026</div>

---

## Il problema

**Named Entity Recognition**: individuare i nomi propri e assegnarli a un tipo.

`PER` persone · `LOC` luoghi · `ORG` organizzazioni · `MISC` tutto il resto

Schema **BIO** (`B-` apre, `I-` continua, `O` fuori); la valutazione è **per entità**, non per token.

<table class="due"><tr>
<td>
<h3>Due paradigmi</h3>
<ul>
<li><strong>Prompting</strong>: descrivi il compito in linguaggio naturale, con zero o pochi esempi</li>
<li><strong>Fine-tuning</strong>: addestra un encoder su dati annotati</li>
</ul>
</td>
<td>
<h3>La domanda</h3>
<p>Quanto vale l'addestramento <strong>in-domain</strong> sullo stesso benchmark, e il divario resiste all'incertezza statistica e all'analisi degli errori?</p>
</td>
</tr></table>

> **RQ** · quanto è difficile · quanto aggiunge il fine-tuning · regge senza MISC · quanti dati servono · gli approcci sbagliano le stesse cose?

---

## Dati: WikiNEuRal italiano

Corpus **silver standard** costruito da Wikipedia: annotazione automatica, quindi convenzioni specifiche e un po' di rumore.

| Split | Frasi | Uso |
|---|---|---|
| `train_it` | 88.400 | addestramento |
| `val_it` | 11.050 | 2.000 frasi per l'early stopping |
| `test_it` | 11.069 | 500 estratte (seed 42) |

**Benchmark**: 500 frasi, **1.014 entità** · LOC 452 · PER 363 · MISC 120 · ORG 77

**Controlli**: 0 frasi di test in train/val · 0 duplicati in train · prompt congelati prima del test · checkpoint scelto solo in validazione

**Gold rumoroso**: 2 MISC che iniziano con `I-`, 5 coppie `B-`/`B-` adiacenti → tetto stimato **F1 ≈ 0,993**

---

## I sistemi a confronto

| Sistema | Tipo | Frasi |
|---|---|---|
| Gemini 3.1 Flash Lite, zero / few-shot | LLM proprietario | 500 |
| gpt-oss-120b (Groq), zero / few-shot | LLM open-weight | 300* |
| **BERT italiano ft WikiNEuRal, 3 seed** | `dbmdz/bert-base-italian-cased` | 500 |
| `nickprock/bert-italian-finetuned-ner` | BERT pubblico | 500 |
| `osiria/bert-italian-cased-ner` | BERT pubblico | 500 |
| XLM-RoBERTa ft WikiNEuRal, 2 seed | secondo encoder | 500 |

\* quota Groq: 200.000 token al giorno

Stessi prompt, temperatura 0, stessa funzione di valutazione per tutti.

---

## Metodo: dalla risposta al F1

<table class="due"><tr>
<td>
<h3>Prompting</h3>
<ul>
<li>Output libero → parsing JSON (<code>text</code>, <code>type</code>)</li>
<li>Allineamento deterministico ai token → tag BIO</li>
<li>Entità non allineabili scartate e contate: <strong>&lt; 1,6%</strong></li>
<li>Nessun JSON non valido nelle run finali</li>
</ul>
</td>
<td>
<h3>Fine-tuning</h3>
<ul>
<li>4 epoche · lr 3e-5 · batch 32 · <code>max_len</code> 384</li>
<li>Early stopping, patience 2, su 2.000 frasi</li>
<li>3 seed (0, 1, 2) · mixed precision bf16</li>
<li>Una run completa: <strong>~25 min</strong> su RTX 4060</li>
</ul>
</td>
</tr></table>

**Metriche**: F1 esatto a livello di entità (`seqeval`) · senza MISC · match parziale · solo confini

**Incertezza**: bootstrap accoppiato, 2.000 ricampionamenti + deviazione standard tra seed

---

## Risultati principali

| Sistema | F1 esatto | IC 95% |
|---|---|---|
| **BERT ft WikiNEuRal (3 seed)** | **0,970** ± 0,0025 | [0,959; 0,979] |
| `nickprock` | 0,967 | [0,956; 0,978] |
| Gemini few-shot | 0,912 | [0,893; 0,931] |
| Gemini zero-shot | 0,903 | [0,883; 0,923] |
| `osiria` | 0,877 | [0,852; 0,898] |

- vs `nickprock`: **+0,2 punti** [−0,3; +0,8] → **parità statistica**
- vs Gemini: **+5,7** few-shot [+4,0; +7,4] e **+6,6** zero-shot [+4,8; +8,5] → **significativo**
- variabilità tra seed: **0,0025**, un ordine di grandezza sotto i divari misurati

---

## Il divario in un colpo d'occhio

<table class="barre">
<tr><td class="nome"><b>BERT ft (3 seed)</b></td><td class="pista"><div style="width:80%; background:#2b6cb0"></div></td><td class="valore"><b>0,970</b></td></tr>
<tr><td class="nome">nickprock</td><td class="pista"><div style="width:78%; background:#4a5568"></div></td><td class="valore">0,967</td></tr>
<tr><td class="nome">Gemini few-shot</td><td class="pista"><div style="width:41%; background:#dd6b20"></div></td><td class="valore">0,912</td></tr>
<tr><td class="nome">Gemini zero-shot</td><td class="pista"><div style="width:35%; background:#dd6b20"></div></td><td class="valore">0,903</td></tr>
<tr><td class="nome">osiria</td><td class="pista"><div style="width:18%; background:#a0aec0"></div></td><td class="valore">0,877</td></tr>
</table>

<div class="nota">Asse troncato: 0,85–1,00. Le barre sono proporzionali all'F1 nel tratto visualizzato, non all'intera scala 0–1.</div>

**Lo stesso encoder, addestrato in-domain, arriva alla pari del miglior modello pubblico.**

---

## Metà del divario è MISC

| Confronto | F1 esatto | Senza MISC |
|---|---|---|
| vs Gemini zero-shot | +6,6 | **+3,6** [2,2; 5,0] |
| vs Gemini few-shot | +5,7 | **+3,0** [1,6; 4,4] |
| vs `nickprock` | +0,2 | +0,3 [−0,1; 0,9] |

Togliendo MISC il vantaggio del fine-tuning **si dimezza**.

MISC è definita per esclusione: il prompt non può trasmettere in poche righe che cosa il dataset considera «altro».

> La parte difficile del compito non è conoscenza del mondo: è **convenzione di annotazione**.

---

## Dove si apre il divario

| Sistema | PER | LOC | ORG | MISC |
|---|---|---|---|---|
| BERT ft (3 seed) | 0,984 | **0,980** | **0,972** | **0,882** |
| Gemini zero-shot | 0,981 | 0,927 | 0,893 | 0,636 |
| `osiria` | 0,971 | 0,875 | 0,753 | 0,714 |

- **PER** è quasi risolto da tutti: 0,96–0,99
- il divario si apre su **LOC** (−5,3), **ORG** (−7,9) e soprattutto **MISC** (−24,6)
- su MISC gli LLM hanno precision ≈ 0,44–0,60: assegnano MISC molto più spesso del gold
- `osiria`, addestrato su convenzioni diverse, sbaglia ORG come i modelli a prompting

**La categoria «altro» è il vero test delle convenzioni del dataset.**

---

## Quanto aiutano gli esempi?

| Confronto | Guadagno few-shot | Frasi |
|---|---|---|
| Gemini | +0,9 [0,2; 1,7] | 500 |
| Gemini | +0,5 [−0,3; 1,3] | 300 |
| Groq | +2,0 [0,8; 3,4] | 300 |

- gli esempi aiutano, ma **poco**: meno di un punto su Gemini
- su Groq, il modello più debole, l'effetto è doppio
- costo: prompt Gemini da **226 a 571 token** per +0,9 di F1
- **un solo campione di esempi**: l'effetto potrebbe cambiare con esempi diversi

> Ipotesi plausibile: gli esempi servono soprattutto al modello più debole. Non è una conclusione, è un indizio.

---

## Quanti dati servono? La curva di apprendimento

<figure>
<img src="report/figura_curva_apprendimento.png" alt="Curva di apprendimento">
</figure>

<div class="didascalia">F1 sul benchmark di 500 frasi in funzione delle frasi di training (scala logaritmica), media ± ds su 3 seed. Linee: Gemini zero-shot 0,903 · Gemini few-shot 0,912 · nickprock 0,967.</div>

---

## Tre regimi, un messaggio pratico

<table class="kpi"><tr>
<td><div class="num">3.000–3.700</div><div class="lab">frasi per superare Gemini zero-shot e few-shot</div></td>
<td><div class="num">44.000</div><div class="lab">frasi per arrivare a 0,2 punti da nickprock</div></td>
<td><div class="num">+0,5</div><div class="lab">punti da 44.000 a 88.400: il plateau è raggiunto</div></td>
</tr></table>

**1. Tratto verticale** · 500 → 2.000 frasi: F1 da 0,585 a 0,886, **+30 punti** in tre raddoppi

**2. Tratto pratico** · 3–4% del dataset basta per superare il prompting; a 10.000 frasi siamo a 0,944

**3. Plateau** · 20.000 → 44.000: +1,1 · 44.000 → 88.400: +0,5

> **Non serve l'intero dataset.** Raddoppiare i dati costa il doppio del tempo per mezzo punto di F1.

---

## Il vantaggio dipende dall'encoder?

<figure>
<img src="report/figura_encoder.png" alt="Confronto tra encoder">
</figure>

<div class="didascalia">F1 esatto per BERT italiano (3 seed) e XLM-RoBERTa (2 seed), stesso protocollo e stessi dati. Linea tratteggiata: nickprock 0,967.</div>

---

## XLM-RoBERTa: il paradigma regge, il margine si riduce

| Encoder | F1 esatto | vs BERT italiano |
|---|---|---|
| BERT italiano (3 seed) | **0,970** ± 0,0025 | — |
| XLM-RoBERTa (2 seed) | **0,952** ± 0,006 | **−1,7** [−3,0; −0,6] |

- XLM-R resta **sopra tutti i prompt**: +4,9 su Gemini zero, +4,0 su few-shot
- ma è **1,5 punti sotto** `nickprock` [−2,8; −0,2]
- senza MISC il vantaggio su Gemini few-shot scende a **+1,2** [−0,3; +2,8] → **non significativo**

**Il confronto va letto come due pipeline, non come una misura pura di «supervisionato vs prompting».**

---

## Perché XLM-R va peggio

Tre ipotesi, non separabili con i dati disponibili:

- **pre-training multilingue** su ~100 lingue vs un BERT solo italiano
- **tokenizer SentencePiece** (250.000 unità): segmentazione diversa delle parole italiane
- **protocollo non ottimizzato**: 278M parametri, validazione ancora in crescita all'ultima epoca

> 0,952 è un **limite inferiore**: con un tuning specifico XLM-R potrebbe recuperare parte del divario.

**Conclusione onesta**: una parte del vantaggio dipende dall'encoder e dalla sua messa a punto, non solo dal paradigma.

---

## Il divario dipende dal prompt?

Prime **300 frasi**, stessi modelli, T = 0: **parafrasi**, JSON **indentato**, **ordine** degli esempi, **ripetizione** del base.

| Variante | Gemini zero-shot | Gemini few-shot | Groq zero-shot | Groq few-shot |
|---|---|---|---|---|
| Base | 0,898 | 0,903 | 0,866 | 0,886 |
| Parafrasi 1 | 0,885 | – | 0,872 | – |
| Parafrasi 2 | 0,900 | – | 0,883 | – |
| Parafrasi 3 | – | – | 0,844 | – |
| JSON indentato | – | – | 0,875 | – |

- righelli (stesse frasi): ds tra seed del BERT **0,005** · divario dal miglior prompt **0,067**
- max − min: Groq **0,039** (prompt minimo **−2,2**, parafrasi 2 **+1,7**) · Gemini **0,015**
- un prompt povero costa fino a 2 punti, il migliore ne guadagna ≤ 1,7: il BERT resta a ≥ 7 punti

---

## Cosa sbagliano i sistemi

<figure>
<img src="report/figura_errori.png" alt="Categorie di errore">
</figure>

<div class="didascalia">Composizione delle predizioni per categoria. BERT ft e nickprock hanno un profilo quasi sovrapposto; i modelli a prompting producono molte più entità «in più».</div>

---

## Errori e rumore del gold

| Trovate da | Entità | % |
|---|---|---|
| tutti e 5 i sistemi | 854 | 84,2% |
| 4 sistemi | 73 | 7,2% |
| 3 sistemi | 42 | 4,1% |
| 2 sistemi | 25 | 2,5% |
| 1 sistema | 6 | 0,6% |
| **nessun sistema** | **14** | **1,4%** |

- con XLM-R come sesto sistema: **12 su 1.014 (1,2%)** non trovate da nessuno
- il BERT recupera solo «Baja» e «California»: è un artefatto di annotazione, non conoscenza
- il rumore del gold **non spiega i divari**: resta marginale anche con più supervisione

> Il tetto del gold è ≈ 0,993: differenze di 1–2 decimi di punto non sono interpretabili.

---

## Perché vince il fine-tuning

<table class="tre"><tr>
<td>
<h3>1 · Convenzioni</h3>
<p>Il gold segue le scelte di chi ha annotato WikiNEuRal: che cosa è MISC, se un titolo include l'articolo, se «isola di» fa parte del luogo.</p>
<p>Il prompt non può codificarle in poche righe.</p>
</td>
<td>
<h3>2 · Coerenza strutturale</h3>
<p>La token classification produce per costruzione una sequenza BIO valida.</p>
<p>Un LLM produce testo libero: entità sovrapposte, testi non trovati, formati da interpretare.</p>
</td>
<td>
<h3>3 · Calibrazione del tipo</h3>
<p>Su PER, LOC e ORG il prompting ha già imparato la distinzione dal pre-training.</p>
<p>Il fine-tuning la raffina perché vede esempi della convenzione locale.</p>
</td>
</tr></table>

> **Quando conviene il prompting**: niente dati annotati, dominio nuovo, entità che cambiano continuamente.

---

## Quanto costa?

| Sistema | Token prompt | Token risposta | Tempo per una run |
|---|---|---|---|
| BERT ft, training | – | – | ~25 min su RTX 4060 |
| BERT ft, inferenza | – | – | ~40 s su CPU (500 frasi), nessuna quota |
| Gemini zero-shot | 226 | 25 | ~40 min (500 frasi, 15 richieste/min) |
| Gemini few-shot | 571 | 25 | ~40 min (500 frasi, 15 richieste/min) |
| Groq zero-shot | 300 | 78 | ~25 min (300 frasi) |
| Groq few-shot | 639 | 77 | ~40 min (300 frasi), oltre la quota di token giornaliera |

**Prompting**: zero addestramento, ma quote, latenza e dipendenza da un servizio esterno.

**Fine-tuning**: costo iniziale, ma inferenza locale, gratuita e riproducibile.

> Il costo vero del fine-tuning in un dominio nuovo sarebbero le **ore di annotazione**.

---

## Limiti

- confronto tra famiglie **non controllato**: architetture, dati, quote e parsing diversi
- `nickprock`: scheda incoerente, dati incerti, possibile sovrapposizione con il test
- **un solo campione few-shot**; robustezza alla formulazione misurata su poche varianti e 300 frasi
- intervalli solo sulla variabilità delle frasi; confronti multipli non corretti
- benchmark con **solo frasi che contengono entità**: precisione ottimistica
- gold silver e incoerente: **tetto F1 ≈ 0,993**
- pre-training su Wikipedia = stessa fonte di WikiNEuRal
- 3 seed, iperparametri fissi, un solo encoder aggiuntivo

---

## Conclusioni

<div class="concl">
<p><b>1 · Il fine-tuning in-domain vince, ma non per «conoscenza».</b> 0,970 contro 0,912 del miglior prompt; metà del divario è MISC, cioè convenzioni di annotazione.</p>
<p><b>2 · Servono pochi dati.</b> 3.000–4.000 frasi per superare il prompting, 44.000 per il plateau: non serve l'intero dataset.</p>
<p><b>3 · Il livello dipende dall'encoder.</b> XLM-RoBERTa resta sopra i prompt ma 1,7 punti sotto il BERT italiano: il paradigma regge, il margine no.</p>
<p><b>4 · La scelta è pratica.</b> Prompting senza dati e su domini nuovi; fine-tuning con convenzioni stabili, formato rigido e inferenza locale.</p>
</div>
