# Spiegazione delle slide

Guida per l'esposizione: per ogni slide cosa mostra, come si legge, il messaggio da far passare e le domande probabili. I tempi e il testo da dire in inglese sono in `note_orali.md`; i dettagli e i numeri completi nella relazione (`report/relazione.pdf`). Le slide sono 15.

Il filo del discorso in una riga: **il fine-tuning batte il prompting di circa 6 punti, ma non perché "sa di più": metà del vantaggio sta nelle convenzioni di annotazione del dataset (MISC), che un prompt non riesce a trasmettere.**

---

## 1. Copertina

Titolo, sottotitolo, autori, appello. Non serve dire altro che il titolo del lavoro: confrontiamo due modi di fare NER in italiano, con un prompt a un LLM oppure addestrando un modello.

## 2. The problem

**Cosa mostra.** Il compito, i due approcci e la domanda.

- **NER**: trovare i nomi propri in un testo e dire di che tipo sono. I tipi sono quattro (in elenco): PER persone, LOC luoghi, ORG organizzazioni, MISC tutto il resto (opere, eventi, programmi...). MISC è definito per esclusione ed è il tipo più difficile per tutti.
- **Schema BIO**: ogni token riceve un'etichetta; `B-` apre un'entità, `I-` la continua, `O` sta fuori. La valutazione è **per entità**, non per token: un'entità è giusta solo se inizio, fine e tipo coincidono.
- **Two paradigms**: prompting (si descrive il compito a parole, con zero o pochi esempi) contro fine-tuning (si addestra un encoder su dati annotati).
- **The question**: quanto vale l'addestramento *in-domain* (sugli stessi dati e con le stesse convenzioni del test) rispetto al prompting, e il divario regge a un'analisi statistica e degli errori?
- **Research questions** (con il punto interrogativo): quanto è difficile il compito per il prompting, quanto aggiunge il fine-tuning, se il divario regge senza MISC, quanti dati servono, se i due approcci sbagliano le stesse cose.

**Messaggio.** Non vogliamo solo dire chi vince, ma *perché* e quanto è solido il risultato.

**Domanda probabile.** "Cosa vuol dire in-domain?" Addestrato su dati della stessa fonte e con le stesse regole di annotazione del test (frasi diverse, stesso corpus). Il contrario è out-of-domain, come `osiria`.

## 3. Data: Italian WikiNEuRal

**Cosa mostra.** Il dataset e i controlli fatti.

- **Silver standard**: annotato in modo semi-automatico da Wikipedia. È grande, ma ha rumore e convenzioni proprie.
- **Tabella degli split**: `train_it` (88.400 frasi) per addestrare, `val_it` (11.050, ne usiamo 2.000) per fermare l'addestramento, `test_it` (11.069, ne campioniamo 500 a caso con seed 42) per misurare.
- **Benchmark**: 500 frasi, 1.014 entità; poche ORG (77), quindi l'F1 su ORG è rumoroso.
- **Checks**: nessuna frase del test nel training o nella validazione; i prompt sono stati congelati prima di guardare il test; il checkpoint si sceglie solo sulla validazione.
- **Noisy gold**: errori nel gold (2 MISC che iniziano con `I-`, 5 coppie di entità adiacenti che dovrebbero essere una sola). Anche un sistema perfetto non supererebbe circa 0,993.

**Messaggio.** Il test non è stato toccato per nessuna scelta: i numeri sono onesti. Differenze di uno o due decimi di punto non sono interpretabili per via del rumore.

**Domanda probabile.** "Perché solo 500 frasi?" Per le quote gratuite delle API degli LLM; sono un campione casuale, e anche le prime 300 lo sono.

## 4. The systems compared

**Cosa mostra.** I sei sistemi.

- **Due LLM con prompt**: Gemini 3.1 Flash Lite e gpt-oss-120b su Groq, in zero-shot (solo istruzioni) e few-shot (istruzioni più 8 esempi). Groq solo su 300 frasi (asterisco: quota di 200.000 token al giorno).
- **BERT italiano addestrato da noi** (`dbmdz/bert-base-italian-cased`, 3 seed), in grassetto perché è il nostro modello principale.
- **Due BERT pubblici già fine-tuned per la NER**, scaricati da Hugging Face: `nickprock` e `osiria`. Non li abbiamo addestrati noi; servono da riferimento esterno.
- **XLM-RoBERTa**, un secondo encoder (multilingue) addestrato da noi con lo stesso protocollo, 2 seed.

**Messaggio.** Stessi prompt, temperatura 0 e stessa funzione di valutazione per tutti: il confronto è controllato.

**Domande probabili.** "nickprock e osiria sono fine-tuned?" Sì, da altri: `nickprock` (dichiara WikiNEuRal, scheda poco chiara), `osiria` (altri dati). "Perché due seed per XLM-R?" Ogni run dura circa 50 minuti sulla nostra GPU.

## 5. Method: from the answer to F1

**Cosa mostra.** Come si arriva da una risposta a un numero, per i due approcci.

- **Prompting**: l'LLM risponde con un JSON di entità (`text`, `type`). Un allineatore deterministico ritrova ogni entità tra i token della frase e la trasforma in tag BIO. Le entità che non si ritrovano (testo modificato o sovrapposto) si scartano e si contano: meno dell'1,6%. Nessun JSON invalido.
- **Fine-tuning**: 4 epoche, learning rate 3e-5, batch 32, early stopping sulla validazione, 3 seed. Una run completa dura circa 25 minuti su una RTX 4060.
- **Metrics**: F1 esatta per entità (con `seqeval`), più tre varianti: senza MISC, match parziale (basta un token in comune), solo confini (tipo ignorato).
- **Uncertainty**: bootstrap accoppiato (2.000 ricampionamenti delle frasi, gli stessi per tutti i sistemi) più la deviazione standard tra i seed.

**Messaggio.** Alla fine tutti i sistemi producono gli stessi tag BIO e passano per la stessa funzione: è questo che rende il confronto equo.

**Domande probabili.** "Cos'è il bootstrap accoppiato?" Si estraggono a caso 500 frasi con reinserimento, si calcola la differenza di F1 tra due sistemi sulle *stesse* frasi, si ripete 2.000 volte: il 2,5° e il 97,5° percentile danno l'intervallo al 95%. Se non contiene lo zero, la differenza è significativa. "Scartare le entità non favorisce gli LLM?" Sì, un poco; è dichiarato, e riguarda meno dell'1,6% delle entità.

## 6. Main results

**Cosa mostra.** Il risultato principale sulle 500 frasi.

- **Tabella**: F1 esatta e intervallo al 95% di ogni sistema. La riga in rosso è il nostro BERT, il migliore: **0,970** (media di 3 seed, deviazione standard 0,0025).
- **Nota sotto la tabella**: cos'è la F1. È la media armonica di precision (quante delle entità predette sono giuste) e recall (quante delle entità del gold sono state trovate); va da 0 a 1, più alta è meglio.
- **Punti sotto**:
  - contro `nickprock`: +0,2 punti, intervallo [−0,3; +0,8]: contiene lo zero, quindi **parità statistica**;
  - contro Gemini: +5,7 (few-shot) e +6,6 (zero-shot), significativi;
  - la variabilità tra i seed (0,0025) è dieci volte più piccola dei divari.

**Messaggio.** Il nostro BERT è alla pari con il miglior modello pubblico e batte il prompting di circa 6 punti.

**Domanda probabile.** "Perché osiria è così in basso (0,877)?" Stesso tipo di modello, ma addestrato su altri dati: ha imparato convenzioni diverse. È la prova che conta *su quali dati* si fa il fine-tuning (vedi slide 7).

## 7. Where the gap opens: half of it is MISC

**Cosa mostra.** Dove si concentra il divario.

- **Prima tabella**: il divario tra il nostro BERT e gli altri, in punti di F1 (più alto = più vantaggio per il fine-tuning). Con tutti i tipi è +6,6 e +5,7 su Gemini; **togliendo MISC scende a +3,6 e +3,0**, cioè si dimezza. Su `nickprock` resta nullo.
- **Seconda tabella**: F1 per tipo (più alto è meglio; in grassetto il migliore di ogni colonna, che è sempre il nostro BERT). Su PER tutti sono quasi perfetti; il prompting perde su LOC e ORG e crolla su MISC (0,636 contro 0,882).

**Messaggio.** La parte difficile non è la conoscenza del mondo ma la **convenzione di annotazione**: cosa questo dataset considera "altro". Gli LLM assegnano MISC molto più spesso del gold (precision su MISC tra 0,44 e 0,60).

**Domanda probabile.** "Allora gli LLM sbagliano?" Spesso hanno una lettura sensata, ma diversa dalle regole del dataset: Umbriel (una luna di Urano) è LOC per il gold e MISC per Gemini.

## 8. How much do the examples help?

**Cosa mostra.** Quanto guadagna il few-shot (8 esempi nel prompt) sullo zero-shot.

- **Tabella**: il guadagno in punti con intervallo al 95% (più alto = gli esempi aiutano di più; se l'intervallo contiene lo zero, il guadagno non è chiaro). Le due righe di Gemini sono la stessa misura su due insiemi: tutte le 500 frasi (+0,9, significativo) e le stesse 300 frasi di Groq (+0,5, non significativo). Groq guadagna +2,0 (in grassetto, il guadagno maggiore).
- **Punti**: gli esempi aiutano poco Gemini; su Groq, il modello più debole, l'effetto è maggiore (a parità di frasi circa quattro volte quello di Gemini); il prompt di Gemini passa da 226 a 571 token; abbiamo usato un solo campione di esempi.

**Messaggio.** Ipotesi, non conclusione: gli esempi aiutano soprattutto il modello più debole.

**Domanda probabile.** "Perché due righe per Gemini?" La riga sulle 300 frasi serve a confrontarlo con Groq a parità di frasi.

## 9. Does the gap depend on the prompt?

**Cosa mostra.** La verifica di robustezza (Sezione 5.7 della relazione): il divario di 6 punti potrebbe dipendere da un prompt scritto male?

- **Tabella**: F1 di ogni formulazione del prompt sulle prime 300 frasi, per i quattro casi (Gemini e Groq, zero-shot e few-shot). In grassetto la formulazione migliore di ogni colonna. Le varianti sono tre parafrasi (la 3 è un prompt minimo), il JSON indentato invece che compatto e una ripetizione identica del prompt originale. "–" = non eseguita per la quota.
- **Punti**:
  - i due righelli: la dispersione tra i seed del BERT (max − min 0,010) e il divario dal prompt few-shot di base (0,067);
  - la dispersione tra le formulazioni: Groq zero-shot 0,039 (dal prompt minimo, −2,2, alla parafrasi 2, +1,7), Gemini 0,016;
  - con gli 8 esempi le parafrasi spostano il risultato di al massimo 1,2 punti;
  - un prompt peggiore costa fino a 2 punti, il migliore guadagna al massimo 1,7: il BERT resta avanti di almeno 6,5 punti.

**Messaggio.** Il prompt conta più di quanto mostri una singola run, ma nessuna formulazione si avvicina al fine-tuning. Gli esempi rendono il prompt molto più stabile.

**Domande probabili.** "A cosa serve la ripetizione?" Stesso prompt rieseguito due mesi dopo: Groq dà 0,884 contro 0,886, quindi il modello non è cambiato e il rumore tra due esecuzioni è di pochi decimi. "Avete provato un altro ordine degli esempi?" Era previsto, ma non eseguito per la quota; è dichiarato tra i limiti.

## 10. How much data is needed? The learning curve

**Cosa mostra.** L'F1 del BERT addestrato su quantità crescenti di frasi, da 500 a 88.400 (scala logaritmica), media e deviazione standard su 3 seed; le linee orizzontali sono Gemini zero-shot, Gemini few-shot e `nickprock`.

- con circa 3.000 frasi il BERT supera Gemini zero-shot, con circa 3.700 il few-shot;
- a 44.000 frasi è a 0,2 punti da `nickprock`;
- da 44.000 a 88.400 guadagna solo mezzo punto: la curva si è appiattita.

**Messaggio.** Non serve tutto il dataset: bastano 3.000–4.000 frasi annotate (il 3–4% del training) per battere il prompting.

**Domanda probabile.** "Gli iperparametri sono ottimizzati per ogni dimensione?" No, sono gli stessi per tutte: così si confrontano le dimensioni, ma la curva è un limite inferiore per quelle piccole.

## 11. Does the advantage depend on the encoder?

**Cosa mostra.** Lo stesso addestramento ripetuto con un altro encoder, XLM-RoBERTa (multilingue), cambiando solo il modello di partenza.

- **Grafico**: F1 sulle 500 frasi; l'asse parte da 0,93 per vedere le differenze. A sinistra il BERT italiano (3 seed), a destra XLM-RoBERTa (2 seed); i pallini piccoli sono i singoli seed, il pallino grande con la barra è media ± deviazione standard; la linea tratteggiata è `nickprock` (0,967).
- **Punti**: XLM-RoBERTa fa 0,952, 1,7 punti sotto il BERT italiano (significativo) e 1,5 sotto `nickprock`; resta però sopra tutti i prompt (+4,9 e +4,0 su Gemini); senza MISC il vantaggio su Gemini few-shot scende a +1,2 e non è più significativo.

**Messaggio.** Il paradigma regge anche con un altro encoder, ma il margine dipende dal modello: il confronto principale è "questa pipeline con un BERT italiano contro il prompting", non una misura pura di fine-tuning contro prompting. Il valore 0,952 è un limite inferiore: il protocollo non era ottimizzato per XLM-RoBERTa e la validazione stava ancora salendo.

**Domanda probabile.** "Perché XLM-R va peggio?" Ipotesi: capacità divisa su un centinaio di lingue, tokenizer diverso per l'italiano, protocollo non ottimizzato per un modello due volte e mezzo più grande.

## 12. What the systems get wrong

**Cosa mostra.** L'analisi degli errori.

- **Grafico**: per ogni sistema, la composizione delle predizioni in percentuale: corrette, tipo sbagliato, confini sbagliati, confini e tipo sbagliati, entità in più (spurious, non presenti nel gold) e mancanti. Il nostro BERT e `nickprock` hanno un profilo quasi identico; gli LLM producono molte più entità in più.
- **Who finds the 1,014 gold entities**: 854 (84,2%) sono trovate da tutti e cinque i sistemi principali, 14 (1,4%) da nessuno (12 aggiungendo XLM-RoBERTa). Il BERT da solo recupera solo "Baja" e "California", che il gold spezza in due: un artefatto di annotazione, non conoscenza.

**Messaggio.** Il rumore del gold esiste ma non spiega i divari: gli errori sono soprattutto specifici di ciascun sistema. Le entità in più degli LLM sono in gran parte nomi comuni etichettati MISC.

## 13. Why fine-tuning wins

**Cosa mostra.** I tre meccanismi che spiegano il vantaggio.

- **Conventions**: il gold segue le scelte di chi ha annotato WikiNEuRal (cosa è MISC, se un titolo include l'articolo, se "isola di" fa parte del luogo). Un prompt non può codificarle in poche righe; un modello addestrato le impara dai dati.
- **Structural consistency**: un modello che etichetta i token produce sempre una sequenza BIO valida; un LLM produce testo libero, da interpretare e allineare.
- **Type calibration**: su PER, LOC e ORG il prompting conosce già la distinzione dal pre-training; il fine-tuning la affina vedendo esempi della convenzione locale.

Sotto: quando conviene il prompting (nessun dato annotato, dominio nuovo, entità che cambiano di continuo) e il costo (25 minuti di addestramento, 40 secondi di inferenza su CPU; in un dominio nuovo il costo vero sarebbero le ore di annotazione).

**Messaggio.** Il fine-tuning non vince perché "sa di più", ma perché ha visto le regole del gioco.

## 14. Limitations

**Cosa mostra.** I limiti dichiarati, da avere pronti per le domande.

- il confronto tra famiglie non è controllato in tutto (architetture, dati, quote e parsing diversi);
- `nickprock` ha una scheda poco chiara: dati incerti e possibile sovrapposizione con il test;
- un solo campione di esempi few-shot; le varianti di prompt solo su 300 frasi;
- gli intervalli coprono solo la variabilità delle frasi; i confronti multipli non sono corretti;
- il benchmark contiene solo frasi con entità, quindi la precision è ottimistica;
- gold silver e incoerente, con un tetto di F1 intorno a 0,993;
- l'encoder è pre-addestrato su Wikipedia, la stessa fonte di WikiNEuRal;
- 3 seed, iperparametri fissi, un solo encoder aggiuntivo.

**Messaggio.** Conosciamo i limiti e li abbiamo dichiarati: nessuno di questi rovescia il risultato principale.

## 15. Conclusions

1. **Il fine-tuning in-domain vince, ma non per conoscenza**: 0,970 contro 0,912 del miglior prompt; metà del divario è MISC, cioè convenzioni di annotazione.
2. **Servono pochi dati**: 3.000–4.000 frasi battono il prompting, la curva si appiattisce dopo 44.000.
3. **Il livello dipende dall'encoder**: XLM-RoBERTa resta sopra i prompt ma 1,7 punti sotto il BERT italiano; il paradigma regge, il margine si riduce.
4. **La formulazione del prompt non è la spiegazione**: sposta gli LLM di qualche punto, mai vicino al fine-tuning.
5. **La scelta è pratica**: prompting senza dati e su domini nuovi; fine-tuning con convenzioni stabili, formato rigido e inferenza locale.
