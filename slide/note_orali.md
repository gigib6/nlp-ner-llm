# Note per l'esposizione

Durata prevista: **15 minuti di parlato, ~17–18 effettivi, tetto 20**. 15 slide: ogni voce dice cosa dire, non cosa leggere, perché i numeri sono già sulla slide. Le slide 6–12 sono quelle che possono allungarsi: se il tempo sale, tagliare lì.

| # | Slide | Tempo | Cosa dire |
|---|---|---|---|
| 1 | Copertina | 20 s | Presentazione, titolo, autori. Una frase sul tema: due modi di fare NER, stesso benchmark. |
| 2 | Il problema | 70 s | Definire il NER e il BIO in 20 secondi. Poi il punto: il confronto è spesso fatto in modo non controllato; noi lo rendiamo controllato. Enunciare le cinque RQ. |
| 3 | Dati | 60 s | WikiNEuRal è silver, costruito da Wikipedia. 500 frasi, 1.014 entità. Sottolineare i controlli: zero sovrapposizione, prompt congelati. Il gold ha rumore: tetto 0,993. |
| 4 | Sistemi | 45 s | Cinque sistemi principali più XLM-R. Groq su 300 frasi per quota. Stessa funzione di valutazione per tutti. |
| 5 | Metodo | 60 s | Due colonne: gli LLM producono testo, va parsato e allineato; il BERT produce BIO direttamente. Ricordare bootstrap accoppiato e 3 seed. |
| 6 | Risultati | 75 s | Il numero centrale: 0,970 contro 0,912. Parità con nickprock, differenza significativa con i prompt. La ds tra seed è 0,0025: molto più piccola dei divari. |
| 7 | Divario e MISC | 90 s | Due passaggi: togliendo MISC il divario si dimezza; per tipo, PER è quasi risolto da tutti e il buco è LOC, ORG e soprattutto MISC, dove gli LLM sovra-predicono. È la slide dell'interpretazione. |
| 8 | Few-shot | 50 s | Gli esempi aiutano poco e dipendono dal modello. Un solo campione: cautela. |
| 9 | Curva | 80 s | Descrivere la forma: verticale, poi incrocio con i prompt a 3.000–3.700 frasi, poi plateau a 44.000. Chiudere sul messaggio pratico: non serve l'intero dataset. |
| 10 | Encoder | 80 s | Stesso protocollo, cambia solo il modello: XLM-R 0,952 contro 0,970. Il paradigma regge, il margine si riduce; senza MISC il vantaggio su few-shot non è significativo. 0,952 è un limite inferiore. |
| 11 | Errori | 70 s | Il profilo del BERT è quasi sovrapposto a nickprock; gli LLM producono molte entità in più. L'1,4% non trovato da nessuno scende all'1,2% con XLM-R. Il rumore non spiega i divari. |
| 12 | Meccanismi | 80 s | Tre meccanismi: convenzioni, coerenza strutturale, calibrazione. Chiudere con quando conviene il prompting e con il costo (25 min di training, 40 s di inferenza). |
| 13 | Limiti | 50 s | Non leggere tutti: citare confronto non controllato, un solo campione few-shot, gold silver, un solo encoder aggiuntivo. |
| 14 | Conclusioni | 70 s | Quattro punti, uno per frase. Chiudere sul messaggio: il fine-tuning impara convenzioni, non conoscenza. |
| 15 | Chiusura | 10 s | Ringraziare e aprire le domande. |

Totale parlato: **~15 minuti**. Il margine fino a 20 serve per le pause, i passaggi sulle figure e le domande di chiarimento a metà esposizione.

## Domande probabili

- **«Quanto è significativo il vantaggio?»** +5,7 e +6,6 con IC bootstrap che non includono lo zero; +0,2 su nickprock è parità.
- **«Perché non avete corretto il gold?»** Per restare confrontabili con gli altri lavori su WikiNEuRal; il tetto stimato è 0,993.
- **«Il fine-tuning ha solo più dati?»** No: la curva mostra che 3–4k frasi bastano, e il guadagno resta a parità di encoder. È la convenzione appresa.
- **«XLM-R indebolisce la tesi?»** La ridimensiona in parte: il paradigma resta superiore, ma il livello assoluto dipende dall'encoder. Va detto apertamente.
- **«Perché non un modello più grande?»** Non separa paradigma e dimensione; è dichiarato tra i limiti. Il confronto è tra pipeline praticabili.
- **«I prompt sono robusti?»** Studio previsto nella sezione 5.7, non ancora incluso; un solo campione di esempi è un limite dichiarato.
- **«Come avete gestito le quote?»** Gemini 500 richieste/giorno, Groq 200k token/giorno su 300 frasi; ripresa automatica delle run.

## Se il tempo stringe (10 minuti)

Mantenere: **1, 2, 3, 6, 7, 9, 10, 14, 15**.

Saltare o accorpare: 4 (i sistemi si nominano a voce), 5 (metodo nel discorso), 8, 11 (basta «l'1,4% non è trovato da nessuno»), 12 (un meccanismo solo, le convenzioni), 13 (due limiti citati a voce).
