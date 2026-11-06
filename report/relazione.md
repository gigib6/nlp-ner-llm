<div class="copertina">
<div class="ateneo">ALMA MATER STUDIORUM &middot; UNIVERSIT&Agrave; DI BOLOGNA</div>
<div class="corso">Corso di Laurea Magistrale in Informatica</div>
<hr>
<div class="titolo">Prompting e fine-tuning per il riconoscimento di entità nominate in italiano</div>
<div class="sottotitolo">Confronto controllato su WikiNEuRal: quanto aggiunge l'addestramento supervisionato in-domain?</div>
<div class="meta">
<p><b>Insegnamento:</b> Natural Language Processing</p>
<p><b>Anno accademico:</b> 2025/2026</p>
<p><b>Studente:</b> Luigi Botrugno</p>
<p><b>Docente:</b> ________________________________</p>
<p><b>Appello:</b> 17 dicembre 2026</p>
</div>
<div class="anno">Relazione di progetto</div>
</div>

[TOC]

# 1. Introduzione

Il riconoscimento di entità nominate (NER) consiste nell'individuare in un testo le menzioni di entità e nel classificarle in categorie predefinite, tipicamente persona (PER), organizzazione (ORG), luogo (LOC) e altro (MISC). È un compito di etichettatura di sequenze: ogni token riceve un'etichetta e la valutazione avviene a livello di entità, non di token. Lo schema adottato in questo lavoro è il BIO, in cui `B-` apre un'entità, `I-` la continua e `O` indica l'esterno.

Negli ultimi anni il modo di affrontare il NER si è diviso in due famiglie. La prima è il **fine-tuning supervisionato** di un encoder pre-addestrato su un dataset annotato: il modello impara la nozione di entità dai dati e produce direttamente le etichette. La seconda è il **prompting** di un modello linguistico di grandi dimensioni: si descrive il compito in linguaggio naturale, eventualmente si forniscono alcuni esempi, e si legge la risposta generata. La seconda famiglia promette di risolvere il compito senza dati annotati, la prima richiede annotazioni ma produce modelli piccoli, veloci ed economici.

La domanda che questo progetto affronta è concreta: **su un benchmark italiano fisso, quanto vale l'addestramento supervisionato in-domain rispetto al prompting, e il divario è abbastanza solido da sopravvivere a un'analisi statistica e a un'analisi degli errori?** La domanda è interessante perché il confronto tra le due famiglie è spesso fatto in modo non controllato: modelli diversi, dati diversi, metriche diverse. Qui invece tutti i sistemi sono valutati sulle stesse 500 frasi, con la stessa funzione di valutazione e con la stessa procedura di parsing.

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
- La valutazione di **due famiglie di modelli** sulle stesse frasi: prompting zero-shot e few-shot (Gemini 3.1 Flash Lite, Groq GPT-OSS 120B) e modelli supervisionati (un BERT italiano fine-tuned da noi, più due modelli pubblici usati come riferimento).
- Un confronto **statisticamente fondato**: intervalli di confidenza bootstrap e test accoppiato per frase, invece del solo confronto puntuale degli F1.
- Una **curva di apprendimento** che misura l'F1 al crescere del training set, da 500 a 88.400 frasi, con tre seed per taglia.
- Un'**analisi degli errori** automatica e riproducibile: categorie di errore, matrici di confusione, entità condivise e non condivise tra sistemi, con una discussione esplicita del rumore dell'annotazione.

# 2. Dati

## 2.1 WikiNEuRal

WikiNEuRal è un dataset multilingue per il NER costruito a partire da Wikipedia e pubblicato su Hugging Face come `Babelscape/wikineural`. La versione italiana è suddivisa in tre split: `train_it` con 88.400 frasi, `val_it` con 11.050 e `test_it` con 11.069. Le frasi sono brevi (in media circa 28 token) e lo schema di annotazione è BIO a nove etichette: `O`, `B-PER`, `I-PER`, `B-ORG`, `I-ORG`, `B-LOC`, `I-LOC`, `B-MISC`, `I-MISC`. Circa l'88% dei token è esterno, quindi il compito è relativamente sparso: la maggior parte dei token non è un'entità.

L'annotazione è di tipo semi-automatico: le entità sono propagate da risorse esistenti e allineate su Wikipedia. Questa origine ha due conseguenze che vanno tenute presenti in tutta la valutazione. La prima è che il gold contiene **rumore**: casi in cui il confine dell'entità è discusso, casi in cui il tipo è ambiguo, casi in cui un titolo è annotato solo in parte. La seconda è che il test non è un campione "pulito" di lingua generale, ma un campione di frasi enciclopediche con convenzioni di annotazione specifiche.

## 2.2 Il benchmark di test

Il confronto usa un sottoinsieme fisso di 500 frasi di `test_it`, estratte con seed 42 e mescolate in modo che ogni prefisso (per esempio le prime 300 frasi) sia a sua volta un campione casuale. Il sottoinsieme contiene 1.014 entità secondo la valutazione a livello di entità: 452 LOC, 363 PER, 122 MISC e 77 ORG. La distribuzione è fortemente sbilanciata: ORG è poco frequente, quindi il suo F1 è più rumoroso, mentre MISC è raro ma eterogeneo (opere, programmi televisivi, missioni, eventi).

Una scelta metodologica importante: **tutte le frasi del sottoinsieme contengono almeno un'entità**. Questo rende il benchmark più difficile e più informativo del test completo, ma ha un effetto preciso sulla precisione: non ci sono frasi senza entità su cui misurare le allucinazioni, quindi la precisione risulta ottimistica rispetto a un campione arbitrario di testo. Il limite è dichiarato e discusso nella Sezione 7.

## 2.3 Sottoinsiemi di sviluppo

I prompt sono stati sviluppati su un dev set di 50 frasi estratte da `val_it` (seed 7), mai usato per la valutazione finale. Gli esempi del few-shot sono 8 frasi di `train_it` (seed 11), due per tipo, scelte tra frasi di 8–25 token con un filtro dichiarato: ogni entità dell'esempio deve iniziare con maiuscola o cifra. Il filtro è stato introdotto dopo che una prima selezione aveva incluso un esempio rumoroso, in cui "Resistenza" e "francese" erano annotati come due MISC separati.

## 2.4 Controlli di validità

Prima di addestrare qualsiasi modello ho verificato che il benchmark non fosse contaminato:

- **0** delle 500 frasi di test compare in `train_it` o in `val_it`;
- **0** frasi sono condivise tra `train_it` e `val_it`;
- **0** duplicati interni a `train_it`.

La verifica è fatta sull'uguaglianza esatta della sequenza di token. Non può escludere la sovrapposizione "concettuale" tra il pre-training di un encoder (che ha visto Wikipedia italiana) e WikiNEuRal, che è costruito da Wikipedia: è un limite non eliminabile con i dati disponibili e viene discusso nella Sezione 7.

Ho inoltre misurato la lunghezza in subword. Il massimo è 425 subword, il 99° percentile 91 e il 99,9° percentile 132. Con `max_len = 384` viene troncata **una sola frase** su 88.400, quindi il troncamento non è un fattore confondente.

## 2.5 Rumore dell'annotazione

Il rumore del gold non è un dettaglio: limita il massimo F1 raggiungibile e rende ambigua l'interpretazione degli errori. I casi osservati nel benchmark sono di quattro tipi.

- **Entità adiacenti dello stesso tipo** annotate con due `B-` invece di `B-` e `I-`: 5 coppie su 500 frasi (per esempio "Lo" | "squalo", "Ray-Ban" | "Aviator", "Baja" | "California"). Un sistema che legge il testo come un'unica entità viene penalizzato pur essendo probabilmente più corretto del gold.
- **Titoli annotati solo nella prima parola**: "Lo squalo (Jaws)" è annotato come "Lo", "I" da solo, "Prima" per "Prima e Seconda guerra mondiale".
- **Confini incoerenti sui prefissi**: "isola di Zanzibar" e "fiume Tago" sono annotati senza prefisso, mentre "castello di Clearwell" e "massacro di Nanchino" lo includono.
- **Tipo ambiguo**: "Regan", "RAM", "Peter Pan", "Stadio Olimpico" possono ragionevolmente essere annotati in più modi.

Una stima del tetto per un sistema ideale che legga il testo in modo naturale è intorno a **0,993** di F1: le 5 coppie adiacenti producono 5 predizioni "in più" e 10 entità gold "mancanti" su 1.014, per un effetto di circa mezzo punto. Non è un tetto esatto, ma basta a dire che differenze di uno o due decimi di punto tra sistemi non sono interpretabili come differenze di qualità.

# 3. Metodo

## 3.1 Prompting

Il prompt zero-shot descrive il compito, i quattro tipi di entità e il formato di output. La descrizione di MISC è stata scritta osservando gli esempi del dev set, perché è il tipo con i confini concettuali meno netti. Il few-shot aggiunge 8 esempi, due per tipo, nello stesso formato. Entrambi i prompt sono stati **congelati** prima della valutazione sul test: le uniche run sul test sono quelle finali.

Le frasi sono inviate con i token uniti da spazio, temperatura 0 e output JSON compatto su una riga. I modelli usati sono `gemini-3.1-flash-lite` (limiti 15 richieste al minuto, 500 al giorno) e, tramite Groq, `openai/gpt-oss-120b` con `reasoning_effort` basso (30 richieste al minuto, 1.000 al giorno, 8.000 token al minuto). Le quote di Gemini hanno reso impraticabili i modelli Flash più grandi (5 richieste al minuto, 20 al giorno); Groq è stato valutato sulle prime 300 frasi, Gemini su tutte le 500. I confronti tra sistemi sono sempre fatti sulle stesse frasi, usando l'opzione che limita la valutazione a un prefisso.

## 3.2 Fine-tuning dell'encoder

Il modello supervisionato è `dbmdz/bert-base-italian-cased`, un BERT base pre-addestrato su testo italiano, con una testa di token classification a nove etichette. Il protocollo è il seguente.

- **Dati**: `train_it` completo (88.400 frasi); validazione su 2.000 frasi estratte da `val_it` (seed 123), usate solo per l'early stopping. Il test non viene mai usato per scegliere iperparametri o checkpoint.
- **Tokenizzazione**: word-level con `is_split_into_words=True`, `max_len = 384`. Il primo subword di ogni parola riceve l'etichetta, i subword successivi ricevono `-100` e non contribuiscono alla loss. In questo modo una parola produce una sola predizione e la conversione in BIO è banale.
- **Ottimizzazione**: AdamW, learning rate 3e-5, weight decay 0,01, schedule lineare con warmup del 10%, gradient clipping a 1,0, batch 32, mixed precision bf16.
- **Selezione**: fino a 4 (o 6) epoche, early stopping con patience 2 sull'F1 a livello di entità calcolato sulle 2.000 frasi di validazione. Viene salvato il checkpoint dell'epoca migliore, non l'ultimo.
- **Hardware**: una RTX 4060 Laptop da 8 GB. Una epoca richiede circa 6,3 minuti (circa 240 frasi al secondo), quindi un run completo a 4 epoche dura circa 25 minuti.

I seed sono tre (0, 1, 2) per il risultato principale e per ogni punto della curva di apprendimento. Il seed controlla l'inizializzazione della testa, l'ordine dei batch e il dropout; i sottoinsiemi di training sono annidati (stesso `subset_seed`), quindi il punto a 5.000 frasi è un prefisso del punto a 10.000 e le differenze lungo la curva riflettono solo la quantità di dati.

## 3.3 Modelli pubblici di riferimento

Per collocare il risultato in un contesto più ampio ho valutato due modelli fine-tuned disponibili su Hugging Face.

- `nickprock/bert-italian-finetuned-ner`: stesso encoder (`dbmdz/bert-base-italian-cased`), ma con 33 etichette a grana fine. La scheda dichiara un addestramento su WikiNEuRal a quattro tipi, ma il modello ha un tagset più ricco (MultiNERD con MISC) e i dati effettivi non sono verificabili. È stato valutato mappando tutte le etichette non PER/LOC/ORG su MISC.
- `osiria/bert-italian-cased-ner`: etichette piatte (O, PER, LOC, ORG, MISC), convertite in BIO assumendo che token consecutivi con lo stesso tipo formino una sola entità. Dalla scheda risulta addestrato su WikiNER e su un dataset proprietario, non su WikiNEuRal: è quindi un confronto "fuori casa".

Questi due modelli non sono il contributo del progetto, ma servono a due scopi: verificare che la pipeline produca numeri plausibili e mostrare che cosa succede quando lo stesso encoder è addestrato su dati diversi.

## 3.4 Parsing e allineamento

Le risposte degli LLM sono testo libero e vanno convertite in tag BIO. La procedura è deterministica e vale per tutti i sistemi.

1. Si estrae la lista di entità (testo e tipo) dalla risposta JSON.
2. Ogni entità è cercata nei token della frase **nell'ordine in cui il modello la elenca**, alla prima occorrenza libera: prima la ricerca esatta, poi ignorando maiuscole e minuscole.
3. Le entità il cui testo è presente ma le cui posizioni sono già occupate (annidamenti o doppia etichettatura) e quelle il cui testo non è presente vengono **scartate e contate a parte**, non attribuite arbitrariamente.

Il conteggio delle entità scartate è riportato insieme ai risultati, perché un sistema che produce molto testo non allineabile non deve essere premiato. Nel benchmark le entità non allineate sono poche: 4 assenze su 500 frasi per Gemini zero-shot, 2 su 300 per Gemini few-shot, 10 su 300 per Groq zero-shot (di cui 8 sovrapposte e 2 assenti). L'ispezione delle due assenze di Groq ha mostrato che non sono invenzioni: una riguarda un'ellissi della coordinazione ("Prima e Seconda guerra mondiale" ricostruita come "Prima guerra mondiale"), l'altra un token con spazi interni ("Ba ' th" scritto "Ba' th").

# 4. Protocollo di valutazione

## 4.1 Metriche

La metrica principale è l'**F1 a livello di entità con match esatto**, calcolata con `seqeval`: una predizione è corretta solo se coincidono sia i confini sia il tipo. L'F1 è la media armonica di precisione e recall,
<span style="white-space:nowrap"><i>F</i><sub>1</sub> = 2<i>PR</i>/(<i>P</i>+<i>R</i>)</span>,
dove <i>P</i> = TP/(TP+FP) e <i>R</i> = TP/(TP+FN) contano le entità, non i token.

La funzione è stata verificata con tre casi di controllo: gold contro gold dà F1 = 1,0; una predizione tutta `O` dà F1 = 0,0; la variante senza MISC su gold contro gold dà F1 = 1,0. Questi test servono a escludere errori di conversione tra indici, tag e JSON, che sono la fonte più comune di numeri sbagliati in pipeline di questo tipo.

## 4.2 Varianti

Oltre all'F1 esatto riporto tre varianti.

- **Senza MISC**: MISC viene ignorata sia nel gold sia nelle predizioni. Serve a separare la difficoltà intrinseca del tipo "altro" dalla qualità del riconoscimento dei tipi ben definiti.
- **Match parziale**: una predizione è corretta se ha lo stesso tipo e i confini si sovrappongono almeno in un token. Misura l'errore di confine separandolo dall'errore di tipo.
- **Solo confini**: il tipo viene ignorato. Misura la capacità di individuare la menzione indipendentemente dalla categoria.

Le tre metriche non sono additive: un errore di tipo è parziale ma non esatto, un errore di confine può essere parziale e non esatto. La loro combinazione dice se un sistema sbaglia soprattutto il tipo, i confini, o entrambi.

## 4.3 Bootstrap accoppiato

Per confrontare due sistemi non basta guardare la differenza degli F1: bisogna stimare l'incertezza. Uso un **bootstrap accoppiato a livello di frase**: si ricampionano con reinserimento le 500 frasi, si ricalcolano le metriche di entrambi i sistemi sulle stesse frasi ricampionate e si ripete 2.000 volte (seed 0). L'intervallo di confidenza al 95% è quello percentile della differenza.

Il ricampionamento è accoppiato perché i due sistemi vedono le stesse frasi: la variabilità dovuta alla difficoltà delle frasi si cancella nella differenza, e l'intervallo risulta più stretto e più onesto di quello che si otterrebbe trattando i due F1 come indipendenti. L'intervallo copre però **solo** la variabilità del campione di frasi: non copre la variabilità dei prompt, delle versioni dei modelli LLM o dei seed del fine-tuning. Per questo il risultato principale del fine-tuning è riportato anche come media ± deviazione standard su tre seed.

## 4.4 Confronti multipli

Con 7 sistemi si possono fare 21 confronti a coppie; riportarne molti al 95% senza correzione aumenta la probabilità di almeno un falso positivo. Non applico una correzione formale, ma adotto due cautele: (i) i confronti dichiarati come principali sono pochi e pre-specificati (fine-tuning contro i due prompt e contro il modello pubblico più forte); (ii) gli intervalli al limite vengono letti come "nessuna evidenza di differenza" e non come "differenza nulla". La Sezione 7 discute questo punto tra i limiti.

# 5. Risultati

## 5.1 Confronto principale

La tabella riporta i risultati sul benchmark di 500 frasi, con intervalli bootstrap al 95%.

| Sistema | P | R | F1 [IC 95%] | Senza MISC | Parziale | Solo confini |
|---|---|---|---|---|---|---|
| BERT ft WikiNEuRal (seed 0) | 0,973 | 0,970 | **0,972** [0,961; 0,982] | 0,983 [0,974; 0,990] | 0,980 | 0,981 |
| nickprock (BERT, 4 tipi) | 0,969 | 0,965 | 0,967 [0,956; 0,978] | 0,978 [0,968; 0,986] | 0,976 | 0,979 |
| Gemini few-shot | 0,900 | 0,925 | 0,912 [0,893; 0,931] | 0,951 [0,937; 0,965] | 0,934 | 0,944 |
| Gemini zero-shot | 0,887 | 0,920 | 0,903 [0,883; 0,923] | 0,946 [0,930; 0,960] | 0,925 | 0,936 |
| osiria (BERT, altri dati) | 0,857 | 0,897 | 0,877 [0,852; 0,898] | 0,901 [0,879; 0,920] | 0,926 | 0,907 |

<p class="didascalia"><b>Tabella 1.</b> Risultati sul benchmark di 500 frasi (match esatto). IC bootstrap al 95% con 2.000 ricampionamenti.</p>

Il modello fine-tuned raggiunge **0,972** di F1, contro 0,967 di `nickprock`, 0,912 del few-shot e 0,903 dello zero-shot. La differenza rispetto a `nickprock` è di **+0,4 punti** con intervallo [−0,1; +1,1]: non è significativa, e i due sistemi vanno considerati alla pari. La differenza rispetto ai prompt è invece ampia e significativa: **+6,9 punti** su Gemini zero-shot [+5,1; +8,8] e **+5,9** su few-shot [+4,1; +7,7].

Il dato interessante non è solo il valore assoluto, ma il fatto che il divario si riduca molto quando si toglie MISC: **+3,7** punti su zero-shot [+2,2; +5,3] e **+3,1** su few-shot [+1,7; +4,6]. Metà del vantaggio del fine-tuning sta quindi nel tipo "altro", dove il prompt non ha una definizione operativa stabile e l'esempio few-shot non basta.

## 5.2 Risultati per tipo

| Sistema | PER | LOC | ORG | MISC |
|---|---|---|---|---|
| BERT ft WikiNEuRal (seed 0) | 0,986 | 0,981 | 0,974 | 0,891 |
| nickprock | 0,985 | 0,976 | 0,955 | 0,889 |
| Gemini zero-shot | 0,981 | 0,927 | 0,893 | 0,636 |
| osiria | 0,971 | 0,875 | 0,753 | 0,714 |

<p class="didascalia"><b>Tabella 2.</b> F1 per tipo (match esatto, 500 frasi).</p>

Sui tipi ben definiti il prompting è già vicino al soffitto: PER 0,981 per Gemini zero-shot contro 0,986 del fine-tuning. Il divario si apre su LOC (0,927 contro 0,981), su ORG (0,893 contro 0,974) e soprattutto su MISC (0,636 contro 0,891). Il fine-tuning non "sa più cose" sul mondo: ha imparato le **convenzioni di annotazione** del dataset, che sono la parte che un prompt non può trasmettere in poche righe.

## 5.3 Sistemi a confronto sulle stesse 300 frasi

Groq è stato valutato solo sulle prime 300 frasi, che sono un campione casuale del benchmark. Su questo sottoinsieme il modello fine-tuned ottiene 0,974, `nickprock` 0,969, Gemini few-shot 0,903, Gemini zero-shot 0,898, Groq few-shot 0,886, `osiria` 0,870 e Groq zero-shot 0,866. Il divario rispetto a Groq è di **+10,8** punti su zero-shot [+8,2; +13,5] e **+8,8** su few-shot [+6,4; +11,1]. Groq è quindi il sistema più debole della batteria, ma va notato che è anche quello con i vincoli di quota più stretti e con il formato di output più difficile da parsare.

<!-- TODO: sezione 5.4 curva di apprendimento, da completare con i risultati della griglia -->

## 5.4 Curva di apprendimento

<!-- TODO: inserire figura e tabella quando la griglia è completata -->

La curva misura l'F1 sul benchmark al crescere delle frasi di training, da 500 a 88.400, con tre seed per taglia e sottoinsiemi annidati. Lo scopo è rispondere a due domande: quanto serve per raggiungere i sistemi a prompting, e dove si satura.

<figure>
<img src="figura_curva_apprendimento.png" alt="Curva di apprendimento">
<figcaption><b>Figura 2.</b> F1 sul benchmark di 500 frasi in funzione del numero di frasi di training (scala logaritmica), media ± deviazione standard su tre seed. Le linee orizzontali sono i riferimenti: Gemini zero-shot, Gemini few-shot e nickprock.</figcaption>
</figure>

## 5.5 Costi

| Sistema | Costo per 500 frasi | Note |
|---|---|---|
| BERT ft (inferenza) | ~40 s su CPU | nessuna quota, modello da 440 MB |
| BERT ft (training) | ~25 min su RTX 4060 | 4 epoche su 88.400 frasi |
| Gemini zero-shot | ~40 s | 226 token di prompt + 25 di risposta per frase |
| Gemini few-shot | ~40 s | 571 + 25 token per frase |
| Groq zero-shot | ~4 min | 300 + 78 token per frase, quota giornaliera stretta |
| Groq few-shot | ~7 min | 639 + 77 token per frase, pausa di 7 s |

<p class="didascalia"><b>Tabella 3.</b> Costi indicativi. Il fine-tuning ha un costo iniziale ma l'inferenza è locale, gratuita e riproducibile; il prompting ha costo zero di addestramento ma dipende da quote e da un servizio esterno.</p>

# 6. Analisi degli errori

## 6.1 Categorie automatiche

Ho classificato ogni entità del gold in una delle sei categorie: corretta, tipo sbagliato (confini giusti, tipo diverso), confini sbagliati (tipo giusto, confini diversi), confini e tipo sbagliati, entità in più (non nel gold), entità mancante. La classificazione è automatica e riproducibile (`src/analisi_errori.py`).

| Sistema | Corrette | Tipo | Confini | Confini+tipo | In più | Mancanti |
|---|---|---|---|---|---|---|
| BERT ft WikiNEuRal | 984 | 9 | 8 | 3 | 7 | 6 |
| nickprock | 979 | 12 | 9 | 3 | 7 | 6 |

<p class="didascalia"><b>Tabella 4.</b> Categorie di errore sulle 1.014 entità gold del benchmark (500 frasi).</p>

<figure>
<img src="figura_errori.png" alt="Categorie di errore per sistema">
<figcaption><b>Figura 1.</b> Composizione percentuale delle voci classificate per sistema. La parte verde è la quota di entità corrette; le altre componenti sono le categorie di errore. I sistemi a prompting producono molte più entità "in più" e molti più errori di tipo, mentre i due BERT hanno un profilo quasi identico.</figcaption>
</figure>

Il profilo del modello fine-tuned è quasi sovrapposto a quello di `nickprock`: stesse quantità, stesse categorie. È un indizio forte del fatto che i due modelli hanno appreso le stesse convenzioni del gold. Gli errori residui sono pochi e concentrati in casi ambigui: "Regan" e "RAM" annotati come MISC ma predetti come PER o ORG, "Sky" come ORG invece di MISC, e alcuni confini discutibili ("Port-Cros ?" con il punto interrogativo incluso, "Maine e Loira" invece di "Maine").

Un dettaglio qualitativo interessante: in alcuni casi il modello è **più completo del gold**. Per "Lo squalo (Jaws)" predice l'intero titolo mentre il gold annota solo "Lo"; per "Crist di Cynewulf" predice l'intera espressione mentre il gold annota solo "Crist". Questi casi vengono contati come errori di confine, ma sono probabilmente errori del gold: è il motivo per cui il tetto di F1 stimato è intorno a 0,993 e non a 1,0.

## 6.2 Errori condivisi

Ho misurato quante entità del gold sono trovate da tutti i sistemi, da alcuni o da nessuno, con match esatto. Con cinque sistemi (BERT fine-tuned, Gemini zero e few-shot, `nickprock`, `osiria`) il risultato è il seguente.

| Entità trovate da | Numero | Percentuale |
|---|---|---|
| 5 sistemi | 854 | 84,2% |
| 4 sistemi | 73 | 7,2% |
| 3 sistemi | 42 | 4,1% |
| 2 sistemi | 25 | 2,5% |
| 1 sistema | 6 | 0,6% |
| Nessuno | 14 | 1,4% |

<p class="didascalia"><b>Tabella 5.</b> Distribuzione delle 1.014 entità gold per numero di sistemi che le riconoscono (match esatto).</p>

Il dato importante è che il modello supervisionato recupera **solo due** delle entità che nessun sistema trovava: "Baja" e "California" (ID 9038), che il gold separa in due LOC adiacenti. Non è un recupero di conoscenza, è la lettura corretta di un artefatto di annotazione. Le altre 14 entità non trovate da nessuno restano tali anche con la supervisione: sono casi ambigui ("Regan", "RAM", "Crist", "Mitridate") o errori del gold ("Lo", "I", "Ray-Ban"/"Aviator", "Sarmati"/"Iazigi"). Questo ridimensiona l'ipotesi che il rumore del gold sia la spiegazione principale degli errori dei sistemi a prompting: una parte del rumore non è recuperabile nemmeno da un modello addestrato sugli stessi dati.

## 6.3 Esempi qualitativi

Tre esempi aiutano a capire la natura degli errori.

- **Tipo ambiguo.** "Regan" (ID 488) è annotato MISC, il modello predice PER. È un nome proprio di persona in un contesto in cui il gold lo tratta come titolo di un'opera: senza il contesto enciclopedico, entrambe le letture sono plausibili.
- **Confine.** "Port-Cros ?" (ID 10133): il modello include il punto interrogativo, il gold no. L'errore nasce dalla tokenizzazione e dalla punteggiatura, non dalla semantica.
- **Gold incompleto.** "Lo squalo (Jaws)" (ID 9195): il gold annota solo "Lo", il modello l'intera espressione. Il sistema viene penalizzato per essere più coerente del gold.

# 7. Discussione

## 7.1 Che cosa misura davvero il confronto

Il risultato principale è che un BERT italiano addestrato su `train_it` raggiunge 0,972 di F1, eguagliando `nickprock` (0,967) e superando i prompt di 6–7 punti. Il punto non è che "il fine-tuning batte i LLM": è che, su un compito con convenzioni di annotazione specifiche, un modello piccolo addestrato in-domain recupera la parte di segnale che il prompt non riesce a trasmettere. Il fatto che `nickprock` ottenga lo stesso risultato con un addestramento di cui non conosciamo i dettagli suggerisce che il vantaggio è **riproducibile** e non dipende da una scelta fortunata di iperparametri.

Il confronto con `nickprock` va però letto con attenzione: la sua scheda dichiara un addestramento su WikiNEuRal a quattro tipi, ma il modello ha 33 etichette e non è verificabile che i dati non includano il test. Il nostro modello è un controllo più pulito, perché la sovrapposizione esatta è verificata assente. La parità statistica tra i due è quindi un risultato a favore della nostra pipeline, non un'incertezza.

## 7.2 Validità interna

Tre scelte rafforzano la validità interna. I prompt sono stati sviluppati solo sul dev set e congelati prima del test; il checkpoint è scelto solo sulla validazione; la valutazione usa la stessa funzione per tutti i sistemi. Il bootstrap accoppiato tiene conto della variabilità delle frasi. Il confronto è fatto sulle stesse 500 frasi, e le 300 frasi di Groq sono un prefisso casuale delle stesse 500.

Restano tre problemi. Il primo è che il test contiene solo frasi con almeno un'entità, quindi la precisione è ottimistica e non misura le allucinazioni su testo senza entità. Il secondo è che i prompt sono stati scritti da una sola persona e non c'è uno studio di robustezza alla formulazione: un prompt diverso potrebbe spostare i risultati di qualche punto. Il terzo è che i confronti multipli non sono corretti formalmente.

## 7.3 Validità esterna

WikiNEuRal è costruito da Wikipedia italiana, e il BERT usato è pre-addestrato sulla stessa fonte. Non è possibile escludere che il pre-training abbia visto testi da cui deriva il gold. Questo è un limite strutturale del confronto tra encoder pre-addestrati e dataset costruiti dalla stessa fonte, non eliminabile con i dati a disposizione; va però notato che vale anche per i modelli pubblici e che il divario rispetto ai prompt è ampio e coerente su tutti i tipi.

Un secondo limite è la lingua e il dominio: i risultati valgono per l'italiano enciclopedico. Non è detto che si trasferiscano a testi clinici, legali o social, dove il vocabolario e le convenzioni di annotazione sono diversi.

## 7.4 Limiti del fine-tuning

Il fine-tuning ha una sola configurazione di iperparametri, scelta prima di vedere il test e non ottimizzata con una griglia. La curva di apprendimento usa gli stessi iperparametri per tutte le taglie: è la scelta corretta per confrontare le taglie, ma penalizza le taglie piccole, che probabilmente richiederebbero un learning rate o un numero di epoche diversi. La deviazione standard su tre seed misura la variabilità dell'inizializzazione, non quella della configurazione.

Infine, il modello è valutato solo sull'F1: non ho misurato la calibrazione delle probabilità, la robustezza a errori di battitura o il comportamento su entità annidate, che il formato BIO non rappresenta.

## 7.5 Perché il fine-tuning vince, e quando non vince

Il divario di 6–7 punti non nasce da una superiore "conoscenza del mondo": sui tipi ben definiti il prompting è già a 0,98 di F1, e il modello supervisionato non recupera quasi nessuna delle entità che nessun sistema trova. Il vantaggio nasce da tre meccanismi diversi, che l'analisi permette di separare.

Il primo è l'apprendimento delle **convenzioni di annotazione**. Il gold non segue una definizione astratta di entità: segue le scelte di chi ha annotato WikiNEuRal. Che cosa sia MISC, se un titolo includa l'articolo, se un prefisso come "isola di" faccia parte del luogo, sono decisioni che il dataset codifica implicitamente e che un prompt non può trasmettere in poche righe. La prova è che il divario si concentra su MISC (0,891 contro 0,636) e si dimezza quando MISC viene rimosso.

Il secondo è la **coerenza strutturale dell'output**. Un modello di token classification produce per costruzione una sequenza BIO valida: ogni token ha una sola etichetta, le entità non si sovrappongono, i confini sono compatibili con lo schema. Un LLM produce testo libero, e il parsing deve risolvere entità sovrapposte, testi non trovati, formati diversi. Gli errori "in più" dei sistemi a prompting (55 per Gemini zero-shot contro 7 del BERT) sono in larga parte un effetto di questo disallineamento: il modello elenca entità plausibili che il gold non contiene, oppure le elenca in un ordine che rende ambiguo l'allineamento.

Il terzo è la **calibrazione del tipo**. Su PER, LOC e ORG il prompting ha già imparato la distinzione dal pre-training; il fine-tuning la raffina (ORG da 0,893 a 0,974) perché vede esempi del dominio e della convenzione locale. Su MISC, dove la categoria è definita per esclusione, il fine-tuning ha un vantaggio strutturale: può imparare dagli esempi che cosa il dataset considera "altro", mentre il prompt deve descriverlo a parole.

Questi meccanismi spiegano anche **quando il prompting conviene**. Se non ci sono dati annotati, se il dominio è nuovo, se le entità cambiano continuamente (prodotti, eventi, nomi propri emergenti), il fine-tuning richiede un ciclo di annotazione che il prompting elimina. Se il compito richiede un formato rigido, invece, il prompting richiede un lavoro di parsing e validazione che erode buona parte del vantaggio. E se il modello a prompting è molto più grande di quello usato qui, parte del divario potrebbe chiudersi: questo esperimento non separa l'effetto del paradigma da quello della dimensione del modello, e va letto come un confronto tra pipeline praticabili, non tra architetture.

# 8. Conclusioni

Il progetto ha confrontato due modi di affrontare il NER italiano sullo stesso benchmark di 500 frasi. Il prompting zero-shot e few-shot si ferma intorno a 0,90–0,91 di F1; il fine-tuning di un BERT italiano su `train_it` arriva a 0,972, con un guadagno di 6–7 punti statisticamente significativo. Il guadagno si dimezza se si rimuove MISC, il tipo più eterogeneo: la parte "facile" del compito è già alla portata del prompt, la parte difficile è fatta di convenzioni di annotazione che solo l'addestramento in-domain trasmette.

Il modello fine-tuned eguaglia un modello pubblico dello stesso encoder (`nickprock`, 0,967) con un addestramento documentato e senza sovrapposizione esatta con il test. L'analisi degli errori mostra profili quasi identici: stesse categorie, stesse quantità, stessi casi ambigui. Il rumore del gold limita il tetto raggiungibile a circa 0,993 e spiega una parte degli errori residui, ma non tutti: le entità che nessun sistema trova restano 14 su 1.014 anche dopo la supervisione.

Gli sviluppi naturali sono tre. Il primo è uno studio di robustezza dei prompt (parafrasi, ordine degli esempi, formati di output) per separare la qualità del modello dalla qualità del prompt. Il secondo è l'estensione a entità annidate e a uno schema più fine di MISC. Il terzo è la valutazione su domini diversi da Wikipedia, dove il vantaggio del pre-training sulla stessa fonte non è più un fattore confondente.

# Bibliografia

<div class="bibliografia">

<p>[1] Tedeschi, S., Cassioli, A., Di Gangi, M. A., Navigli, R. (2021). <i>WikiNEuRal: Combined Neural and Knowledge-based Silver Data Creation for Multilingual NER</i>. EMNLP 2021.</p>

<p>[2] Devlin, J., Chang, M.-W., Lee, K., Toutanova, K. (2019). <i>BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding</i>. NAACL 2019.</p>

<p>[3] Nakayama, H. (2018). <i>seqeval: A Python framework for sequence labeling evaluation</i>. Software, https://github.com/chakki-works/seqeval.</p>

<p>[4] Efron, B., Tibshirani, R. J. (1993). <i>An Introduction to the Bootstrap</i>. Chapman &amp; Hall.</p>

<p>[5] Schweter, S. (2019). <i>Italian BERT and ELECTRA models</i>. https://github.com/dbmdz/berts, modello <code>dbmdz/bert-base-italian-cased</code>.</p>

<p>[6] Hugging Face. <i>nickprock/bert-italian-finetuned-ner</i>. Scheda del modello, https://huggingface.co/nickprock/bert-italian-finetuned-ner.</p>

<p>[7] Hugging Face. <i>osiria/bert-italian-cased-ner</i>. Scheda del modello, https://huggingface.co/osiria/bert-italian-cased-ner.</p>

<p>[8] Google. <i>Gemini 3.1 Flash Lite</i>. Documentazione API e limiti di quota.</p>

<p>[9] Groq. <i>openai/gpt-oss-120b</i>. Documentazione API e limiti di quota.</p>

<p>[10] Babelscape. <i>WikiNEuRal</i>. Dataset su Hugging Face, https://huggingface.co/datasets/Babelscape/wikineural.</p>

</div>

# Appendice A. Riproducibilità

Il repository contiene i dati del benchmark, i prompt, gli script di addestramento e valutazione e gli output in formato JSONL. I comandi principali sono i seguenti.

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

# compilazione della relazione
.venv/bin/python src/compila_relazione.py</code></pre>

Versioni usate: Python 3.15, PyTorch 2.15.0+cu132, Transformers 5.19.0, seqeval, datasets. Hardware: RTX 4060 Laptop da 8 GB, driver 615.78.08. I seed sono 0, 1, 2 per il fine-tuning; il bootstrap usa il seed 0 con 2.000 ricampionamenti; il sottoinsieme di test usa il seed 42, il dev il seed 7, gli esempi few-shot il seed 11.

Tutti gli output sono in `outputs/` nel formato JSONL, con un record per frase contenente l'identificativo, il modello, la risposta grezza e i tag predetti. Le metriche si ricalcolano dai JSONL con gli script di valutazione, senza passaggi manuali.
