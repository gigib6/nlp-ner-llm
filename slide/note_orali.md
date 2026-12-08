# Note per l'esposizione

Durata prevista: **16–18 minuti**, 22 slide. Ogni voce indica cosa dire, non cosa leggere: i numeri sono già sulla slide.

| # | Slide | Tempo | Cosa dire |
|---|---|---|---|
| 1 | Copertina | 20 s | Presentazione, titolo, autori. Una frase sul tema: due modi di fare NER, stesso benchmark. |
| 2 | Il problema | 50 s | Definire il NER e il BIO in 20 secondi. Poi il punto: il confronto è spesso fatto in modo non controllato; noi lo rendiamo controllato. Enunciare le cinque RQ. |
| 3 | Dati | 50 s | WikiNEuRal è silver, costruito da Wikipedia. 500 frasi, 1.014 entità. Sottolineare i controlli: zero sovrapposizione, prompt congelati. Il gold ha rumore: tetto 0,993. |
| 4 | Sistemi | 40 s | Cinque sistemi principali più XLM-R. Groq su 300 frasi per quota. Stessa funzione di valutazione per tutti. |
| 5 | Metodo | 50 s | Due colonne: gli LLM producono testo, va parsato e allineato; il BERT produce BIO direttamente. Ricordare bootstrap accoppiato e 3 seed. |
| 6 | Risultati | 60 s | Il numero centrale: 0,970 contro 0,912. Parità con nickprock, differenza significativa con i prompt. La ds tra seed è 0,0025: molto più piccola dei divari. |
| 7 | Barre | 30 s | Visualizzare il salto. BERT e nickprock in alto, i prompt 6 punti sotto. La barra è troncata a 0,85: dirlo. |
| 8 | Senza MISC | 50 s | Togliendo MISC il divario si dimezza. Questa è la slide chiave dell'interpretazione: metà del vantaggio è convenzione, non conoscenza. |
| 9 | Per tipo | 50 s | PER è quasi risolto da tutti. Il divario si apre su LOC, ORG e soprattutto MISC. Gli LLM sovra-predicono MISC. |
| 10 | Few-shot | 40 s | Gli esempi aiutano poco e dipendono dal modello. Un solo campione: cautela. |
| 11 | Curva | 50 s | Descrivere la forma: verticale, poi incrocio con i prompt, poi plateau. Media ± ds su 3 seed. |
| 12 | Tre regimi | 50 s | Il messaggio pratico: 3.000–3.700 frasi per battere il prompting, 44.000 per il plateau. Raddoppiare i dati costa il doppio per mezzo punto. |
| 13 | Encoder | 40 s | Stesso protocollo, cambia solo il modello. XLM-R 0,952 contro 0,970 del BERT italiano. |
| 14 | XLM-R | 50 s | Il paradigma regge (sopra i prompt), ma il margine si riduce. Senza MISC il vantaggio su Gemini few-shot non è significativo. |
| 15 | Perché XLM-R | 40 s | Tre ipotesi in ordine di plausibilità. 0,952 è un limite inferiore: validazione non satura. |
| 16 | Robustezza dei prompt | 45 s | La mia parte. Domanda: il divario dipende da come è scritto il prompt? Varianti sulle stesse 300 frasi; si confronta la distanza tra la variante migliore e la peggiore con due righelli: la ds tra seed del BERT (0,005) e il divario (0,067). Risultato: su Groq zero-shot le cinque formulazioni vanno da 0,844 (prompt minimo) a 0,883 (parafrasi 2), quindi 3,9 punti; su Gemini 1,5 punti finora. Il prompt conta: un prompt povero perde fino a 2 punti. Ma il migliore guadagna al massimo 1,7 punti sul nostro, e nessuna formulazione arriva a meno di 7 punti dal BERT: il divario non dipende dalla formulazione. Citare l'effetto sull'allineatore (assenti da 2 a 18 con il prompt minimo). [Completare con la parafrasi 3 di Gemini e la ripetizione.] |
| 17 | Errori | 45 s | Il profilo del BERT è quasi sovrapposto a nickprock; gli LLM producono molte entità in più; osiria sbaglia i confini. |
| 18 | Gold | 45 s | L'1,4% non trovato da nessuno scende all'1,2% con XLM-R. Il rumore non spiega i divari. Tetto 0,993. |
| 19 | Meccanismi | 50 s | Tre meccanismi: convenzioni, coerenza strutturale, calibrazione. Chiudere con quando conviene il prompting. |
| 20 | Costi | 30 s | BERT: 25 min di training, 40 s di inferenza su CPU. Prompting: zero training ma quote e latenza. Il costo vero è l'annotazione. |
| 21 | Limiti | 40 s | Non leggere tutti: citare confronto non controllato, un solo campione few-shot (la robustezza alla formulazione è misurata, ma su poche varianti), gold silver, un solo encoder aggiuntivo. |
| 22 | Conclusioni | 60 s | Quattro punti, uno per frase. Chiudere sul messaggio: il fine-tuning impara convenzioni, non conoscenza; poi ringraziare e aprire le domande. |

## Domande probabili

- **«Quanto è significativo il vantaggio?»** +5,7 e +6,6 con IC bootstrap che non includono lo zero; +0,2 su nickprock è parità.
- **«Perché non avete corretto il gold?»** Per restare confrontabili con gli altri lavori su WikiNEuRal; il tetto stimato è 0,993.
- **«Il fine-tuning ha solo più dati?»** No: la curva mostra che 3–4k frasi bastano, e il guadagno resta a parità di encoder. È la convenzione appresa.
- **«XLM-R indebolisce la tesi?»** La ridimensiona in parte: il paradigma resta superiore, ma il livello assoluto dipende dall'encoder. Va detto apertamente.
- **«Perché non un modello più grande?»** Non separa paradigma e dimensione; è dichiarato tra i limiti. Il confronto è tra pipeline praticabili.
- **«I prompt sono robusti?»** Sezione 5.7: tre parafrasi, formato JSON indentato, ordine degli esempi e una ripetizione, sulle stesse 300 frasi. La distanza tra varianti va confrontata con la ds tra seed (0,005) e con il divario (0,067). [Completare il 9 con il numero e la conclusione.]
- **«Perché solo 300 frasi?»** La quota gratuita: Gemini 500 richieste al giorno, Groq 200.000 token. Sono le stesse 300 frasi su cui ci sono tutti i sistemi, compreso Groq, e su queste abbiamo ricalcolato anche i righelli.
- **«Che cosa misura la ripetizione del base?»** Lo stesso prompt eseguito due volte a temperatura 0: dice quanto varia il risultato senza cambiare niente. Le varianti si leggono al netto di quella variabilità.
- **«E se il modello è cambiato da ottobre?»** Le run base sono di inizio ottobre, le varianti di dicembre. Un aggiornamento del fornitore si confonderebbe con l'effetto del prompt: la ripetizione del base serve anche a stimarlo.
- **«Perché con la parafrasi 1 aumentano le entità assenti?»** Non chiede il testo «esatto come compare nella frase»: il modello riscrive di più e l'allineatore non ritrova il testo. Una parte della differenza tra varianti è conversione dell'output, non riconoscimento delle entità.
- **«Una variante migliore del prompt base cambia le conclusioni?»** Solo se il guadagno si avvicina al divario di 6,7 punti; con 300 frasi, differenze sotto il punto non sono distinguibili (intervallo di una singola run ±2,5 punti).
- **«Come avete gestito le quote?»** Gemini 500 richieste/giorno, Groq 200k token/giorno su 300 frasi; ripresa automatica delle run.

## Se il tempo stringe (10 minuti)

Mantenere: 1, 2, 3, 4, 6, 8, 11, 12, 14, 16, 19, 22.
Saltare o accorpare: 5 (metodo nel discorso), 7 (le barre), 10, 13 (basta il numero), 15, 17, 18, 20, 21.
