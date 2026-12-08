<div class="copertina">
<div class="ateneo">ALMA MATER STUDIORUM &middot; UNIVERSIT&Agrave; DI BOLOGNA</div>
<div class="corso">Corso di Laurea Magistrale in Informatica</div>
<hr>
<div class="titolo">Named Entity Recognition in italiano: prompting di modelli linguistici a confronto con modelli fine-tuned</div>
<div class="sottotitolo">Un confronto controllato su WikiNEuRal: prompting zero-shot e few-shot, fine-tuning di un encoder italiano e curva di apprendimento</div>
<div class="meta">
<p><b>Insegnamento:</b> Natural Language Processing</p>
<p><b>Anno accademico:</b> 2026/2027</p>
<p><b>Studenti:</b> Luigi Botrugno, Simone Samoggia</p>
<p><b>Docente:</b> Prof. Fabio Tamburini</p>
<p><b>Appello:</b> 17 dicembre 2026</p>
</div>
<div class="anno">Relazione di progetto</div>
</div>

[TOC]

# Sommario

Questo lavoro confronta due modi di affrontare il riconoscimento di entità nominate (NER) in italiano sullo stesso benchmark: il prompting di modelli linguistici di grandi dimensioni (LLM) e il fine-tuning di un encoder. Usiamo il test italiano di WikiNEuRal, da cui estraiamo un sottoinsieme casuale di 500 frasi (seed 42), e valutiamo due LLM accessibili con quote gratuite, Gemini 3.1 Flash Lite e gpt-oss-120b (tramite Groq), in configurazione zero-shot e few-shot con otto esempi. Come termine di confronto addestriamo `dbmdz/bert-base-italian-cased` sullo split `train_it` ufficiale (88.400 frasi), con selezione del checkpoint su 2.000 frasi di `val_it` e test mai usato per le scelte di modello; valutiamo inoltre due modelli BERT già fine-tuned scaricati da Hugging Face. La metrica principale è l'F1 a livello di entità con match esatto, accompagnata da intervalli di confidenza bootstrap accoppiati e da tre varianti: senza MISC, a match parziale e sui soli confini.

Il miglior LLM ottiene F1 0,912 (Gemini few-shot); il BERT addestrato da noi arriva a 0,970 (media 0,9695 ± 0,0025 su tre seed), eguaglia statisticamente il miglior modello pubblico (`nickprock`, 0,967) e supera i prompt di 5,7–6,6 punti. Il vantaggio si dimezza quando si rimuove MISC: la parte difficile del compito è fatta di convenzioni di annotazione che il prompt non trasmette. L'analisi degli errori mostra profili quasi identici tra il nostro modello e `nickprock`, e che solo l'1,4% delle entità del gold non è trovata da nessuno dei cinque sistemi. Il progetto comprende inoltre una curva di apprendimento da 500 a 88.400 frasi con tre seed e il confronto con un secondo encoder multilingue (XLM-RoBERTa, 0,952): il vantaggio del paradigma supervisionato resta, ma una parte del margine dipende dall'encoder.

# 1. Introduzione

Il riconoscimento delle entità nominate (Named Entity Recognition, NER) consiste nell'individuare nel testo i nomi propri e nell'assegnarli a un tipo, per esempio persona, luogo o organizzazione. È un compito di etichettatura di sequenze: ogni token riceve un'etichetta e la valutazione avviene a livello di entità, non di token. Lo schema adottato in questo lavoro è il BIO, in cui `B-` apre un'entità, `I-` la continua e `O` indica l'esterno.

Negli ultimi anni il modo di affrontare il NER si è diviso in due famiglie. La prima è il **fine-tuning supervisionato** di un encoder pre-addestrato su un dataset annotato [Devlin et al., 2019]: il modello impara la nozione di entità dai dati e produce direttamente le etichette. La seconda è il **prompting** di un modello linguistico di grandi dimensioni: si descrive il compito in linguaggio naturale, eventualmente si forniscono alcuni esempi (few-shot) [Brown et al., 2020], e si legge la risposta generata. La seconda famiglia promette di risolvere il compito senza dati annotati; la prima richiede annotazioni, ma produce modelli piccoli, veloci ed economici.

Il confronto tra le due famiglie è spesso fatto in modo non controllato: modelli diversi, dati diversi, metriche diverse, nessuna stima dell'incertezza. Questo lavoro prova a renderlo controllato. Tutti i sistemi sono valutati sulle stesse 500 frasi, con la stessa funzione di valutazione, con la stessa procedura di parsing e con intervalli di confidenza calcolati sugli stessi ricampionamenti. Il fine-tuning è addestrato sullo split ufficiale di training del dataset, senza sovrapposizione esatta con il test, e il checkpoint è scelto solo sulla validazione.

La domanda generale è quindi: **su un benchmark italiano fisso, quanto vale l'addestramento supervisionato in-domain rispetto al prompting, e il divario è abbastanza solido da sopravvivere a un'analisi statistica e a un'analisi degli errori?** A questa si aggiungono domande più specifiche sulla quantità di dati necessaria e sulla dipendenza dal singolo encoder.

## 1.1 Domande di ricerca

Il lavoro è organizzato intorno a cinque domande.

1. **RQ1.** Quanto è difficile WikiNEuRal per un modello a prompting zero-shot e few-shot in italiano, e quanto aiutano gli esempi?
2. **RQ2.** Quanto aggiunge il fine-tuning di un encoder italiano addestrato sullo split di training ufficiale, e la differenza è statisticamente significativa?
3. **RQ3.** Il vantaggio del fine-tuning sopravvive se si rimuove `MISC`, il tipo più eterogeneo e più rumoroso?
4. **RQ4.** Come cambia la qualità del fine-tuning al crescere della quantità di dati di addestramento?
5. **RQ5.** I due approcci sbagliano le stesse cose, o hanno profili di errore diversi?

## 1.2 Contributi

I contributi principali sono cinque.

- Un **benchmark controllato** di 500 frasi estratte da `test_it` di WikiNEuRal, con ordine casuale e con la verifica esplicita che nessuna frase compaia in `train_it` o `val_it`.
- La valutazione di **due famiglie di modelli** sulle stesse frasi: prompting zero-shot e few-shot (Gemini 3.1 Flash Lite, Groq gpt-oss-120b) e modelli supervisionati (un BERT italiano fine-tuned da noi, più due modelli pubblici usati come riferimento).
- Un confronto **statisticamente fondato**: intervalli di confidenza bootstrap e ricampionamento accoppiato per frase, invece del solo confronto puntuale degli F1.
- Una **curva di apprendimento** che misura l'F1 al crescere del training set, da 500 a 88.400 frasi, con tre seed per taglia e sottoinsiemi annidati.
- Un'**analisi degli errori** automatica e riproducibile: categorie di errore, confusioni di tipo, entità condivise e non condivise tra sistemi, con una discussione esplicita del rumore dell'annotazione.

La sezione 2 descrive i dati, la 3 i sistemi e il metodo, la 4 le metriche, la 5 i risultati, la 6 l'analisi degli errori, la 7 discute risultati e limiti, la 8 conclude e la 9 descrive la riproducibilità.

# 2. Dati

## 2.1 WikiNEuRal

Usiamo WikiNEuRal [Tedeschi et al., 2021], un corpus multilingue per il NER costruito a partire da Wikipedia con annotazione automatica (silver standard). La versione italiana è distribuita su Hugging Face come `Babelscape/wikineural` ed è divisa in tre split: `train_it` con 88.400 frasi, `val_it` con 11.050 e `test_it` con 11.069. Le entità sono di quattro tipi (PER, LOC, ORG, MISC) con schema BIO a nove etichette: `O`, `B-PER`, `I-PER`, `B-ORG`, `I-ORG`, `B-LOC`, `I-LOC`, `B-MISC`, `I-MISC`. Le frasi sono brevi (in media 28,3 token) e l'88% dei token è fuori da qualsiasi entità, quindi il compito è relativamente sparso. MISC raccoglie tutto ciò che non è persona, luogo o organizzazione: nelle frasi osservate sono titoli di opere, programmi televisivi, missioni spaziali, eventi.

L'annotazione è semi-automatica: le entità sono propagate da risorse esistenti e allineate su Wikipedia. Questa origine ha due conseguenze che vanno tenute presenti in tutta la valutazione. La prima è che il gold contiene **rumore**: confini discussi, tipi ambigui, titoli annotati solo in parte. La seconda è che il test non è un campione "pulito" di lingua generale, ma un campione di frasi enciclopediche con convenzioni di annotazione specifiche. È esattamente questo che rende interessante il confronto con il prompting: una parte del segnale non è conoscenza del mondo, è convenzione del dataset.

## 2.2 Sottoinsiemi usati

Per contenere tempi e quote abbiamo valutato un sottoinsieme casuale di 500 frasi del test (seed 42). L'ordine delle frasi resta casuale, quindi ogni prefisso (per esempio le prime 300) è a sua volta un campione casuale. Groq è stato valutato solo sulle prime 300 frasi per il limite giornaliero di token, e i confronti tra sistemi si fanno sempre sulle stesse frasi.

| Tipo | 500 frasi | prime 300 frasi |
|---|---|---|
| LOC | 452 | 262 |
| PER | 363 | 223 |
| MISC | 120 | 71 |
| ORG | 77 | 53 |
| Totale | 1.012 | 609 |

<p class="didascalia"><b>Tabella 1.</b> Entità per tipo nel sottoinsieme, contate sui tag <code>B-</code>.</p>

`seqeval` conta 1.014 entità (610 sulle prime 300) perché due entità MISC iniziano con un tag `I-` non preceduto da un `B-`, che viene trattato come inizio di una nuova entità. Tutte le frasi del sottoinsieme contengono almeno un'entità, e ORG è poco rappresentata (77 entità): l'F1 per tipo su ORG è quindi rumoroso.

Per sviluppare i prompt e il codice di allineamento abbiamo usato un insieme di sviluppo di 50 frasi dallo split di validazione (seed 7). Gli otto esempi few-shot (due per tipo) vengono dallo split di addestramento (seed 11): frasi di 8–25 token in cui ogni entità inizia con una maiuscola o una cifra. Il filtro è stato introdotto dopo aver visto che un primo esempio estratto aveva un'annotazione palesemente rumorosa (un aggettivo etichettato MISC). Il test è stato usato solo per le esecuzioni finali con prompt congelati. Dichiariamo due eccezioni: abbiamo guardato 10 frasi del test per controllare il formato delle risposte e, dopo averle viste, abbiamo reso il JSON compatto (su una riga) per ridurre i token; il contenuto del prompt non è stato modificato in base ai risultati sul test.

## 2.3 Controlli di validità

Prima di addestrare qualsiasi modello abbiamo verificato che il benchmark non fosse contaminato:

- **0** delle 500 frasi di test compare in `train_it` o in `val_it`;
- **0** frasi sono condivise tra `train_it` e `val_it`;
- **0** duplicati interni a `train_it`.

La verifica è fatta sull'uguaglianza esatta della sequenza di token (`src/controlla_contaminazione.py`). Un controllo più largo, che ignora maiuscole e punteggiatura, trova una sola frase del test (id 722, «Da qui proseguirono fin sotto le mura di Calcedonia .») presente nel training con «Calcedonia» tra virgolette e la stessa annotazione: riguarda un'entità su 1.014 e non rientra nelle prime 300 frasi, quindi il suo effetto sui risultati è trascurabile. Il controllo non può escludere la sovrapposizione "concettuale" tra il pre-training di un encoder (che ha visto Wikipedia italiana) e WikiNEuRal, che è costruito da Wikipedia: è un limite non eliminabile con i dati disponibili e viene discusso nella Sezione 7.

Abbiamo inoltre misurato la lunghezza in subword. Il massimo è 425 subword, il 99° percentile 91 e il 99,9° percentile 132. Con `max_len = 384` viene troncata **una sola frase** su 88.400, quindi il troncamento non è un fattore confondente.

## 2.4 Rumore nel gold

Essendo un corpus silver, il gold non è perfetto. Nel sottoinsieme abbiamo rilevato:

- **2 entità MISC che iniziano con un tag `I-`**, per esempio «Bibbia» e «Guinness» (di «Guinness dei primati»);
- **5 coppie di entità adiacenti dello stesso tipo** (`B-` seguito da `B-`) che una lettura naturale considererebbe un'unica entità: «Lo» e «squalo», «Mondiali» e «2006», «Nord» e «Europa», «Ray-Ban» e «Aviator», «Baja» e «California»;
- **titoli annotati solo con la prima parola** («Lo», «I», «Prima») e confini incoerenti sui prefissi: «isola di Zanzibar» e «fiume Tago» sono annotati senza il prefisso, «castello di Clearwell» e «massacro di Nanchino» con il prefisso;
- **tipi ambigui**: «Regan», «RAM», «Peter Pan» possono ragionevolmente essere annotati in più modi.

Non abbiamo corretto il gold, per mantenere il confronto con altri lavori sullo stesso dataset. Per le cinque coppie, un sistema ideale che restituisse l'unica entità sbaglierebbe cinque predizioni e mancherebbe dieci entità del gold: l'F1 massimo sarebbe circa 0,993 (stima nostra, assumendo che ogni coppia sia davvero un'unica entità). Questo tipo di rumore pesa quindi circa mezzo punto, troppo poco per spiegare i divari tra sistemi, ma abbastanza da rendere non interpretabili differenze di uno o due decimi di punto.

# 3. Sistemi e metodo

## 3.1 Sistemi confrontati

| Sistema | Tipo | Accesso | Configurazioni | Frasi |
|---|---|---|---|---|
| Gemini 3.1 Flash Lite | LLM proprietario | API Google AI Studio, livello gratuito | zero-shot, few-shot | 500 |
| gpt-oss-120b | LLM open-weight | API Groq, livello gratuito, `reasoning_effort` low | zero-shot, few-shot | 300 |
| BERT ft WikiNEuRal (nostro) | BERT italiano fine-tuned (base `dbmdz/bert-base-italian-cased`) | addestrato da noi su `train_it`, inferenza locale | 3 seed (0, 1, 2) | 500 |
| XLM-RoBERTa ft WikiNEuRal (nostro) | encoder multilingue fine-tuned (base `xlm-roberta-base`) | addestrato da noi su `train_it`, stesso protocollo | 2 seed (0, 1) | 500 |
| nickprock/bert-italian-finetuned-ner | BERT italiano fine-tuned | Hugging Face, inferenza su CPU | – | 500 |
| osiria/bert-italian-cased-ner | BERT italiano fine-tuned | Hugging Face, inferenza su CPU | – | 500 |

<p class="didascalia"><b>Tabella 2.</b> I sistemi valutati: due LLM in due configurazioni, due encoder addestrati da noi e due modelli pubblici di riferimento. XLM-RoBERTa serve al confronto tra encoder (Sezione 5.6).</p>

Abbiamo scelto Gemini 3.1 Flash Lite perché, sul livello gratuito, gli altri modelli Flash disponibili erano limitati a 5 richieste al minuto e 20 al giorno, insufficienti per 500 frasi; questo modello ammette 15 richieste al minuto e 500 al giorno. Per Groq il limite stringente è di 200.000 token al giorno (30 richieste al minuto), da cui la scelta di valutarlo su 300 frasi. Tutte le chiamate usano temperatura 0.

## 3.2 Prompt

Il prompt zero-shot (testo completo in appendice) descrive il compito, elenca i quattro tipi con una breve definizione (MISC: altre entità nominate, come opere, programmi, prodotti, eventi, missioni) e chiede come risposta solo un array JSON di oggetti con i campi `text` (testo esatto dell'entità nella frase) e `type`, su una sola riga, oppure `[]` se non ci sono entità. La frase viene fornita come sequenza dei suoi token separati da spazi: questo semplifica l'allineamento, ma il modello vede la punteggiatura già separata dalle parole.

Il prompt few-shot è identico, con in coda gli otto esempi (frase e risposta nello stesso formato JSON). La differenza tra le due configurazioni è quindi solo la presenza degli esempi. Gli esempi sono un solo campione casuale (seed 11): un campione diverso potrebbe dare un effetto diverso, e non abbiamo potuto verificarlo. Entrambi i prompt sono stati **congelati** prima della valutazione sul test: le uniche esecuzioni sul test sono quelle finali.

## 3.3 Dall'output testuale ai tag BIO

Gli LLM restituiscono testo, il gold è annotato per token. Per confrontarli abbiamo scritto un allineatore deterministico, valido per tutti i sistemi, con queste regole:

- la risposta viene letta come JSON, tollerando recinti di codice o testo attorno all'array;
- ogni entità viene cercata nella sequenza dei token della frase, nell'ordine in cui il modello le elenca, alla prima occorrenza non ancora occupata; si prova prima la corrispondenza esatta, poi quella ignorando maiuscole e minuscole;
- l'entità trovata riceve i tag `B-` e `I-` del tipo indicato dal modello;
- le entità non allineabili vengono scartate e contate a parte, in due classi: **sovrapposte** (il testo c'è, ma le posizioni sono già occupate, come in un'entità annidata o una stessa parola elencata con due tipi) e **assenti** (il testo non compare nella frase, perché modificato o inventato).

In nessuna esecuzione abbiamo rilevato JSON non valido. Gli scarti sono meno dell'1,6% delle entità predette in ogni run (al massimo 10 su 647 per Groq zero-shot; per Gemini zero-shot sulle 500 frasi 4 su 1.056, tutte assenti). Poiché le entità scartate non entrano tra le predizioni, questa scelta favorisce leggermente gli LLM; l'effetto è limitato dai numeri bassi. Due esempi di assenti: «Prima guerra mondiale», ricostruita dal modello dalla coordinazione «Prima e Seconda guerra mondiale», e «Partito Ba' th», dove nella frase i token sono «Ba», «'», «th» separati.

## 3.4 Fine-tuning dell'encoder

Il modello supervisionato è `dbmdz/bert-base-italian-cased` [Schweter, 2019], un BERT base pre-addestrato su testo italiano, con una testa di token classification a nove etichette. Il protocollo è il seguente.

- **Dati**: `train_it` completo (88.400 frasi); validazione su 2.000 frasi estratte da `val_it` (seed 123), usate solo per l'early stopping. Il test non viene mai usato per scegliere iperparametri o checkpoint.
- **Tokenizzazione**: word-level con `is_split_into_words=True`, `max_len = 384`. Il primo subword di ogni parola riceve l'etichetta, i subword successivi ricevono `-100` e non contribuiscono alla loss. In questo modo una parola produce una sola predizione e la conversione in BIO è banale.
- **Ottimizzazione**: AdamW [Loshchilov e Hutter, 2019], learning rate 3e-5, weight decay 0,01, schedule lineare con warmup del 10%, gradient clipping a 1,0, batch 32, mixed precision bf16. L'implementazione usa la libreria Transformers [Wolf et al., 2020].
- **Selezione**: 4 epoche, early stopping con patience 2 sull'F1 a livello di entità calcolato sulle 2.000 frasi di validazione. Viene salvato il checkpoint dell'epoca migliore, non l'ultimo.
- **Hardware**: una RTX 4060 Laptop da 8 GB. Una epoca richiede circa 6,3 minuti (circa 240 frasi al secondo), quindi un run completo a 4 epoche dura circa 25 minuti.

La durata è stata fissata con un'ablazione. A 6 epoche la validazione sale 0,939 → 0,946 → 0,949 → 0,952 → 0,954 → 0,955; a 4 epoche sale 0,937 → 0,947 → 0,950 → 0,955. La differenza finale è 0,0001, cioè nulla, mentre il costo è del 50% in più (37 minuti contro 25): adottiamo quindi 4 epoche. Il run a 6 epoche resta come controllo sulla durata dell'addestramento e mostra che, nell'intervallo osservato, non c'è overfitting: il migliore è l'ultimo checkpoint. La saturazione a circa 0,955 è un fatto del dataset, non del numero di epoche.

I seed sono tre (0, 1, 2) per il risultato principale e per ogni punto della curva di apprendimento. Il seed controlla l'inizializzazione della testa, l'ordine dei batch e il dropout; i sottoinsiemi di training sono annidati (stesso `subset_seed`), quindi il punto a 5.000 frasi è un prefisso del punto a 10.000 e le differenze lungo la curva riflettono solo la quantità di dati.

## 3.5 Modelli pubblici di riferimento

Per collocare il risultato in un contesto più ampio abbiamo valutato due modelli fine-tuned disponibili su Hugging Face. Non li abbiamo addestrati noi; servono a due scopi: verificare che la pipeline produca numeri plausibili e mostrare che cosa succede quando lo stesso encoder è addestrato su dati diversi.

**nickprock/bert-italian-finetuned-ner.** La scheda indica addestramento su WikiNEuRal, ma il modello ha 33 etichette a grana fine (PER, LOC, ORG, MISC e dodici tipi aggiuntivi, tra cui ANIM, BIO, EVE, MEDIA, TIME), che non corrispondono ai quattro tipi del dataset; la scheda non è quindi affidabile e i dati di addestramento restano incerti. Per renderlo confrontabile abbiamo ricondotto a MISC ogni tipo diverso da PER, LOC e ORG: è una scelta nostra, da considerare un limite.

**osiria/bert-italian-cased-ner.** Ha etichette senza schema BIO (O, PER, LOC, ORG, MISC). Abbiamo costruito le entità unendo i token consecutivi con lo stesso tipo, il che fonde due entità adiacenti dello stesso tipo. Dalla scheda, è addestrato su WikiNER e su un dataset costruito dagli autori, non su WikiNEuRal: rispetto al test è un confronto «fuori casa».

Per entrambi abbiamo verificato che l'F1 calcolato direttamente sui tag coincide con quello calcolato dalla nostra pipeline (0,967 e 0,877).

# 4. Valutazione

## 4.1 Metriche

Le metriche sono calcolate a livello di entità con `seqeval` [Nakayama, 2018], nella convenzione CoNLL [Tjong Kim Sang e De Meulder, 2003]. Riportiamo:

- **match esatto**: un'entità predetta è corretta se confini e tipo coincidono con quelli del gold (precision, recall e F1 micro);
- **match parziale**: un'entità predetta è corretta se ha lo stesso tipo e almeno un token in comune con un'entità del gold non ancora associata (associazione uno a uno);
- **solo confini**: confini esatti, tipo ignorato;
- **senza MISC**: le entità MISC sono ignorate sia nel gold sia nelle predizioni (nessuna chiamata aggiuntiva ai modelli).

La metrica principale è l'F1 a livello di entità con match esatto,
<span style="white-space:nowrap"><i>F</i><sub>1</sub> = 2<i>PR</i>/(<i>P</i>+<i>R</i>)</span>,
dove <i>P</i> = TP/(TP+FP) e <i>R</i> = TP/(TP+FN) contano le entità, non i token.

La funzione è stata verificata con tre casi di controllo: gold contro gold dà F1 = 1,0; una predizione tutta `O` dà F1 = 0,0; la variante senza MISC su gold contro gold dà F1 = 1,0. Questi test servono a escludere errori di conversione tra indici, tag e JSON, che sono la fonte più comune di numeri sbagliati in pipeline di questo tipo.

Le metriche non sono additive: un errore di tipo è parziale ma non esatto, un errore di confine può essere parziale e non esatto. La loro combinazione dice se un sistema sbaglia soprattutto il tipo, i confini, o entrambi.

## 4.2 Bootstrap accoppiato

Gli intervalli di confidenza al 95% sono ottenuti con il bootstrap [Efron e Tibshirani, 1993]: 2.000 ricampionamenti delle frasi con reinserimento (seed 0). Il ricampionamento è **accoppiato**: gli stessi ricampionamenti sono usati per tutti i sistemi, così da stimare le differenze di F1 tra coppie di sistemi sulle stesse frasi. La variabilità dovuta alla difficoltà delle frasi si cancella nella differenza, e l'intervallo risulta più stretto e più onesto di quello che si otterrebbe trattando i due F1 come indipendenti.

L'intervallo copre però **solo** la variabilità del campione di frasi: non copre la variabilità dei prompt, delle versioni dei modelli LLM o dei seed del fine-tuning. Per questo il risultato principale del fine-tuning è riportato anche come media ± deviazione standard su tre seed, e i confronti tra seed sono tenuti distinti dai confronti tra sistemi.

## 4.3 Confronti multipli

Con sette sistemi si possono fare ventuno confronti a coppie; riportarne molti al 95% senza correzione aumenta la probabilità di almeno un falso positivo. Non applichiamo una correzione formale, ma adottiamo due cautele: (i) i confronti dichiarati come principali sono pochi e pre-specificati (fine-tuning contro i due prompt, contro il modello pubblico più forte e controllo senza MISC); (ii) gli intervalli al limite vengono letti come «nessuna evidenza di differenza» e non come «differenza nulla». La Sezione 7 discute questo punto tra i limiti.

# 5. Risultati

## 5.1 Risultati principali sulle 500 frasi

| Sistema | P | R | F1 (esatto) | F1 senza MISC | F1 parziale | F1 solo confini |
|---|---|---|---|---|---|---|
| BERT ft WikiNEuRal (media 3 seed) | 0,971 | 0,968 | **0,970**&nbsp;[0,959;&nbsp;0,979] | 0,981&nbsp;[0,974;&nbsp;0,988] | 0,978 | 0,980 |
| BERT nickprock | 0,969 | 0,965 | 0,967&nbsp;[0,956;&nbsp;0,978] | 0,978&nbsp;[0,968;&nbsp;0,986] | 0,976 | 0,979 |
| Gemini few-shot | 0,900 | 0,925 | 0,912&nbsp;[0,893;&nbsp;0,931] | 0,951&nbsp;[0,937;&nbsp;0,965] | 0,934 | 0,944 |
| Gemini zero-shot | 0,887 | 0,920 | 0,903&nbsp;[0,883;&nbsp;0,923] | 0,946&nbsp;[0,930;&nbsp;0,960] | 0,925 | 0,936 |
| BERT osiria | 0,857 | 0,897 | 0,877&nbsp;[0,852;&nbsp;0,898] | 0,901&nbsp;[0,879;&nbsp;0,920] | 0,926 | 0,907 |

<p class="didascalia"><b>Tabella 3.</b> Risultati sul benchmark di 500 frasi (match esatto). IC bootstrap al 95% con 2.000 ricampionamenti accoppiati.</p>

Il modello fine-tuned raggiunge **0,970** di F1 (media di tre seed: 0,972, 0,967 e 0,970), contro 0,967 di `nickprock`, 0,912 del few-shot e 0,903 dello zero-shot. La differenza rispetto a `nickprock` è di **+0,2 punti** con intervallo [−0,3; +0,8]: non è significativa, e i due sistemi vanno considerati alla pari. La differenza rispetto ai prompt è invece ampia e significativa: **+6,6 punti** su Gemini zero-shot [+4,8; +8,5] e **+5,7** su few-shot [+4,0; +7,4]. Rispetto a `osiria`, addestrato su dati diversi, il divario è di **+9,3 punti** [+7,3; +11,8].

Il dato interessante non è solo il valore assoluto, ma il fatto che il divario si riduca molto quando si toglie MISC: **+3,6** punti su zero-shot [+2,2; +5,0], **+3,0** su few-shot [+1,6; +4,4] e **+0,3** su `nickprock` [−0,1; +0,9]. Metà del vantaggio del fine-tuning sta quindi nel tipo «altro», dove il prompt non ha una definizione operativa stabile e l'esempio few-shot non basta.

I due modelli pubblici differiscono tra loro di 9,1 punti ([+7,0; +11,5]): il fine-tuning, da solo, non determina il risultato. Conta quali dati e quali convenzioni il modello ha visto. Gemini sta sopra `osiria` di 2,7 punti (zero-shot, [+0,3; +5,2]) e 3,6 (few-shot, [+1,4; +6,0]) con il match esatto, ma con il match parziale `osiria` raggiunge 0,926, alla pari con Gemini zero-shot (0,925); questa differenza non è stata testata con il bootstrap.

I tre seed sulla taglia piena danno 0,9719, 0,9669 e 0,9698, cioè **0,9695 ± 0,0025**: la variabilità di inizializzazione è piccola rispetto ai divari misurati e non ne mette in discussione nessuno. Resta però distinta dall'incertezza sulle frasi: gli intervalli della Tabella 3 coprono il campionamento delle 500 frasi, non la scelta del seed. Per questo la riga del nostro modello riporta la media sui seed e un intervallo bootstrap calcolato sulla media stessa, mentre la deviazione standard tra seed è dichiarata a parte. La variabilità si concentra su MISC (ds 0,011, su 120 entità) e su ORG (ds 0,004); su PER e LOC non supera 0,002. Il tipo «altro» è quindi anche il meno stabile da addestrare, coerente con la sua definizione per esclusione.

## 5.2 Confronto sulle stesse 300 frasi

Sulle prime 300 frasi si possono confrontare tutti i sistemi, compreso Groq.

| Sistema | F1 (esatto) [IC 95%] | F1 parziale | F1 solo confini |
|---|---|---|---|
| BERT ft WikiNEuRal (media 3 seed) | 0,970 [0,956; 0,981] | 0,980 | 0,980 |
| BERT nickprock | 0,969 [0,955; 0,981] | 0,977 | 0,980 |
| Gemini few-shot | 0,903 [0,876; 0,928] | 0,929 | 0,937 |
| Gemini zero-shot | 0,898 [0,871; 0,923] | 0,924 | 0,934 |
| Groq few-shot | 0,886 [0,860; 0,911] | 0,919 | 0,928 |
| BERT osiria | 0,870 [0,835; 0,901] | 0,915 | 0,905 |
| Groq zero-shot | 0,866 [0,838; 0,893] | 0,895 | 0,916 |

<p class="didascalia"><b>Tabella 4.</b> Risultati sulle prime 300 frasi, l'unico sottoinsieme su cui sono disponibili tutti i sistemi. Groq è stato valutato solo qui per i limiti di quota.</p>

Il modello fine-tuned conferma il vantaggio anche su questo sottoinsieme. Rispetto a Groq il divario è di **+10,4** punti su zero-shot [+7,8; +13,0] e **+8,4** su few-shot [+6,1; +10,8]. Groq è il sistema più debole della batteria, ma va notato che è anche quello con i vincoli di quota più stretti e con il formato di output più difficile da parsare.

Tra i due LLM, Gemini supera Groq in zero-shot di 3,2 punti ([+1,3; +5,2]); in few-shot il divario è 1,7 punti ([−0,2; +3,6]), non significativo. Groq in zero-shot è statisticamente indistinguibile da `osiria` (differenza −0,4 punti, [−3,6; +3,0]). Il confronto tra Gemini e Groq non è controllato: i fornitori, le dimensioni e il parametro di ragionamento (impostato a low su Groq) sono diversi.

## 5.3 Effetto degli esempi

Gli esempi migliorano i risultati di Gemini di 0,9 punti sulle 500 frasi (intervallo [+0,2; +1,7]) e di 0,5 sulle prime 300 (intervallo [−0,3; +1,3], non significativo). Per Groq il miglioramento è di 2,0 punti sulle 300 frasi ([+0,8; +3,4]). Sul solo MISC il few-shot aiuta Groq (F1 da 0,515 a 0,581 sulle 300 frasi) e poco Gemini: da 0,636 a 0,654 sulle 500 frasi, mentre sulle prime 300 scende da 0,596 a 0,586. Per Gemini l'effetto su MISC è quindi dentro la variabilità del campione.

Il quadro è coerente con l'ipotesi che gli esempi servano soprattutto al modello più debole, ma i dati non permettono di dirlo con certezza, perché abbiamo usato un solo campione di esempi. Va notato che sul set di sviluppo (50 frasi) Gemini sembrava migliorare di 2,3 punti, mentre sul test il guadagno è molto più piccolo: 50 frasi sono troppo poche per scegliere tra prompt. Questo è un argomento a favore della necessità di uno studio sistematico di robustezza dei prompt (Sezione 5.7).

## 5.4 Risultati per tipo

| Sistema | Frasi | PER | LOC | ORG | MISC |
|---|---|---|---|---|---|
| BERT ft WikiNEuRal (media 3 seed) | 500 | 0,984 | 0,980 | 0,972 | 0,882 |
| BERT nickprock | 500 | 0,985 | 0,976 | 0,955 | 0,889 |
| Gemini zero-shot | 500 | 0,981 | 0,927 | 0,893 | 0,636 |
| Gemini few-shot | 500 | 0,981 | 0,938 | 0,893 | 0,654 |
| BERT osiria | 500 | 0,971 | 0,875 | 0,753 | 0,714 |
| Groq zero-shot | 300 | 0,962 | 0,906 | 0,840 | 0,515 |
| Groq few-shot | 300 | 0,971 | 0,909 | 0,870 | 0,581 |

<p class="didascalia"><b>Tabella 5.</b> F1 per tipo (match esatto). Gemini e i modelli supervisionati sono valutati sulle 500 frasi, Groq sulle prime 300.</p>

PER è quasi risolto da tutti i sistemi (F1 tra 0,96 e 0,99). Il divario tra fine-tuning e prompting si apre su LOC (0,980 contro 0,927), su ORG (0,972 contro 0,893) e soprattutto su MISC (0,882 contro 0,636). Il fine-tuning non «sa più cose» sul mondo: ha imparato le **convenzioni di annotazione** del dataset, che sono la parte che un prompt non può trasmettere in poche righe.

La differenza sta in MISC: tra gli LLM la precision su MISC è circa 0,44–0,60 (0,559 per Gemini zero-shot sulle 500 frasi, con recall 0,738), cioè gli LLM assegnano MISC molto più spesso del gold. `osiria` ha su ORG recall 0,909 ma precision 0,642: anche un modello supervisionato, se addestrato su convenzioni diverse, sbaglia il tipo nello stesso modo.

La media per tipo nasconde una variabilità diversa: su PER, LOC e ORG i tre seed variano di 0,002–0,004, su MISC di 0,011. Su MISC il divario rispetto a Gemini (circa 25 punti) resta comunque di un ordine di grandezza superiore alla variabilità tra seed.

## 5.5 Curva di apprendimento

La curva misura l'F1 sul benchmark al crescere delle frasi di training, da 500 a 88.400, con tre seed per taglia e sottoinsiemi annidati (subset_seed 0). Lo scopo è rispondere a due domande: quante frasi annotate servono per raggiungere i sistemi a prompting, e dove la curva si satura.

Le taglie sono 500, 1.000, 2.000, 5.000, 10.000, 20.000, 44.000 e 88.400 frasi. Per ogni taglia addestriamo tre seed con lo stesso protocollo della Sezione 3.4 (4 epoche, early stopping patience 2 su 2.000 frasi di validazione), selezioniamo il checkpoint sulla validazione e valutiamo sul test 500. La validazione non viene mai usata per scegliere la taglia, solo per fermare l'addestramento: la curva è quindi una misura onesta di quanto il modello generalizza. Riportiamo media e deviazione standard tra seed, e confrontiamo la curva con tre linee orizzontali: Gemini zero-shot (0,903), Gemini few-shot (0,912) e `nickprock` (0,967).

<figure>
<img src="figura_curva_apprendimento.png" alt="Curva di apprendimento">
<figcaption><b>Figura 1.</b> F1 sul benchmark di 500 frasi in funzione del numero di frasi di training (scala logaritmica), media ± deviazione standard su tre seed. Le linee orizzontali sono i riferimenti: Gemini zero-shot, Gemini few-shot e nickprock.</figcaption>
</figure>

**Risultati.** La griglia completa comprende 23 run (le otto taglie × tre seed, meno il run a 88.400 del seed 0 già eseguito) e ha richiesto circa 2,5 ore di GPU, più della metà nelle due taglie finali. La Tabella 6 riporta media e deviazione standard tra seed.

| n_train | F1 val (media ± ds) | F1 test (media ± ds) | epoca migliore | tempo/run |
|---|---|---|---|---|
| 500 | 0,5543 ± 0,0109 | 0,5854 ± 0,0161 | 4 | ~1 min |
| 1.000 | 0,7808 ± 0,0203 | 0,7969 ± 0,0071 | 4 | ~1,5 min |
| 2.000 | 0,8834 ± 0,0064 | 0,8861 ± 0,0003 | 4 | ~1,5 min |
| 5.000 | 0,9191 ± 0,0021 | 0,9249 ± 0,0018 | 4 | ~2 min |
| 10.000 | 0,9285 ± 0,0004 | 0,9444 ± 0,0039 | 4 | ~3 min |
| 20.000 | 0,9392 ± 0,0021 | 0,9538 ± 0,0031 | 4 | ~6 min |
| 44.000 | 0,9485 ± 0,0024 | 0,9646 ± 0,0045 | 3–4 | ~12 min |
| 88.400 | 0,9546 ± 0,0015 | 0,9695 ± 0,0025 | 4 | ~24 min |

<p class="didascalia"><b>Tabella 6.</b> Curva di apprendimento: F1 su validazione (2.000 frasi) e test (500 frasi) per taglia di training, media ± deviazione standard su tre seed. La colonna «epoca migliore» riporta l'epoca scelta dall'early stopping (3 per il seed 0 a 44.000, 4 in tutti gli altri run).</p>

La curva ha la forma attesa, con tre regimi ben distinti.

**Il primo tratto è verticale.** Da 500 a 2.000 frasi l'F1 passa da 0,585 a 0,886, cioè +30 punti in tre raddoppi. A 500 frasi il modello ha visto in media poco più di un'entità per frase e la deviazione standard è massima (0,016): i tre seed danno 0,588, 0,568 e 0,600, quindi la scelta del seed pesa più di quanto peserà in tutto il resto della curva. A 2.000 frasi i tre seed danno 0,8859, 0,8862 e 0,8864: la deviazione standard crolla a 0,0003, ma è una coincidenza, non una legge. Con tre seed la stima della variabilità è essa stessa rumorosa, e il valore va letto come «a 2.000 frasi la variabilità è già piccola», non come «è nulla».

**Il secondo tratto è quello che risponde alla domanda pratica.** Gemini zero-shot (0,903) viene superato tra 2.000 e 5.000 frasi, a circa 3.000; Gemini few-shot (0,912) a circa 3.700. Arrotondando, **bastano 3.000–4.000 frasi annotate per superare il prompting**, cioè il 3–4% del training set ufficiale. A 5.000 frasi l'F1 è 0,925 e a 10.000 è 0,944: il prompting è già stato superato di 2–3 punti.

**Il terzo tratto è la corsa verso `nickprock`.** A 20.000 frasi l'F1 è 0,954, ancora 1,3 punti sotto il modello pubblico; a 44.000 è 0,9646, a 0,2 punti e dentro l'incertezza tra seed; a 88.400 è 0,9695. L'incrocio nominale con `nickprock` cade intorno a 60.000 frasi, ma la differenza a 44.000 è già compatibile con la parità. Da 20.000 a 44.000 la curva guadagna 1,1 punti, da 44.000 a 88.400 solo 0,5: **il plateau è a circa 0,965–0,970 e si raggiunge con metà del dataset**. Raddoppiare i dati da 44.000 a 88.400 costa il doppio del tempo per run (24 minuti contro 12) per mezzo punto di F1.

La distanza tra validazione e test è sistematica e vale 1,5–3 punti, sempre a favore del test. Non è un errore: il benchmark contiene solo frasi con almeno un'entità, mentre la validazione è un campione senza filtro e quindi include frasi facili senza entità. È la ragione per cui tutte le decisioni di modello sono prese sulla validazione e il test serve solo a misurare: se avessimo selezionato sul test, l'F1 riportato sarebbe ottimistico della stessa quantità.

Un limite della curva va dichiarato: gli iperparametri sono fissi per tutte le taglie. È la scelta corretta per confrontare le taglie, perché cambiare learning rate o numero di epoche per taglia renderebbe la curva una collezione di modelli diversi; ma penalizza le taglie piccole, che con un learning rate più alto o più epoche potrebbero fare meglio. La curva va quindi letta come un limite inferiore della qualità ottenibile con n frasi, non come la qualità ottimale per ogni n.

## 5.6 Confronto tra encoder (XLM-RoBERTa)

Il confronto tra famiglie di modelli è confuso dal fatto che i due approcci usano modelli diversi. Per separare l'effetto del **paradigma** da quello del **singolo encoder**, ripetiamo il fine-tuning con **XLM-RoBERTa** (`xlm-roberta-base`) [Conneau et al., 2020], un modello multilingue con architettura RoBERTa e tokenizer SentencePiece. L'esperimento non cambia dati, iperparametri, seed né protocollo di valutazione: cambia solo il modello di partenza.

L'ipotesi da testare è che il vantaggio del fine-tuning non dipenda da `dbmdz/bert-base-italian-cased`. Se XLM-RoBERTa ottiene un F1 simile, il risultato è robusto al modello; se ottiene molto meno, il confronto con il prompting va letto come il confronto tra una specifica pipeline e i LLM, non tra due paradigmi. Il tokenizer diverso (prefissi `▁`, subword più granulari, assenza di `token_type_ids`) richiede di verificare l'allineamento parola-subword prima di addestrare: il nostro `addestra_ft.py` gestisce già l'assenza di `token_type_ids` nel collatore.

**Risultati.** Due run (seed 0 e 1) sulla taglia piena, con lo stesso protocollo. La Tabella 7 riporta le metriche.

| Sistema | P | R | F1 esatto | F1 senza MISC | F1 parziale | F1 solo confini |
|---|---|---|---|---|---|---|
| BERT ft (media 3 seed) | 0,971 | 0,968 | **0,970&nbsp;±&nbsp;0,0025** | 0,981 | 0,978 | 0,980 |
| XLM-RoBERTa (seed 0) | 0,955 | 0,959 | 0,957 | 0,967 | 0,970 | 0,974 |
| XLM-RoBERTa (seed 1) | 0,942 | 0,955 | 0,948 | 0,961 | 0,966 | 0,966 |
| XLM-RoBERTa (media ± ds) | 0,948&nbsp;±&nbsp;0,009 | 0,957&nbsp;±&nbsp;0,003 | **0,952&nbsp;±&nbsp;0,006** | 0,964&nbsp;±&nbsp;0,005 | 0,968&nbsp;±&nbsp;0,003 | 0,970&nbsp;±&nbsp;0,006 |

<p class="didascalia"><b>Tabella 7.</b> Confronto tra encoder: <code>dbmdz/bert-base-italian-cased</code> (3 seed) e <code>xlm-roberta-base</code> (2 seed), stessa procedura e stessi dati.</p>

<figure>
<img src="figura_encoder.png" alt="Confronto encoder">
<figcaption><b>Figura 2.</b> F1 esatto sul benchmark di 500 frasi per i due encoder. I punti sono i singoli seed, le barre la media ± deviazione standard; la linea tratteggiata è <code>nickprock</code> (0,967). Asse verticale troncato a 0,93.</figcaption>
</figure>

XLM-RoBERTa ottiene **0,9524 ± 0,0061**, cioè **1,7 punti sotto** il BERT italiano (differenza +1,7 a favore del BERT, intervallo [+0,6; +3,0]) e **1,5 punti sotto** `nickprock` [−2,8; −0,2]. Resta però sopra tutti i sistemi a prompting: **+4,9** su Gemini zero-shot [+2,9; +7,0], **+4,0** su few-shot [+2,0; +5,9] e **+7,6** su `osiria` [+5,5; +10,0].

Il risultato falsifica in parte l'ipotesi di partenza, e va detto con chiarezza: **il vantaggio del fine-tuning non è interamente un effetto del paradigma, una parte dipende dall'encoder**. Il paradigma supervisionato resta superiore al prompting anche con XLM-RoBERTa, ma il margine si riduce, e senza MISC il vantaggio su Gemini few-shot scende a +1,2 punti [−0,3; +2,8], non significativo. Il confronto principale va quindi letto come il confronto tra **due pipeline** (un BERT italiano addestrato in-domain contro LLM guidati da prompt), non come una misura pura di «supervisionato contro prompting».

Perché XLM-RoBERTa vada peggio non è separabile con i dati disponibili, ma tre ipotesi sono plausibili. (i) Il pre-training multilingue distribuisce la capacità su un centinaio di lingue, mentre `dbmdz` è addestrato solo su italiano. (ii) Il tokenizer SentencePiece con 250.000 unità segmenta diversamente le parole italiane e cambia la granularità delle rappresentazioni. (iii) Il protocollo è stato tenuto identico per isolare il modello, ma XLM-RoBERTa ha 278M parametri contro 110M e potrebbe richiedere un learning rate o un numero di epoche diverso: la validazione è ancora al massimo all'ultima epoca (0,9498 e 0,9503), quindi non c'è saturazione e l'addestramento non è stato ottimizzato per questo modello. La scelta di non ottimizzarlo è corretta per il confronto, ma rende 0,952 un **limite inferiore** della qualità ottenibile con XLM-RoBERTa.

Il divario per tipo si concentra su ORG (0,918 contro 0,972) e LOC (0,963 contro 0,980); su PER (0,976 contro 0,984) e MISC (0,868 contro 0,882) è inferiore al punto e mezzo. Con 77 entità ORG per seed, però, la differenza per tipo è rumorosa e va letta come indizio.

Un dettaglio tecnico che vale la pena dichiarare: XLM-RoBERTa non entra negli 8 GB della GPU con batch 32, quindi è stato addestrato con micro-batch 8 e accumulo del gradiente su 4 passi. Il batch effettivo resta 32 e lo schedule (learning rate, warmup, epoche) è identico a quello del BERT; cambia solo il modo in cui la memoria viene usata, non l'ottimizzazione.

## 5.7 Robustezza dei prompt

Tutti i risultati di prompting delle sezioni precedenti si riferiscono a un solo prompt per configurazione, scritto da noi e congelato prima del test, e a un solo campione di esempi. Una parte del divario dal fine-tuning potrebbe quindi dipendere da una formulazione sfortunata. Per misurarlo valutiamo alcune varianti sulle prime 300 frasi del benchmark, con gli stessi modelli, la stessa temperatura (0), gli stessi otto esempi e la stessa procedura di allineamento e valutazione:

- tre **parafrasi** del prompt zero-shot: definizioni più estese e ordine dei tipi diverso (parafrasi 1), stile istruzionale con esempi dentro la definizione dei tipi (parafrasi 2), prompt minimo (parafrasi 3);
- il **formato di output**: JSON indentato su più righe al posto dell'array compatto, in zero-shot e in few-shot;
- l'**ordine degli esempi**: gli stessi otto esempi mescolati (seed 999) al posto dell'ordine originale, che li presenta due per tipo nell'ordine PER, LOC, ORG, MISC;
- una **ripetizione** identica del prompt few-shot originale, per stimare quanto cambia il risultato tra due esecuzioni dello stesso prompt a temperatura 0.

I testi sono in `src/prompt_variants.json` e `src/prompts.py`; il riepilogo si ricalcola con `src/riassumi_varianti.py`.

Per ogni configurazione misuriamo la **dispersione tra formulazioni**, cioè la differenza tra l'F1 più alto e il più basso, e la confrontiamo con due riferimenti calcolati sulle stesse 300 frasi: la deviazione standard tra i tre seed del BERT fine-tuned (0,974, 0,964 e 0,972, quindi circa 0,005) e il divario tra il BERT (media 0,970) e il miglior prompt (Gemini few-shot, 0,903), cioè 0,067. Se la dispersione resta sotto 0,01 la formulazione non spiega il divario; tra 0,01 e 0,03 una parte del divario dipende dal prompt e va dichiarata; oltre 0,05 il confronto principale va ridimensionato. Ogni variante è inoltre confrontata con il prompt base della stessa configurazione con il bootstrap accoppiato della Sezione 4.2.

| Variante | Gemini zero-shot | Gemini few-shot | Groq zero-shot | Groq few-shot |
|---|---|---|---|---|
| Base (originale) | 0,898 | 0,903 | 0,866 | 0,886 |
| Parafrasi 1 | 0,885 | – | 0,872 | – |
| Parafrasi 2 | 0,900 | – | 0,883 | – |
| Parafrasi 3 | – | – | 0,844 | – |
| Ordine esempi 1 (ripetizione del base) | – | – | – | – |
| Ordine esempi 2 | – | – | – | – |
| Formato pretty | – | – | 0,875 | – |

<p class="didascalia"><b>Tabella 8.</b> F1 esatto per variante di prompt sulle prime 300 frasi. La riga «Base» riporta i valori della Tabella 4. «–»: variante non prevista o non eseguita per i limiti di quota. La ripetizione del base usa lo stesso prompt few-shot e misura la variabilità tra due esecuzioni.</p>

Con Groq zero-shot le cinque formulazioni (prompt base, tre parafrasi, JSON indentato) vanno da 0,844 a 0,883: la dispersione è 0,039, otto volte la variabilità tra seed del BERT e più della metà del divario dal fine-tuning. Supera quindi la fascia da dichiarare, ma resta sotto la soglia di 0,05 oltre la quale il confronto andrebbe ridimensionato. Le differenze dimostrabili dal prompt base sono due e vanno in versi opposti: la parafrasi 2 guadagna 1,7 punti (intervallo [+0,2; +3,4]), il prompt minimo della parafrasi 3 ne perde 2,2 ([−3,8; −0,7]); la parafrasi 1 (+0,6 [−0,5; +1,6]) e il JSON indentato (+0,9 [−0,4; +2,3]) restano entro il margine di incertezza. Con Gemini zero-shot, sulle tre formulazioni finora complete, la dispersione è 0,015: la parafrasi 1 perde 1,4 punti ([−2,4; −0,4]) e la parafrasi 2 è pari al prompt base (+0,1 [−0,9; +1,2]). La dispersione misura soprattutto quanto si perde con un prompt più povero o meno preciso. Per il divario conta invece quanto si guadagna con uno migliore, e il guadagno massimo è di 1,7 punti con Groq e nullo con Gemini: la formulazione migliore resta a 7 punti dal BERT con Gemini (0,900) e a quasi 9 con Groq (0,883). Il prompt conta, più di quanto mostrerebbe l'intervallo di una singola run, ma nessuna formulazione si avvicina al fine-tuning. **[DA COMPLETARE quando finiscono la parafrasi 3 di Gemini e la ripetizione: dispersione finale di Gemini ed esito della ripetizione.]**

Le formulazioni non cambiano solo il modello, ma anche ciò che l'allineatore riesce a recuperare. Le parafrasi 1 e 3 non chiedono di riportare il testo «esatto come compare nella frase»: con Groq le entità scartate perché assenti dalla frase passano da 2 a 11 con la parafrasi 1 e a 18 con il prompt minimo, su 650–690 predette (6 con la parafrasi 2, 4 con il JSON indentato), mentre quelle scartate perché sovrapposte restano tra 7 e 10 in tutte le varianti. Con Gemini l'effetto è più piccolo: le assenti passano da 3 a 6 con la parafrasi 1 e a 4 con la parafrasi 2. Una parte delle differenze tra varianti è quindi un effetto della conversione dell'output in tag, non della capacità del modello di riconoscere le entità.

L'esperimento ha limiti precisi. Le varianti sono state scritte da noi, come il prompt originale, e non coprono lo spazio delle formulazioni possibili; cambia l'ordine degli esempi ma non la loro scelta, quindi resta un solo campione di esempi. La robustezza è misurata soprattutto sullo zero-shot: le parafrasi riguardano solo quel prompt, e per il few-shot le varianti eseguite sono poche. Le 300 frasi danno intervalli di confidenza larghi, entro cui differenze inferiori al punto non sono distinguibili; ogni variante è eseguita una sola volta, salvo la ripetizione del base, e non tutte le combinazioni sono state eseguite per i limiti di quota. Infine, le varianti sono state eseguite a dicembre e le run base a inizio ottobre: un aggiornamento del modello dal lato del fornitore si confonderebbe con l'effetto della formulazione, ed è un'altra ragione per cui la ripetizione del base è inclusa.

## 5.8 Costi

| Sistema | Token di prompt | Token di risposta | Tempo per una run |
|---|---|---|---|
| BERT ft (training) | – | – | ~25 min su RTX 4060 |
| BERT ft (inferenza) | – | – | ~40 s su CPU per 500 frasi, nessuna quota |
| Gemini zero-shot | 226 | 25 | ~40 min per 500 frasi (15 richieste al minuto) |
| Gemini few-shot | 571 | 25 | ~40 min per 500 frasi (15 richieste al minuto) |
| Groq zero-shot | 300 | 78 | ~25 min per 300 frasi |
| Groq few-shot | 639 | 77 | ~40 min per 300 frasi (pausa di 7 s), ma ~215.000 token: più della quota giornaliera |

<p class="didascalia"><b>Tabella 9.</b> Costi indicativi. Il fine-tuning ha un costo iniziale ma l'inferenza è locale, gratuita e riproducibile; il prompting ha costo zero di addestramento ma dipende da quote e da un servizio esterno.</p>

Per Gemini il few-shot più che raddoppia i token del prompt per un guadagno inferiore a un punto. Per Groq i token di risposta sono più del triplo, probabilmente perché includono il ragionamento del modello (non l'abbiamo verificato). I modelli BERT elaborano le 500 frasi in circa 40 secondi su CPU, senza quote né costi; con il livello gratuito una run di Gemini richiede invece circa 40 minuti per il limite di richieste al minuto, e una run few-shot di Groq supera da sola la quota giornaliera di token. Il confronto economico va però letto con attenzione: il costo del fine-tuning include le ore di annotazione, che nel nostro caso sono gratuite perché il dataset esiste già; in un dominio nuovo sarebbero la voce principale.

# 6. Analisi degli errori

## 6.1 Categorie di errore

Ogni entità predetta (dopo l'allineamento) viene confrontata con il gold e classificata come: corretta; in più (nessuna entità del gold si sovrappone); tipo sbagliato (stessi confini, tipo diverso); confini sbagliati (stesso tipo, confini diversi ma sovrapposti); confini e tipo sbagliati. Le entità del gold senza alcuna predizione sovrapposta sono contate come mancanti. Abbiamo applicato l'analisi a Gemini (zero-shot e few-shot, 500 frasi), a Groq zero-shot (300 frasi) e ai tre modelli supervisionati (500 frasi).

| Categoria | BERT ft (500) | nickprock (500) | Gemini zero (500) | Gemini few (500) | Groq zero (300) | osiria (500) |
|---|---|---|---|---|---|---|
| Predizioni corrette | 984 | 979 | 933 | 938 | 540 | 910 |
| Tipo sbagliato (stessi confini) | 9 | 12 | 34 | 32 | 31 | 31 |
| Confini sbagliati (stesso tipo) | 8 | 9 | 23 | 22 | 18 | 51 |
| Confini e tipo sbagliati | 3 | 3 | 7 | 7 | 8 | 10 |
| In più (nessuna entità gold sovrapposta) | 7 | 7 | 55 | 43 | 40 | 60 |
| Entità gold mancanti | 6 | 6 | 10 | 8 | 9 | 6 |

<p class="didascalia"><b>Tabella 10.</b> Categorie di errore. Per Gemini e Groq sono escluse le entità scartate dall'allineamento (4 per Gemini zero-shot, 2 per Gemini few-shot, 10 per Groq).</p>

<figure>
<img src="figura_errori.png" alt="Categorie di errore per sistema">
<figcaption><b>Figura 3.</b> Composizione percentuale delle voci classificate per sistema. La parte verde è la quota di entità corrette; le altre componenti sono le categorie di errore. I sistemi a prompting producono molte più entità «in più» e molti più errori di tipo; il nostro modello e <code>nickprock</code> hanno un profilo quasi identico, mentre <code>osiria</code> si avvicina ai sistemi a prompting per numero di entità in più.</figcaption>
</figure>

Il profilo del nostro modello è quasi sovrapposto a quello di `nickprock`: stesse quantità, stesse categorie. È un indizio forte del fatto che i due modelli hanno appreso le stesse convenzioni del gold. Gli errori residui sono pochi e concentrati in casi ambigui: «Regan» e «RAM» annotati come MISC ma predetti come PER o ORG, «Sky» come ORG invece di MISC, e alcuni confini discutibili («Port-Cros ?» con il punto interrogativo incluso, «Maine e Loira» invece di «Maine»).

Le confusioni di tipo più frequenti sono: per Gemini zero-shot LOC predetto come MISC (13 casi), LOC come ORG (8), MISC come ORG (5) e PER come MISC (3); per Gemini few-shot LOC come MISC (11), MISC come ORG (7) e LOC come ORG (6); per Groq LOC come MISC (13), LOC come ORG (4), MISC come PER (3) e MISC come ORG (3); per `osiria` LOC come MISC (9) e ORG come MISC (5); per `nickprock` i casi sono pochi (12 in tutto), con MISC confuso con ORG (3) e con PER (2). Tranne che per `nickprock`, l'errore di tipo più frequente è un luogo del gold predetto come MISC.

Per Gemini il few-shot riduce soprattutto le entità in più (da 55 a 43) e, in misura minore, quelle mancanti (da 10 a 8) e gli errori di tipo (da 34 a 32), con 5 predizioni corrette in più (da 933 a 938). La confusione LOC verso MISC scende da 13 a 11 casi e LOC verso ORG da 8 a 6, ma MISC verso ORG sale da 5 a 7. È coerente con un effetto limitato degli esempi, che scoraggiano una parte delle entità non richieste senza correggere le differenze di convenzione. Non abbiamo testato queste differenze con il bootstrap.

La tabella si riferisce al seed 0; i seed 1 e 2 hanno lo stesso profilo con piccole oscillazioni: corrette 980–984, tipo sbagliato 9–13, confini sbagliati 8–10, confini e tipo 2–3, entità in più 6–7, entità mancanti 6–8. La differenza di cinque entità corrette tra il seed 0 (984) e i seed 1 e 2 (980) è dello stesso ordine della differenza tra seed e `nickprock`, e conferma che il confronto tra i due modelli va letto come una parità. I profili qualitativi (quasi nessuna entità in più, pochi errori di tipo e di confine) sono identici nei tre seed.

## 6.2 Errori degli LLM

Gli errori degli LLM che abbiamo osservato (Gemini e Groq sul test, Gemini sul set di sviluppo) si raggruppano in tre famiglie.

**Troppi MISC su parole comuni.** Nei casi «in più» compaiono parole come «visigota», «settimana santa», «clinamen», «anagrafe pubblica degli eletti», «Coniche», e «papa» etichettato PER. Sono in gran parte nomi comuni o aggettivi: errori plausibili del modello, che spiegano la bassa precision su MISC (Sezione 5.4). Non possiamo escludere che alcune siano entità legittime non annotate dal gold, perché non abbiamo classificato a mano questi casi.

**Convenzioni di confine e titoli.** Il gold include talvolta il prefisso e talvolta no. Il modello restituisce «Clearwell» dove il gold ha «castello di Clearwell», «Nanchino» (LOC) dove il gold ha «massacro di Nanchino» (MISC), «Nicomedia» dove il gold ha «Antimo di Nicomedia» (PER), «Beata Vergine Maria» (PER) dove il gold ha «Natività della Beata Vergine Maria» (MISC). Sui titoli, il modello restituisce per intero «Lo squalo ( Jaws )» mentre il gold annota solo «Lo»: qui la risposta del modello è più sensata dell'annotazione.

Con Gemini compare un caso sistematico sui nomi di eventi: il gold include l'anno nel nome («Gran Premio di Spagna 1951», «Campionato europeo di Formula 2 1981») mentre il modello lo esclude, e include parole generiche che il modello omette («lago di Ocrida», «battaglia di Fort Pillow»). Le differenze di convenzione compaiono quindi in entrambi gli LLM e non sono corrette dagli esempi nel prompt: gli errori di confine di Gemini passano solo da 23 a 22 con il few-shot.

**Ambiguità di tipo.** «Peter Pan» come personaggio di un videogioco (PER nel modello, MISC nel gold), «Aeroporto Internazionale Julius Nyerere» (ORG contro LOC), «Hollywood Walk of Fame» (MISC contro LOC), «Lincestide» (MISC contro LOC), «Regan» (PER contro MISC), e i nomi di popoli antichi «Olcadi» e «Carpetani» (MISC nel modello, LOC nel gold).

Nel set di sviluppo con Gemini zero-shot abbiamo osservato anche casi legati ai limiti dello schema BIO: un titolo che contiene il nome di una persona (il modello elenca sia il titolo sia la persona, ma lo schema BIO non rappresenta entità annidate e la seconda viene scartata come sovrapposta), una parola elencata con due tipi diversi («Elisa» come persona e come titolo di un album) e un nome di strada lungo, «Strada statale 275 di Santa Maria di Leuca», spezzato dal modello in due entità.

## 6.3 Errori dei modelli fine-tuned

Il nostro modello sbaglia poco, e parte degli errori sono artefatti della classificazione per token: «Port-Cros ?» e «Maine e» (il tag di luogo si estende a una punteggiatura e a una congiunzione), «Ray-Ban Aviator» contro il gold «Ray-Ban». Un LLM non commette errori di questo tipo: i suoi sono semantici (tipo sbagliato o entità non richieste). In alcuni casi il modello è **più completo del gold**: per «Lo squalo (Jaws)» predice l'intero titolo mentre il gold annota solo «Lo»; per «Crist di Cynewulf» predice l'intera espressione mentre il gold annota solo «Crist». Questi casi vengono contati come errori di confine, ma sono probabilmente errori del gold.

`nickprock` ha un profilo quasi identico: 979 corrette, 12 errori di tipo, 9 di confine, 7 entità in più. La differenza con il nostro modello (980–984 corrette nei tre seed) è di una-cinque entità su 1.014, compatibile con la parità statistica misurata con il bootstrap. È un indizio che il vantaggio del fine-tuning non dipende da una particolare ricetta di addestramento, ma dal fatto di aver visto dati con le stesse convenzioni.

`osiria` produce 60 entità in più (tra queste nomi comuni come «partito», «repubblica», «elezioni», etichettati ORG o MISC) e 51 errori di confine: «isola di Zanzibar» e «fiume Tago» dove il gold ha solo il nome, ma anche entità troncate («National Guard of the» invece di «National Guard of the United States», «Il gabinetto del dottor» invece di «Il gabinetto del dottor Caligari»). Ipotizziamo che dipenda da convenzioni di annotazione diverse nei suoi dati di addestramento, ma non abbiamo visto quei dati; il fatto che con il match parziale `osiria` arrivi a 0,926 (contro 0,877 con il match esatto) è coerente con questa ipotesi.

## 6.4 Errori condivisi e rumore del gold

Per capire quanta parte dei disaccordi dipende dal gold, abbiamo contato, sulle 500 frasi, quante entità del gold sono trovate (match esatto) da ciascuno dei cinque sistemi disponibili sulle 500 frasi (il nostro BERT, Gemini zero-shot e few-shot, `nickprock`, `osiria`).

| Trovate da | Entità | % |
|---|---|---|
| tutti e 5 i sistemi | 854 | 84,2% |
| 4 sistemi | 73 | 7,2% |
| 3 sistemi | 42 | 4,1% |
| 2 sistemi | 25 | 2,5% |
| 1 sistema | 6 | 0,6% |
| nessun sistema | 14 | 1,4% |

<p class="didascalia"><b>Tabella 11.</b> Distribuzione delle 1.014 entità gold per numero di sistemi che le riconoscono (match esatto).</p>

Il dato importante è che il modello supervisionato recupera **due** delle sedici entità che i quattro sistemi precedenti non trovavano: «Baja» e «California» (ID 9038), che il gold separa in due LOC adiacenti. È l'unico caso in cui il BERT trova qualcosa che nessun altro trova, e non è un recupero di conoscenza: è la lettura corretta di un artefatto di annotazione. Le 14 entità che restano non trovate da nessuno sono «Regan», «Lo», «squalo», «I», «RAM», «Maine», «Slávičie», «Crist», «Brasile», «Ray-Ban», «Aviator», «Sarmati», «Iazigi» e «Mitridate»: casi ambigui o errori del gold. Sei di esse appartengono a coppie di entità adiacenti («Lo»/«squalo», «Ray-Ban»/«Aviator», «Sarmati»/«Iazigi») che i sistemi tendono a restituire come un'unica entità. Aggiungendo XLM-RoBERTa come sesto sistema le entità non trovate da nessuno scendono a **12 su 1.014 (1,2%)**: le due recuperate sono «Maine» e «Slávičie», due casi di confine che nessun altro sistema restituisce esattamente. Il quadro non cambia: la parte di rumore recuperabile con più supervisione resta marginale, e le entità trovate da tutti scendono dall'84,2% all'83,5% solo perché il sesto sistema è un vincolo in più.

Questo ridimensiona l'ipotesi che il rumore del gold sia la spiegazione principale degli errori dei sistemi a prompting: una parte del rumore non è recuperabile nemmeno da un modello addestrato sugli stessi dati. Il valore 1,4% (1,2% con sei sistemi) è un limite inferiore e un indizio, non una stima del rumore: un'entità annotata male ma trovata per caso da un sistema non compare, e sistemi diversi possono sbagliare insieme per altri motivi (nomi ambigui, convenzioni diffuse). La conclusione prudente è che la maggior parte degli errori è specifica dei sistemi, mentre le differenze di convenzione sui confini e su MISC spiegano una parte dei restanti.

# 7. Discussione e limiti

## 7.1 Risposte alle domande di ricerca

**1. LLM contro modelli fine-tuned (RQ1, RQ2).** Il miglior modello fine-tuned (0,970, deviazione standard 0,0025 su tre seed) supera il miglior LLM (Gemini few-shot, 0,912) di 5,7 punti, e circa metà del divario sta in MISC. Il modello pubblico più forte (0,967) è alla pari con il nostro: il vantaggio del fine-tuning è quindi riproducibile con un addestramento documentato e senza sovrapposizione esatta con il test. Un LLM guidato da un prompt si avvicina ai modelli fine-tuned su PER e, in misura minore, su LOC e ORG; su MISC, che dipende dalle convenzioni del dataset, ha un vantaggio netto il modello che ha visto dati simili al test.

**2. Effetto degli esempi (RQ1).** Il few-shot aiuta poco Gemini (+0,9 punti sulle 500 frasi, con prompt oltre due volte più lungo) e di più Groq (+2,0 sulle 300 frasi). È compatibile con l'ipotesi che gli esempi servano soprattutto al modello più debole, ma resta un'ipotesi: abbiamo un solo campione di esempi.

**3. Differenze tra LLM (RQ1).** Gemini 3.1 Flash Lite supera gpt-oss-120b in zero-shot (+3,2 punti) mentre in few-shot il divario non è significativo (+1,7). Il confronto non è controllato (fornitori, dimensioni e impostazioni diversi).

**4. Quanti dati servono (RQ4).** La curva di apprendimento (Sezione 5.5) mostra che il fine-tuning supera Gemini zero-shot e few-shot già con **circa 3.000–4.000 frasi** (rispettivamente a 3.000 e 3.700), cioè il 3–4% del training set ufficiale. A 44.000 frasi è a 0,2 punti da `nickprock` e dentro l'incertezza tra seed; l'incrocio nominale cade intorno a 60.000. La curva si satura nell'ultimo tratto (44.000 → 88.400: +0,5 punti). Il messaggio pratico: il vantaggio del paradigma supervisionato non richiede l'intero dataset.

**5. Errori del modello o del gold (RQ3, RQ5).** Solo l'1,4% delle entità del gold non è trovato da nessun sistema, quindi il rumore più evidente del gold non spiega i divari. Però il match parziale riduce di 2–5 punti il divario tra sistemi e le categorie di errore indicano che confini, titoli e MISC dipendono da convenzioni. L'F1 con match esatto misura quindi in parte quanto un sistema ha visto le convenzioni del dataset, e conviene riportarlo sempre insieme al match parziale. Il profilo di errore del nostro modello è quasi identico a quello di `nickprock` e molto diverso da quello degli LLM: i due approcci non sbagliano le stesse cose.

## 7.2 Che cosa misura davvero il confronto

Il divario di 6–7 punti non nasce da una superiore «conoscenza del mondo»: sui tipi ben definiti il prompting è già a 0,98 di F1, e il modello supervisionato non recupera quasi nessuna delle entità che nessun sistema trova. Il vantaggio nasce da tre meccanismi diversi, che l'analisi permette di separare.

Il primo è l'apprendimento delle **convenzioni di annotazione**. Il gold non segue una definizione astratta di entità: segue le scelte di chi ha annotato WikiNEuRal. Che cosa sia MISC, se un titolo includa l'articolo, se un prefisso come «isola di» faccia parte del luogo, sono decisioni che il dataset codifica implicitamente e che un prompt non può trasmettere in poche righe. La prova è che il divario si concentra su MISC (0,882 contro 0,636) e si dimezza quando MISC viene rimosso.

Il secondo è la **coerenza strutturale dell'output**. Un modello di token classification produce per costruzione una sequenza BIO valida: ogni token ha una sola etichetta, le entità non si sovrappongono, i confini sono compatibili con lo schema. Un LLM produce testo libero, e il parsing deve risolvere entità sovrapposte, testi non trovati, formati diversi. Gli errori «in più» dei sistemi a prompting (55 per Gemini zero-shot contro 7 del BERT) sono in larga parte un effetto di questo disallineamento: il modello elenca entità plausibili che il gold non contiene, oppure le elenca in un ordine che rende ambiguo l'allineamento.

Il terzo è la **calibrazione del tipo**. Su PER, LOC e ORG il prompting ha già imparato la distinzione dal pre-training; il fine-tuning la raffina (ORG da 0,893 a 0,972) perché vede esempi del dominio e della convenzione locale. Su MISC, dove la categoria è definita per esclusione, il fine-tuning ha un vantaggio strutturale: può imparare dagli esempi che cosa il dataset considera «altro», mentre il prompt deve descriverlo a parole.

Questi meccanismi spiegano anche **quando il prompting conviene**. Se non ci sono dati annotati, se il dominio è nuovo, se le entità cambiano continuamente (prodotti, eventi, nomi propri emergenti), il fine-tuning richiede un ciclo di annotazione che il prompting elimina. Se il compito richiede un formato rigido, invece, il prompting richiede un lavoro di parsing e validazione che erode buona parte del vantaggio. E se il modello a prompting è molto più grande di quello usato qui, parte del divario potrebbe chiudersi: questo esperimento non separa completamente l'effetto del paradigma da quello della dimensione del modello, e va letto come un confronto tra pipeline praticabili, non tra architetture.

## 7.3 Validità interna

Tre scelte rafforzano la validità interna. I prompt sono stati sviluppati solo sul dev set e congelati prima del test; il checkpoint è scelto solo sulla validazione; la valutazione usa la stessa funzione per tutti i sistemi. Il bootstrap accoppiato tiene conto della variabilità delle frasi e i confronti sono fatti sulle stesse 500 frasi, con le 300 frasi di Groq come prefisso casuale delle stesse 500.

Restano tre problemi. Il primo è che il test contiene solo frasi con almeno un'entità, quindi la precisione è ottimistica e non misura le allucinazioni su testo senza entità. Il secondo è che i prompt sono stati scritti da una sola persona e, nella versione attuale, non c'è ancora uno studio di robustezza alla formulazione: la Sezione 5.7 è progettata proprio per colmare questo punto. Il terzo è che i confronti multipli non sono corretti formalmente.

## 7.4 Validità esterna

WikiNEuRal è costruito da Wikipedia italiana, e il BERT usato è pre-addestrato sulla stessa fonte. Non è possibile escludere che il pre-training abbia visto testi da cui deriva il gold. Questo è un limite strutturale del confronto tra encoder pre-addestrati e dataset costruiti dalla stessa fonte, non eliminabile con i dati a disposizione; va però notato che vale anche per i modelli pubblici e che il divario rispetto ai prompt è ampio e coerente su tutti i tipi.

Un secondo limite è la lingua e il dominio: i risultati valgono per l'italiano enciclopedico. Non è detto che si trasferiscano a testi clinici, legali o social, dove il vocabolario e le convenzioni di annotazione sono diversi.

## 7.5 Limiti

- **Confronto tra famiglie non controllato**: architettura, dati, conversione dell'output e quote sono diversi. Il secondo encoder (Sezione 5.6) riduce il problema, ma non lo elimina: XLM-RoBERTa va 1,7 punti sotto il BERT italiano, quindi il livello assoluto del fine-tuning dipende anche dal modello scelto.
- **`nickprock`**: scheda incoerente con le etichette, dati di addestramento incerti, possibile sovrapposizione con il test non verificabile, mappatura a quattro tipi scelta da noi.
- **Un solo campione di esempi few-shot** e una sola esecuzione per configurazione: la temperatura 0 non garantisce risultati identici tra esecuzioni.
- **Intervalli di confidenza** solo sulla variabilità delle frasi; i confronti a coppie sono molti e non corretti per test multipli.
- **Nessuna frase senza entità** nel benchmark: non misuriamo la tendenza a inventare entità dove non ce ne sono.
- **Gold silver e incoerente**: l'F1 con match esatto ha un tetto inferiore a 1 (≈0,993). Non abbiamo classificato a mano un campione di errori, quindi non sappiamo dire quanti errori apparenti siano errori del gold: l'accordo tra sistemi è un indicatore indiretto.
- **Regole di allineamento** (scarto delle entità sovrapposte e assenti, secondo tentativo senza distinzione tra maiuscole e minuscole) favoriscono leggermente gli LLM.
- **Dev set piccolo** (50 frasi): non basta per scegliere tra prompt.
- **Modelli gratuiti e quote** cambiano nel tempo: i risultati si riferiscono a novembre 2026.
- **Fine-tuning**: una sola configurazione di iperparametri, scelta prima di vedere il test e non ottimizzata con una griglia. La curva usa gli stessi iperparametri per tutte le taglie: è la scelta corretta per confrontare le taglie, ma penalizza le taglie piccole, che probabilmente richiederebbero un learning rate o un numero di epoche diversi. I tre seed misurano la variabilità dell'inizializzazione, non quella della configurazione.
- **Pretraining su Wikipedia**: la sovrapposizione con WikiNEuRal non è verificabile e non è eliminabile con i dati disponibili.
- **Curva di apprendimento**: iperparametri fissi per tutte le taglie; nessun tuning per taglia; 3 seed misurano variabilità di inizializzazione, non di configurazione.
- **Robustezza prompt**: solo 300 frasi (non 500) per limiti di quota; solo 3 parafrasi zero-shot; solo Gemini e Groq; varianza stimata su campione piccolo.
- **Secondo encoder**: solo XLM-RoBERTa testato (2 seed), con il protocollo del BERT italiano e senza tuning specifico (validazione ancora in crescita all'ultima epoca); non testati altri encoder italiani (UmBERTo, GilBERTo, ELECTRA italiano).

# 8. Conclusioni

Sul NER italiano, LLM guidati solo da un prompt raggiungono F1 attorno a 0,87–0,91 con il match esatto (0,92–0,95 senza MISC), un risultato vicino a quello di un modello BERT fine-tuned non affine al test (0,877) ma inferiore a un modello fine-tuned in-domain (0,970). Gli esempi nel prompt danno un guadagno modesto e dipendono dal modello. L'incertezza maggiore riguarda la categoria MISC e le convenzioni di annotazione: il match parziale e l'analisi degli errori condivisi mostrano che una parte dei divari non è qualità del modello.

Il modello fine-tuned eguaglia un modello pubblico dello stesso encoder (`nickprock`, 0,967) con un addestramento documentato e senza sovrapposizione esatta con il test. L'analisi degli errori mostra profili quasi identici: stesse categorie, stesse quantità, stessi casi ambigui. Il rumore del gold limita il tetto raggiungibile a circa 0,993 e spiega una parte degli errori residui, ma non tutti: le entità che nessun sistema trova restano 12 su 1.014 anche includendo il secondo encoder.

La curva di apprendimento dimostra che il fine-tuning supera il prompting già con circa 3.000–4.000 frasi e satura oltre le 44.000: l'intero dataset non è necessario per raggiungere il plateau.

Il secondo encoder conferma il segno ma riduce il margine: XLM-RoBERTa, con lo stesso protocollo, ottiene 0,952, ancora 4,0 punti sopra Gemini few-shot ma 1,7 sotto il BERT italiano. Una parte del vantaggio dipende quindi dall'encoder e dalla sua messa a punto, non solo dal paradigma.

In pratica, un LLM è una soluzione senza addestramento e senza dati annotati, ma costa più token e tempo di un BERT di dimensioni modeste che gira su CPU; la scelta dipende da quanto si controllano le convenzioni di annotazione e da quanti dati e risorse si hanno. Il lavoro lascia tre sviluppi: lo studio di robustezza dei prompt, per separare la qualità del modello dalla qualità della formulazione; l'ottimizzazione specifica di XLM-RoBERTa, che con il protocollo del BERT italiano non ha saturato e potrebbe recuperare parte del divario; la valutazione su domini diversi da Wikipedia, dove il vantaggio del pre-training sulla stessa fonte non è più un fattore confondente.

# 9. Riproducibilità

Gli script principali sono: `crea_sottoinsieme.py`, `crea_dev.py` e `crea_esempi.py` (dati e seed), `esegui.py` (chiamate agli LLM, con ripresa dopo interruzioni), `esegui_hf.py` (modelli fine-tuned), `allinea.py` (dall'output testuale ai tag), `valutazione.py`, `valuta_run.py`, `match_parziale.py`, `bootstrap.py` e `bootstrap_multiseed.py`, `analisi_errori.py` ed `errori_condivisi.py`. Per il fine-tuning: `addestra_ft.py` (una run), `griglia_ft.sh` (griglia di apprendimento), `secondo_encoder.sh` (XLM-RoBERTa), `riassumi_griglia.py` e `riassumi_seed.py` (aggregazione), `figura_curva.py`, `figura_encoder.py` e `figura_errori.py` (figure).

Tutti i seed sono fissati (42 per il test, 7 per lo sviluppo, 11 per gli esempi, 0 per il bootstrap, 123 per la validazione del fine-tuning, 0–2 per i seed di addestramento). Le chiavi API non sono nel repository: ogni utente usa le proprie. Gli output sono in `outputs/` nel formato JSONL, con un record per frase contenente l'identificativo, il modello, la risposta grezza e i tag predetti. Le metriche si ricalcolano dai JSONL con gli script di valutazione, senza passaggi manuali.

I comandi principali sono i seguenti.

<pre><code># fine-tuning (una run)
.venv/bin/python src/addestra_ft.py --n_train 0 --n_val 2000 \
    --epoche 4 --lr 3e-5 --batch 32 --seed 0 --out modelli/ft_s0

# predizioni e metriche sul benchmark
.venv/bin/python src/esegui_hf.py --modello modelli/ft_s0 \
    --dati data/test_subset.jsonl --n 500 --out outputs/test_ft_s0.jsonl
.venv/bin/python src/valuta_run.py outputs/test_ft_s0.jsonl

# confronto bootstrap accoppiato
.venv/bin/python src/bootstrap.py outputs/test_ft_s0.jsonl \
    outputs/test_fine_tuned_nickprock.jsonl --n 500 --b 2000

# curva di apprendimento (3 seed, sottoinsiemi annidati)
bash src/griglia_ft.sh 4
.venv/bin/python src/riassumi_griglia.py
.venv/bin/python src/figura_curva.py

# secondo encoder (XLM-RoBERTa, 2 seed, taglia piena)
bash src/secondo_encoder.sh
.venv/bin/python src/figura_encoder.py

# compilazione della relazione
.venv/bin/python src/compila_relazione.py</code></pre>

Versioni usate: Python 3.15, PyTorch 2.15.0+cu132, Transformers 5.19.0, seqeval, datasets. Hardware: RTX 4060 Laptop da 8 GB, driver 615.78.08. I limiti dei livelli gratuiti e i nomi dei modelli si riferiscono a novembre 2026.

# Appendice A. Prompt zero-shot

Testo del prompt zero-shot (nel repository, file `src/prompts.py`). Il prompt few-shot aggiunge in coda la riga `Esempi:` seguita da otto coppie nel formato `Frase: ...` e `Risposta: [...]` (file `src/esempi_few_shot.json`).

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

# Riferimenti

<p class="voce">Babelscape. <i>WikiNEuRal</i>. Dataset su Hugging Face, https://huggingface.co/datasets/Babelscape/wikineural.</p>

<p class="voce">Brown, T., Mann, B., Ryder, N., Subbiah, M., Kaplan, J., Dhariwal, P., et al. (2020). Language Models are Few-Shot Learners. <i>Advances in Neural Information Processing Systems</i> 33 (NeurIPS 2020).</p>

<p class="voce">Conneau, A., Khandelwal, K., Goyal, N., Chaudhary, V., Wenzek, G., Guzmán, F., Grave, E., Ott, M., Zettlemoyer, L., Stoyanov, V. (2020). Unsupervised Cross-lingual Representation Learning at Scale. <i>ACL 2020</i>.</p>

<p class="voce">Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2019). BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding. <i>NAACL-HLT 2019</i>.</p>

<p class="voce">Efron, B., Tibshirani, R. J. (1993). <i>An Introduction to the Bootstrap</i>. Chapman & Hall.</p>

<p class="voce">Google. <i>Gemini 3.1 Flash Lite</i>. Documentazione API e limiti di quota.</p>

<p class="voce">Groq. <i>openai/gpt-oss-120b</i>. Documentazione API e limiti di quota.</p>

<p class="voce">Hugging Face. <i>nickprock/bert-italian-finetuned-ner</i>. Scheda del modello, https://huggingface.co/nickprock/bert-italian-finetuned-ner.</p>

<p class="voce">Hugging Face. <i>osiria/bert-italian-cased-ner</i>. Scheda del modello, https://huggingface.co/osiria/bert-italian-cased-ner.</p>

<p class="voce">Loshchilov, I., Hutter, F. (2019). Decoupled Weight Decay Regularization. <i>ICLR 2019</i>.</p>

<p class="voce">Nakayama, H. (2018). <i>seqeval: A Python framework for sequence labeling evaluation</i>. Software, https://github.com/chakki-works/seqeval.</p>

<p class="voce">Schweter, S. (2019). <i>Italian BERT and ELECTRA models</i>. https://github.com/dbmdz/berts, modello <code>dbmdz/bert-base-italian-cased</code>.</p>

<p class="voce">Tedeschi, S., Maiorca, V., Campolungo, N., Cecconi, F., Navigli, R. (2021). WikiNEuRal: Combined Neural and Knowledge-based Silver Data Creation for Multilingual NER. <i>Findings of EMNLP 2021</i>.</p>

<p class="voce">Tjong Kim Sang, E. F., De Meulder, F. (2003). Introduction to the CoNLL-2003 Shared Task: Language-Independent Named Entity Recognition. <i>CoNLL 2003</i>.</p>

<p class="voce">Wolf, T., Debut, L., Sanh, V., Chaumond, J., Delangue, C., Moi, A., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. <i>EMNLP 2020: System Demonstrations</i>.</p>