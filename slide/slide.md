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
| **BERT ft WikiNEuRal (3 seed)** | **0,970** ± 0,003 | [0,959; 0,979] |
| `nickprock` | 0,967 | [0,956; 0,978] |
| Gemini few-shot | 0,912 | [0,893; 0,931] |
| Gemini zero-shot | 0,903 | [0,883; 0,923] |
| `osiria` | 0,877 | [0,852; 0,898] |

- vs `nickprock`: **+0,2 punti** [−0,3; +0,8] → **parità statistica**
- vs Gemini: **+5,7** few-shot [+4,0; +7,4] e **+6,6** zero-shot [+4,8; +8,5] → **significativo**
- variabilità tra seed: **0,0025**, un ordine di grandezza sotto i divari misurati

> Lo stesso encoder, addestrato in-domain, arriva alla pari del miglior modello pubblico.

---

## Dove si apre il divario: metà è MISC

<table class="compatta">
<thead><tr><th>Confronto</th><th>F1 esatto</th><th>Senza MISC</th></tr></thead>
<tbody>
<tr><td>vs Gemini zero-shot</td><td>+6,6</td><td><strong>+3,6</strong> [2,2; 5,0]</td></tr>
<tr><td>vs Gemini few-shot</td><td>+5,7</td><td><strong>+3,0</strong> [1,6; 4,4]</td></tr>
<tr><td>vs <code>nickprock</code></td><td>+0,2</td><td>+0,3 [−0,1; 0,9]</td></tr>
</tbody>
</table>

<table class="compatta">
<thead><tr><th>Sistema</th><th>PER</th><th>LOC</th><th>ORG</th><th>MISC</th></tr></thead>
<tbody>
<tr><td>BERT ft (3 seed)</td><td>0,984</td><td><strong>0,980</strong></td><td><strong>0,972</strong></td><td><strong>0,882</strong></td></tr>
<tr><td>Gemini zero-shot</td><td>0,981</td><td>0,927</td><td>0,893</td><td>0,636</td></tr>
<tr><td><code>osiria</code></td><td>0,971</td><td>0,875</td><td>0,753</td><td>0,714</td></tr>
</tbody>
</table>

> Togliendo MISC il divario **si dimezza**: la parte difficile non è conoscenza del mondo, è **convenzione di annotazione**. PER è quasi risolto da tutti; il divario si apre su LOC, ORG e soprattutto MISC, dove gli LLM sovra-predicono (precision ≈ 0,4–0,56).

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

<table class="due"><tr>
<td style="width:62%">
<figure>
<img src="report/figura_curva_apprendimento.png" alt="Curva di apprendimento" style="max-height:400px">
</figure>
</td>
<td style="width:38%">
<table class="kpi verticale">
<tr><td><div class="num">3.000–3.700</div><div class="lab">frasi per superare Gemini zero-shot e few-shot</div></td></tr>
<tr><td><div class="num">44.000</div><div class="lab">frasi per arrivare a 0,2 punti da nickprock</div></td></tr>
<tr><td><div class="num">+0,5</div><div class="lab">punti da 44.000 a 88.400: il plateau è raggiunto</div></td></tr>
</table>
<div class="nota">Curva: media ± ds su 3 seed, scala logaritmica.</div>
</td>
</tr></table>

> **Non serve l'intero dataset**: 500 → 2.000 frasi valgono +30 punti, oltre 44.000 ogni raddoppio rende mezzo punto.

---

## Il vantaggio dipende dall'encoder?

<table class="due"><tr>
<td>
<figure>
<img src="report/figura_encoder.png" alt="Confronto tra encoder">
</figure>
</td>
<td>
<h3>Stesso protocollo, cambia solo il modello</h3>
<ul>
<li>BERT italiano <strong>0,970</strong> · XLM-R <strong>0,952</strong>: <strong>−1,7</strong> punti [+0,6; +3,0]</li>
<li>XLM-R resta <strong>sopra tutti i prompt</strong>: +4,9 zero-shot, +4,0 few-shot</li>
<li>ma è <strong>1,5 punti sotto</strong> <code>nickprock</code> [−2,8; −0,2]</li>
<li>senza MISC il vantaggio su Gemini few-shot scende a <strong>+1,2</strong> [−0,3; +2,8]: non significativo</li>
</ul>
</td>
</tr></table>

> 0,952 è un **limite inferiore**: validazione ancora in crescita e protocollo non ottimizzato. Una parte del vantaggio dipende dall'encoder, non solo dal paradigma.

---

## Cosa sbagliano i sistemi

<table class="due"><tr>
<td style="width:58%">
<figure>
<img src="report/figura_errori.png" alt="Categorie di errore">
</figure>
</td>
<td style="width:42%">
<h3>Chi trova le 1.014 entità del gold</h3>
<ul>
<li>tutti e cinque: <strong>854</strong> (84,2%)</li>
<li>nessuno: <strong>14</strong> (1,4%) → <strong>12</strong> con XLM-R</li>
<li>il BERT recupera solo «Baja» e «California»: artefatto di annotazione, non conoscenza</li>
<li>il rumore del gold <strong>non spiega i divari</strong></li>
</ul>
</td>
</tr></table>

> BERT ft e `nickprock` hanno un profilo quasi sovrapposto; i prompt producono molte più entità «in più». Il tetto del gold è ≈ 0,993: differenze di 1–2 decimi di punto non sono interpretabili.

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

<div class="nota"><b>Costo</b> · 25 min di training su RTX 4060, ~40 s di inferenza su CPU, nessuna quota. In un dominio nuovo la voce vera sarebbero le ore di annotazione.</div>

---

## Limiti

- confronto tra famiglie **non controllato**: architetture, dati, quote e parsing diversi
- `nickprock`: scheda incoerente, dati incerti, possibile sovrapposizione con il test
- **un solo campione few-shot** e una sola formulazione del prompt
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

---

<!-- layout: chiusura -->
<div class="etichetta">Grazie per l'attenzione</div>

<div class="frase">«Non è che il fine-tuning sappia più cose: impara le convenzioni di annotazione che un prompt non può trasmettere in poche righe.»</div>

<div class="domande">Domande?</div>
