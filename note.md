# Note progetto NER con LLM

## Obiettivi e scadenze
- Progetto: punto xii (prompting di LLM su NER in italiano), approvato dal docente il 5 ottobre. Richiesta del docente: tutti gli esperimenti previsti, risultati su un benchmark di riferimento, discussione di errori e differenze tra i sistemi
- Appello 27 ottobre. Relazione (almeno 10 pagine) da inviare entro il 20 ottobre; stop esperimenti il 16 ottobre; iscrizione su Almaesami entro il 26 ottobre; fallback appello 17 dicembre
- Checkpoint del 13 ottobre già soddisfatto (pipeline, due prompt valutati, modello fine-tuned individuato): confermo il 27 ottobre
- Altri esami: 27 novembre (Social Network Analysis, di gruppo), cybersecurity il 22/23 dicembre, gennaio Distributed Software Systems
- Setup: Python 3.14, shell fish, venv in .venv, librerie in requirements.txt, repo locale nlp-ner-llm
- Appello 17 dicembre (deciso l'11 ottobre; non più il 27 ottobre). Relazione (almeno 10 pagine) da inviare entro il 10 dicembre; iscrizione su Almaesami per il 17 dicembre da verificare. Esperimenti principali già completati a inizio ottobre; nuovo stop agli esperimenti a fine ottobre o metà novembre
- Altri esami: 27 novembre (Social Network Analysis, di gruppo), cybersecurity il 22/23 dicembre, gennaio Distributed Software Systems

## Metodo (da dichiarare nella relazione)
- Prompt sviluppati su un dev set di 50 frasi da val_it (seed 7, data/dev_subset.jsonl). Esempi few-shot da train_it. Il test (500 frasi) solo per le run finali con prompt congelati. Le 10 frasi del test viste il 5 ottobre erano solo un'esplorazione del formato
- Il dev set è troppo piccolo per decidere: Gemini few-shot sul dev sembrava +2.3 punti, sul test no (+0.5 su 300 frasi, +0.9 su 500)
- Frase in input agli LLM: token uniti da spazio. Temperatura 0. JSON compatto su una riga
- Gemini: gemini-3.1-flash-lite (15 RPM, 500 RPD). Scartato gemini-3.8-flash: 5 RPM e 20 richieste al giorno (anche gli altri Flash hanno lo stesso limite)
- Groq: openai/gpt-oss-120b, reasoning_effort low. Limiti: 30 RPM, 1K RPD, 8K TPM, 200K token al giorno (il limite stringente è sui token). Pausa 7 s per il few-shot. Stesse quote per gpt-oss-20b e qwen3.8-27b (non usati)
- Groq valutato sulle prime 300 frasi (zero-shot) e sulle prime 300 (few-shot); Gemini su 500. I confronti tra sistemi si fanno sulle stesse frasi (opzione --n)
- Il 503 di Gemini (sovraccarico server) ha interrotto una run: esegui.py ora riprova su errori 5xx e di rete; le risposte sono salvate una per una e le run riprendono da dove si erano fermate

## Dataset
- WikiNEuRal (Babelscape/wikineural), split test_it: 11069 frasi, ~28 token/frase, 88% dei token è O. Campi: tokens, ner_tags, lang
- Tag BIO: 0=O, 1=B-PER, 2=I-PER, 3=B-ORG, 4=I-ORG, 5=B-LOC, 6=I-LOC, 7=B-MISC, 8=I-MISC (verificato su esempi: 3=ESA, Rai, Sony; 7=titoli di opere, programmi TV, missioni)
- Annotazione semi-automatica (da verificare nella scheda del dataset e citare): rumore nel gold
- Rumore del gold osservato:
  - 2 entità MISC con tag I- senza B- (id 3510 "Bibbia", id 1964 "Guinness dei primati"); seqeval le conta come entità valide
  - Titoli annotati solo nella prima parola ("Lo", "I", "Prima": ID 9195 "Lo squalo ( Jaws )", ID 5168, ID 3432)
  - Confini incoerenti sui prefissi: "isola di Zanzibar" e "fiume Tago" annotati senza prefisso; "castello di Clearwell", "massacro di Nanchino", "isola di Salina" (dev) con il prefisso
  - "Peter Pan", "Regan", "RAM", "Aeroporto Internazionale Julius Nyerere", "Stadio Olimpico": tipo ambiguo
- MISC molto eterogenea (opere, programmi, missioni): tipo più difficile per tutti i sistemi
- Tutte le frasi del sottoinsieme contengono almeno un'entità: non misuro le entità inventate su frasi senza entità (limite da discutere)

## Sottoinsiemi
- Test: 500 frasi, seed 42, ordine casuale (ogni prefisso, per esempio le prime 300, è a sua volta un campione casuale). Indici in src/indici_sottoinsieme.json, dati in data/test_subset.jsonl
- Conteggi (500 frasi): LOC 452, PER 363, MISC 120, ORG 77 (1012 entità con tag B-; 1014 per seqeval). Prime 300: LOC 262, PER 223, MISC 71, ORG 53 (609 entità)
- ORG poco frequente: F1 per tipo rumoroso
- Dev: 50 frasi da val_it (seed 7)
- Esempi few-shot: 8 da train_it (2 per tipo, seed 11, frasi di 8-25 token) in src/esempi_few_shot.json. Filtro dichiarato: ogni entità deve iniziare con maiuscola o cifra (la prima selezione includeva un esempio rumoroso: "Resistenza" e "francese" come MISC separati)

## Prompt
- zero_shot (v2, congelato): 4 tipi (PER, LOC, ORG, MISC), descrizione di MISC scritta da me in base agli esempi visti, output JSON con campi text e type
- few_shot (v1, congelato): zero_shot + 8 esempi
- few_shot_regole: DA DECIDERE (zero_shot + 3 regole prudenti: solo nomi propri e titoli; titoli per intero con articolo; se un'entità ne contiene un'altra, solo la più esterna; sviluppo sul dev, poi test su 300 frasi con Gemini). Aspettativa: guadagno piccolo (per Gemini ignorare il tipo vale +3.3 punti, accettare confini approssimati +2.2)
- Token per frase (prompt + risposta): Gemini zero-shot 226+25, Gemini few-shot 571+25; Groq zero-shot 300+78, Groq few-shot 639+77

## Valutazione
- seqeval, F1 a livello di entità con match esatto (confini e tipo). Test della funzione: gold vs gold F1=1.0; tutto-O F1=0.0; senza MISC F1=1.0
- Versione senza MISC: MISC ignorata in gold e predizioni (nessuna chiamata in più)
- Match parziale (src/match_parziale.py): esatto; parziale = stesso tipo con confini sovrapposti; solo confini = tipo ignorato. Le tre metriche non sono additive
- Bootstrap (src/bootstrap.py): 2000 ricampionamenti di frasi, seed 0, test accoppiato; l'IC copre solo la variabilità delle frasi, non quella di prompt, modello o esecuzioni
- Regole di allineamento output LLM -> tag BIO (src/allinea.py): entità allineate nell'ordine in cui il modello le elenca, alla prima occorrenza libera; prima ricerca esatta, poi ignorando maiuscole/minuscole; le entità sovrapposte (testo presente, posizioni già occupate: annidamenti o doppio tipo) e le assenti (testo non presente) vengono scartate e contate a parte
- Un errore di copia nel parsing (secondo tentativo tolto) aveva dato F1 0.892 invece di 0.888: ricontrollare sempre le metriche dopo ogni modifica
- Non allineate: Groq zero-shot 300 frasi 10 (8 sovrapposte, 2 assenti); Gemini zero-shot 500 frasi 4 assenti; Gemini few-shot 300 frasi 2 assenti (da ispezionare). Le 2 assenti di Groq non sono inventate: ID 3432 ("Prima e Seconda guerra mondiale", il modello ricostruisce "Prima guerra mondiale", ellissi della coordinazione) e ID 6570 (token "Ba ' th" con spazi, il modello scrive "Ba' th"). Possibile variante tollerante agli spazi, da applicare a tutti i sistemi e riportare accanto alla regola attuale

## Modelli fine-tuned (Hugging Face)
- nickprock/bert-italian-finetuned-ner: dbmdz/bert-base-italian-cased. La scheda dice wiki_neural (4 tipi), ma il modello ha 33 etichette a grana fine (tagset MultiNERD + MISC): scheda non affidabile, dati di addestramento incerti, possibile sovrapposizione con il test (non verificabile). Usato con --mappa_misc: PER, LOC, ORG restano, tutto il resto diventa MISC (scelta da dichiarare come limite)
- osiria/bert-italian-cased-ner: etichette senza schema BIO (O, PER, LOC, ORG, MISC), convertite in BIO (token consecutivi con lo stesso tipo = una sola entità; limite: due entità adiacenti dello stesso tipo si fondono). Dalla scheda, addestrato su WikiNER e un dataset custom (non su WikiNEuRal): confronto più "fuori casa"
- Scartato: ZurichNLP/swissbert-ner (multilingue, cc-by-nc-4.0)
- Controllo di correttezza: F1 sui tag diretti = F1 della pipeline (0.967 e 0.877), tag -> JSON -> tag senza perdite (0 non allineate)
- Costo: 500 frasi in ~40 s su CPU, senza quote

## Risultati sul dev (50 frasi, solo per sviluppo)
- Gemini zero-shot: P 0.867, R 0.910, F1 0.888 (senza MISC 0.907; MISC 0.788)
- Gemini few-shot: P 0.902, R 0.920, F1 0.911 (senza MISC 0.923; MISC 0.848)
- Groq zero-shot: F1 0.820 (senza MISC 0.871; MISC 0.533)

## Risultati sul test: 500 frasi (match esatto, IC 95%)
| Sistema | P | R | F1 | Senza MISC | Parziale | Solo confini |
|---|---|---|---|---|---|---|
| BERT ft WikiNEuRal (s0) | 0.973 | 0.970 | 0.972 [0.961, 0.982] | 0.983 [0.974, 0.990] | 0.980 | 0.981 |
| nickprock (4 tipi) | 0.969 | 0.965 | 0.967 [0.956, 0.978] | 0.978 [0.968, 0.986] | 0.976 | 0.979 |
| Gemini few-shot | 0.900 | 0.925 | 0.912 [0.893, 0.931] | 0.951 [0.937, 0.965] | 0.934 | 0.944 |
| Gemini zero-shot | 0.887 | 0.920 | 0.903 [0.883, 0.923] | 0.946 [0.930, 0.960] | 0.925 | 0.936 |
| osiria | 0.857 | 0.897 | 0.877 [0.852, 0.898] | 0.901 [0.879, 0.920] | 0.926 | 0.907 |
- Per tipo (F1): nickprock PER 0.985, LOC 0.976, ORG 0.955, MISC 0.889; Gemini zero-shot PER 0.981, LOC 0.927, ORG 0.893, MISC 0.636; osiria PER 0.971, LOC 0.875, ORG 0.753 (P 0.642, R 0.909), MISC 0.714; BERT ft WikiNEuRal (s0) PER 0.986, LOC 0.981, ORG 0.974, MISC 0.891

## Risultati sul test: prime 300 frasi (tutti i sistemi sulle stesse frasi)
| Sistema | F1 (IC 95%) | Parziale | Solo confini |
|---|---|---|---|
| BERT ft WikiNEuRal (s0) | 0.974 [0.959, 0.985] | 0.982 | 0.982 |
| nickprock | 0.969 [0.955, 0.981] | 0.977 | 0.980 |
| Gemini few-shot | 0.903 [0.876, 0.928] | 0.929 | 0.937 |
| Gemini zero-shot | 0.898 [0.871, 0.923] | 0.924 | 0.934 |
| Groq few-shot | 0.886 [0.860, 0.911] | 0.919 | 0.928 |
| osiria | 0.870 [0.835, 0.901] | 0.915 | 0.905 |
| Groq zero-shot | 0.866 [0.838, 0.893] | 0.895 | 0.916 |
- Senza MISC (300 frasi): Gemini zero-shot 0.943, Gemini few-shot 0.949, Groq zero-shot 0.922, BERT ft WikiNEuRal 0.983
- Groq sulle prime 200: zero-shot 0.872 [0.835, 0.906], few-shot 0.893 [0.861, 0.923]; MISC 0.481 -> 0.557

## Confronti (differenze di F1, bootstrap accoppiato)
- Few-shot vs zero-shot: Gemini +0.5 su 300 (IC [-0.3, +1.3], non significativo), +0.9 su 500 (IC [+0.2, +1.7]); Groq +2.0 su 300 (IC [+0.8, +3.4]). Il few-shot aiuta di più il modello più debole; per Gemini il prompt costa 2,5 volte i token per meno di un punto
- Gemini vs Groq: zero-shot +3.2 [+1.3, +5.2]; few-shot +1.7 [-0.2, +3.6] (non significativo)
- nickprock vs Gemini (500 frasi): +6.4 (zero-shot) e +5.5 (few-shot); senza MISC +3.2 e +2.6: metà del divario sta in MISC. Anche ignorando il tipo, nickprock resta sopra di circa 3.5 punti
- nickprock vs osiria: +9.1 [+7.0, +11.5] (500), +9.9 [+6.9, +13.1] (300). Due BERT fine-tuned molto diversi: ipotesi non verificata, conta quanto i dati di addestramento seguono le convenzioni del test
- osiria alla pari con Groq e con Gemini zero-shot sulle 300 frasi; sulle 500 sotto Gemini di 2.7 e 3.6 punti (esatto), ma pari con il match parziale (0.926 vs 0.925, non testato col bootstrap)
- Per Gemini pesa di più il tipo (+3.3 ignorandolo, +2.2 con confini approssimati); per osiria pesano di più i confini (+4.9 contro +3.0)
- MISC resta il tipo più debole per tutti gli LLM (precision ~0.5); senza MISC tutti gli LLM stanno tra 0.92 e 0.95
- BERT ft WikiNEuRal vs prompting: +6.9 su Gemini zero-shot [+5.1, +8.8] e +5.9 su few-shot [+4.1, +7.7] (500 frasi); senza MISC +3.7 [+2.2, +5.3] e +3.1 [+1.7, +4.6]. Vs nickprock +0.4 [-0.1, +1.1]: parità statistica. Sulle 300 frasi: +10.8 vs Groq zero-shot e +8.8 vs Groq few-shot. Il vantaggio di nickprock è quindi riproducibile con un training in-domain documentato e senza sovrapposizione esatta col test

## Analisi degli errori (src/analisi_errori.py)
- Groq zero-shot, 300 frasi: 540 corrette, 40 in più rispetto al gold, 31 tipo sbagliato, 18 confini, 8 confini+tipo, 9 mancanti. Confusione dominante LOC -> MISC (13), poi LOC -> ORG (4), MISC -> PER (3), MISC -> ORG (3)
- Famiglie di errori degli LLM: (1) MISC su parole comuni o aggettivi (visigota, settimana santa, clinamen, anagrafe pubblica degli eletti); (2) convenzioni di confine del gold e titoli troncati, dove il modello è più sensato; (3) ambiguità di tipo
- nickprock, 500 frasi: 979 corrette, 12 tipo, 9 confini, 7 in più, 3 confini+tipo, 6 mancanti. Errori di confine da artefatti del modello (tag di luogo su "?" e su "e": "Port-Cros ?", "Maine e")
- BERT ft WikiNEuRal, 500 frasi: 984 corrette, 9 tipo, 8 confini, 7 in più, 3 confini+tipo, 6 mancanti. Profilo quasi identico a nickprock: stesse convenzioni apprese. Casi ambigui del gold (Regan, RAM); confini (Port-Cros ?, Maine e Loira); in alcuni casi il modello è più completo del gold (Lo squalo ( Jaws ) contro "Lo", Crist di Cynewulf contro "Crist")
- osiria, 500 frasi: 910 corrette, 60 in più (nomi comuni: partito, repubblica, elezioni), 51 confini, 31 tipo, 10 confini+tipo, 6 mancanti. LOC -> MISC (9), ORG -> MISC (5)
- Errori condivisi da tutti i sistemi (Regan, RAM, "I" MISC mancante): candidati a errori del gold

## Fine-tuning encoder su WikiNEuRal (src/addestra_ft.py)
- Modello: dbmdz/bert-base-italian-cased + testa di token classification a 9 tag BIO; addestrato su train_it (88.400 frasi), validazione su 2.000 frasi di val_it, test mai toccato
- Protocollo: max_len 384 (1 frase troncata su 88.400), primo subword etichettato e resto -100, batch 32, lr 3e-5, 4 epoche, warmup 10%, early stopping (patience 2) su F1 entità seqeval; bf16 su RTX 4060 da 8 GB
- Tempi: ~6,3 min/epoca di training + ~40 s di validazione; 25 min per il run completo; ~240 frasi/s
- Validazione (2.000 frasi): F1 0.937 -> 0.947 -> 0.950 -> 0.955 (epoche 1-4); migliore epoca 4, ancora in crescita
- Test 500: F1 0.972 [0.961, 0.982], senza MISC 0.983 [0.974, 0.990], parziale 0.980, solo confini 0.981; per tipo PER 0.986, LOC 0.981, ORG 0.974, MISC 0.891
- Bootstrap: vs nickprock +0.004 [-0.001, +0.011] (parità); vs Gemini zero +0.069 [+0.051, +0.088]; vs Gemini few +0.059 [+0.041, +0.077]; vs osiria +0.095 [+0.075, +0.119]. Senza MISC: vs nickprock +0.005 [-0.001, +0.012]; vs Gemini zero +0.037 [+0.022, +0.053]; vs Gemini few +0.031 [+0.017, +0.046]
- Prime 300: F1 0.974 [0.959, 0.985], parziale 0.982, solo confini 0.982; vs Groq zero +0.108 [+0.082, +0.135], vs Groq few +0.088 [+0.064, +0.111]
- Controlli di validità: 0 delle 500 frasi di test presenti in train_it o val_it; 0 frasi in comune train/val; 0 duplicati interni al train; 0 entità non allineate in inferenza
- Lettura: il modello eguaglia nickprock (0.972 vs 0.967) con un training in-domain documentato e senza sovrapposizione esatta col test; il vantaggio di nickprock è quindi spiegabile con l'addestramento supervisionato, non con un modello migliore. Rispetto al prompting +5,9/+6,9 punti, ma senza MISC il divario scende a +3,1/+3,7
- Caveat: una sola seed; pretraining BERT su Wikipedia italiana, stessa fonte di WikiNEuRal (overlap non verificabile); F1 validazione < test perché il test contiene solo frasi con almeno un'entità; gold rumoroso
- Prossimi passi: seed 1 e 2 (media ± ds); run a 6 epoche per la saturazione; curva F1 vs dimensione del training (500, 1k, 2k, 5k, 10k, 20k, 44k, 88k; sottoinsiemi annidati con subset_seed fisso, 3 seed)

## Cautele e limiti da dichiarare
- nickprock: vantaggio "in casa", scheda incoerente, possibile sovrapposizione train/test, mappatura a 4 tipi
- Confronti multipli a livello 95% (15 tra i sistemi a prompting, più quelli del fine-tuning): qualche intervallo è al limite (Gemini few-shot vs osiria su 300, zero-shot vs osiria su 500, zero vs few Gemini su 500); nessuna correzione per test multipli
- IC solo sulle frasi; una sola scelta di esempi few-shot (seed 11); una sola esecuzione per configurazione
- Gold semi-automatico e incoerente: il valore assoluto dell'F1 con match esatto ha un tetto
- Sottoinsieme senza frasi prive di entità: non misuro le entità inventate in quel caso
- Regole di allineamento (scarto di sovrapposte e assenti; secondo tentativo senza maiuscole) leggermente favorevoli ai modelli
- Confronto tra famiglie di sistemi non controllato (architettura, dati, conversione, quote)
- BERT ft: una sola seed (varianza del fine-tuning non ancora stimata); pretraining su Wikipedia italiana, stessa fonte del dataset (overlap non verificabile); F1 di validazione non confrontabile con il test (il val contiene anche frasi senza entità, il test no)
- Il confronto con nickprock ora è controllato: il nostro modello è addestrato su train_it documentato, con 0 sovrapposizioni esatte col test; resta non verificabile la sovrapposizione del pretraining

## Da fare
- [ ] Decidere se fare few_shot_regole (dev 50 frasi con Gemini, poi 300 frasi sul test); controllare che few_shot non cambi (stessa lunghezza del prompt prima e dopo la modifica di prompts.py)
- [ ] Campione manuale di errori (circa 60 casi: errore reale del modello, entità valida non annotata nel gold, ambiguità)
- [ ] Ispezionare le assenti di Gemini (4 su zero-shot 500, 2 su few-shot 300)
- [ ] Verificare nella scheda del dataset il metodo di annotazione e citarlo
- [ ] Iniziare la relazione (introduzione, dataset, metodo, valutazione non cambieranno più)
- [ ] Stop esperimenti il 16 ottobre; invio relazione entro il 20; iscrizione Almaesami entro il 26
- [ ] Dal 21 ottobre: ripasso del programma generale per le domande dell'orale

## Struttura della relazione
1. Introduzione e obiettivi
2. Dataset (WikiNEuRal, sottoinsiemi, rumore del gold)
3. Metodo: prompt, modelli, parsing e allineamento, modelli fine-tuned
4. Valutazione: match esatto e parziale, senza MISC, bootstrap
5. Risultati
6. Analisi degli errori
7. Discussione e limiti
8. Conclusioni



## 12 ottobre

- Errori condivisi (src/errori_condivisi.py, 500 frasi, 4 sistemi: Gemini zero/few, nickprock, osiria, match esatto): 855/1014 entità gold (84.3%) trovate da tutti; 143 (14.1%) da alcuni; 16 (1.6%) da nessuno. Indizio (limite inferiore) del rumore del gold, non una stima: la maggior parte degli errori è specifica dei sistemi
- Casi non trovati da nessuno: Regan, RAM, "Lo"/"squalo" (ID 9195), "I", Maine, Slávičie, Crist, Brasile, "Ray-Ban"/"Aviator" (ID 4563), Sarmati/Iazigi, "Baja"/"California" (ID 9038), Mitridate. In tre frasi il gold sembra spezzare un nome in due entità adiacenti dello stesso tipo (ipotesi: tag B- B- invece di B- I-; da verificare con src/controlla_b_consecutivi.py)
- Decisione: niente analisi manuale degli errori; sostituita da analisi automatica (categorie, confusione, match parziale, errori condivisi)
- Progetto in gruppo con un'altra persona
- Coppie di entità adiacenti dello stesso tipo nel gold (B- B-, src/controlla_b_consecutivi.py, 500 frasi): 5 coppie (ID 9195 Lo|squalo, 9295 Mondiali|2006, 5539 Nord|Europa, 4563 Ray-Ban|Aviator, 9038 Baja|California), tutte plausibilmente un'unica entità. Tetto di F1 per un sistema ideale con lettura naturale ~0.993 (stima: 5 coppie = 5 predizioni in più e 10 entità gold mancanti su 1014); effetto di circa mezzo punto, non spiega i divari tra sistemi
- Mantenere il gold com'è (nessuna correzione), citare come esempio di rumore

## Regole d'esame (dal programma ufficiale del corso)
- Due modalità: (a) progetto approvato dal docente + relazione di almeno 10 pagine, discussa all'orale con qualche domanda generale sul programma; (b) colloquio classico con almeno 3 domande
- Per il massimo dei voti la relazione deve contenere **analisi critica del problema e della soluzione** e una **valutazione adeguata della soluzione**; all'orale contano chiarezza sui temi e terminologia corretta
- La relazione va inviata al docente **almeno 7 giorni prima dell'appello**: per il 17 dicembre la scadenza è il **10 dicembre**
- **Iscrizione obbligatoria** con procedura online (Almaesami): da fare appena possibile, non il giorno prima

## 6 novembre

- Errori condivisi ricalcolati includendo il BERT fine-tuned (src/errori_condivisi.py, 5 sistemi, 500 frasi): 854/1014 entità gold (84.2%) trovate da tutti; 14 (1.4%) da nessuno; distribuzione 0:14, 1:6, 2:25, 3:42, 4:73, 5:854. Rispetto ai 4 sistemi di ottobre (855 da tutti, 16 da nessuno) il modello supervisionato recupera solo 2 entità: "Baja" e "California" (ID 9038), che il gold separa in due LOC adiacenti. Il grosso delle entità che nessuno trova resta tale: non è rumore recuperabile con più supervisione, ma casi ambigui o errori del gold
- Il modello è l'unico a trovare 2 entità su 1014: nessun caso in cui un LLM batte tutti gli altri da solo. Conferma che il vantaggio del fine-tuning non sta nel recuperare entità rare, ma nella precisione su PER/LOC/ORG e in MISC
- Decisione sul protocollo: 3 seed su tutte le taglie; epoche decise dal run diagnostico a 6 epoche (in corso). Curva di apprendimento valutata sia su validazione (2000 frasi) sia sul test 500 del checkpoint migliore, con selezione solo su validazione
- **La griglia non parte in notturna**: su richiesta, si lancia domani 7 novembre. Stasera si conclude solo il run diagnostico a 6 epoche, si annotano i risultati e si spegne la GPU

## Piano per la consegna (aggiornato al 6 novembre)
Deadline confermate: relazione entro il **10 dicembre**, appello **17 dicembre**. Stop esperimenti: **metà novembre**. Il "Da fare" sopra è storico (date di ottobre): questo è il piano operativo aggiornato.

### Decisioni sul protocollo (delegate, 6 novembre)
- **Seed**: 3 seed (0, 1, 2) su tutte le taglie, così ogni punto della curva ha media ± ds. Il seed 0 a 4 epoche resta come riferimento storico, ma la tabella finale usa lo stesso protocollo per tutti i seed
- **Epoche: 4** (deciso con il run diagnostico a 6 epoche del 6 novembre). Lo schedule a 6 epoche dà 0,939 → 0,946 → 0,949 → 0,952 → 0,954 → **0,955** (migliore epoca 6), quello a 4 epoche 0,937 → 0,947 → 0,950 → **0,955** (migliore epoca 4). Differenza finale +0,0001, cioè nulla: la validazione satura a ~0,955 e le due curve arrivano allo stesso punto. Con 4 epoche si risparmia un terzo del tempo per run (25 min contro 37), quindi la griglia scende a ~4-5 h. Il run a 6 epoche resta come ablazione sulla durata dell'addestramento da riportare in relazione (con l'avvertenza che a 6 epoche il migliore è l'ultimo checkpoint, quindi non c'è overfitting entro l'intervallo osservato)
- **Valutazione della curva**: F1 su validazione (2000 frasi, già calcolato a ogni epoca) **e** F1 sul test 500 del checkpoint migliore, perché è lo stesso benchmark dei baseline a prompting. Il test non viene usato per scegliere nulla: la selezione del checkpoint è solo su validazione
- **Costo stimato**: ~4-5 h (23 run residui; l'88.400 seed 0 è già fatto e il driver lo salta perché predizioni e stato sono stati copiati come `n88400_s0`). Fattibile in mezza giornata

### Esperimenti rimanenti
- [x] **Run a 6 epoche** (seed 0): F1 validazione 0,939 → 0,946 → 0,949 → 0,952 → 0,954 → 0,955 (migliore epoca 6, 37 min). Saturazione confermata: stesso F1 del run a 4 epoche (0,9551 contro 0,9552). Protocollo definitivo: **4 epoche**, 25 min per run
- [x] **Seed 1 e 2** al protocollo scelto (4 epoche): fatti nella griglia alla taglia 88.400. Test 500: 0,9719 / 0,9669 / 0,9698 → **0,9695 ± 0,0025** (P 0,9713 ± 0,0034, R 0,9678 ± 0,0023; senza MISC 0,9812 ± 0,0014; parziale 0,9784 ± 0,0015; confini 0,9801 ± 0,0006). Bootstrap sulla media dei 3 seed: vs nickprock +0,002 [−0,003; +0,008]; vs Gemini zero +0,066 [+0,048; +0,085]; vs few +0,057 [+0,040; +0,074]; vs osiria +0,093 [+0,073; +0,118]. Senza MISC: +0,003 / +0,036 / +0,030 / +0,080. Per tipo: PER 0,984 ± 0,002, LOC 0,980 ± 0,001, ORG 0,972 ± 0,004, MISC 0,882 ± 0,011
- [x] **Curva di scaling**: n = 500, 1k, 2k, 5k, 10k, 20k, 44k, 88.400; sottoinsiemi annidati (subset_seed 0), 3 seed, 4 epoche con early stopping. **Completata l'8 novembre 2026 alle 19:57** (23 run, ~2,5 h di GPU). Comando: `bash src/griglia_ft.sh 4`. Output: `risultati/griglia.csv`, `risultati/griglia_riassunto.csv`, `report/figura_curva_apprendimento.png`
  - Risultati (media ± ds su 3 seed): 500 → 0,5854 ± 0,0161; 1k → 0,7969 ± 0,0071; 2k → 0,8861 ± 0,0003; 5k → 0,9249 ± 0,0018; 10k → 0,9444 ± 0,0038; 20k → 0,9538 ± 0,0031; 44k → 0,9646 ± 0,0045; 88,4k → 0,9695 ± 0,0025
  - Incroci: Gemini zero-shot (0,903) a ~3.000 frasi; Gemini few-shot (0,912) a ~3.700; nickprock (0,967) nominalmente a ~60.000, ma già a 44k la differenza è 0,2 punti (dentro l'incertezza tra seed). Saturazione: 20k→44k +1,1 punti; 44k→88,4k +0,5
  - Nota: la ds crolla a 0,0003 a 2k per coincidenza dei tre seed (0,8859/0,8862/0,8864), non perché la variabilità sia nulla; con 3 seed la stima della ds è essa stessa rumorosa
  - Validazione sempre 1,5–3 punti sotto il test, perché il benchmark contiene solo frasi con almeno un'entità
- [ ] **Errori condivisi includendo il nuovo modello** (src/errori_condivisi.py): quante entità gold trovate da tutti / da alcuni / da nessuno; aggiornare la sezione del 12 ottobre
- [ ] (Opzionale) **Griglia lr** 2e-5/3e-5/5e-5 su 20k, 3 epoche, 1 seed: ~20 min, per giustificare la scelta di 3e-5
- [ ] (Opzionale) **Valutazione su tutto test_it** (11.069 frasi) del modello finale: IC più stretto e controllo di robustezza; ~2-3 min di inferenza
- [ ] **Freeze degli esperimenti entro il 13-14 novembre**: da lì in poi solo analisi, figure e scrittura

### Analisi e figure
- [x] Tabella finale 500 frasi con media ± ds sui seed (P, R, F1, senza MISC, parziale, solo confini): inserita come Tabella 3, con bootstrap sulla media dei seed
- [x] Tabella per tipo (PER, LOC, ORG, MISC) con media sui 3 seed: Tabella 5; IC non calcolati per tipo (la ds tra seed è riportata nel testo)
- [x] Figura curva di apprendimento (F1 vs n) con linee di riferimento Gemini zero/few-shot: `report/figura_curva_apprendimento.png` (script `src/figura_curva.py`); asse y da 0,53 per non tagliare il punto a 500 frasi
- [ ] Figura errori per categoria (corretta, tipo, confini, in più, mancante, confini+tipo) per i sistemi principali
- [ ] Eventuale forest plot delle differenze bootstrap vs nickprock e Gemini
- [ ] Ispezionare le assenze di Gemini (4 zero-shot su 500, 2 few-shot su 300), ancora aperte
- [ ] Verificare nella scheda del dataset il metodo di annotazione e citarlo
- [ ] Discussione del rumore del gold: casi condivisi e casi in cui il modello è più completo del gold

### Relazione (almeno 10 pagine, struttura già in note.md)
- **Formato deciso**: italiano, PDF. Sorgente `report/relazione.md`, foglio di stile `report/stile.css`, compilazione con `.venv/bin/python src/compila_relazione.py` (Markdown → HTML → PDF con WeasyPrint; niente LaTeX né sudo). La macchina non ha pdflatex/pandoc/typst
- **Stato al 9 novembre**: relazione completa e compilata, 22 pagine A4. Sezioni 1-8 scritte per intero con i numeri multi-seed e la curva; restano i segnaposto della Tabella 7/Figura 3 (XLM-R, in esecuzione) e della Tabella 8/§5.7 (varianti prompt, di Simone). Bibliografia e appendice presenti
- [x] Sezione 1 Introduzione: obiettivi, domande di ricerca (prompting vs supervised in-domain), contributi
- [x] Sezione 2 Dataset: WikiNEuRal, split, sottoinsiemi, controllo sovrapposizioni, rumore del gold
- [x] Sezione 3 Metodo: prompt zero/few-shot, modelli pubblici, fine-tuning (tokenizzazione, label BIO, iperparametri, seed, hardware), parsing e allineamento
- [x] Sezione 4 Valutazione: seqeval, match esatto/parziale/solo confini, senza MISC, bootstrap accoppiato, confronti multipli
- [x] Sezione 5 Risultati: tabelle 500/300, per tipo, curva di scaling, costi e tempi. Restano Tabella 7/8 e Figura 3 (XLM-R, varianti prompt)
- [x] Sezione 6 Analisi errori: categorie automatiche, errori condivisi, esempi qualitativi
- [x] Sezione 7 Discussione e limiti: vantaggio in-domain, pretraining Wikipedia, gold rumoroso, poche seed, test filtrato, generalizzabilità
- [x] Sezione 8 Conclusioni e sviluppi futuri
- [x] Bibliografia: WikiNEuRal, BERT, seqeval, Gemini/Groq, schede dei modelli, bootstrap
- [x] Appendice riproducibilità: comandi, versioni (torch 2.15.0+cu132, transformers 5.19.0), seed, struttura del repo
- [ ] Revisione finale dei numeri: ogni valore nel testo deve coincidere con tabelle e JSONL (dopo XLM-R e varianti prompt)

### Logistica
- [ ] Verificare su Almaesami data e iscrizione al 17 dicembre
- [ ] Verificare canale e formato di consegna della relazione (PDF? LaTeX? Moodle/email?)
- [ ] Coordinare con l'altra persona del gruppo: divisione sezioni, revisione incrociata, nomi
- [ ] Controllare almeno 10 pagine e il formato richiesto
- [ ] Preparare eventuale presentazione orale e ripasso del programma
- [ ] Archiviare codice, checkpoint migliore, output JSONL e un README con i comandi

### Calendario indicativo
- 6 nov: diagnostico a 6 epoche, scheletro e pipeline della relazione (fatto); niente run notturna
- 7 nov: griglia di scaling (GPU), riepiloghi e curva
- 8 nov: seed 1-2 se la griglia non li copre già, errori condivisi, tabelle finali
- 9-11 nov: chiusura esperimenti e figure
- 12-13 nov: revisione dei numeri, freeze degli esperimenti
- 14-23 nov: bozza sezioni 1-5
- 24-30 nov: sezioni 6-8, figure, bibliografia
- 1-5 dic: revisione di gruppo e coerenza dei numeri
- 6-9 dic: proofread, formato, pagina minima, appendice
- 10 dic: invio
- 11-16 dic: eventuale presentazione orale e ripasso
- 17 dic: appello

### Percorso minimo se il tempo stringe
- Seed 1-2 + errori condivisi + curva di scaling ridotta (500, 2k, 10k, 88k × 2 seed) + relazione. Tagliare: 6 epoche, griglia lr, test_it completo, figure opzionali.

## 9 novembre

- **Griglia completata** l'8 novembre alle 19:57 (23 run, ~2,5 h di GPU). Due CSV in `risultati/`: per-run e riassunto media ± ds. La curva è in `report/figura_curva_apprendimento.png` (asse y da 0,53, altrimenti il punto a 500 frasi sarebbe tagliato). Incroci stimati per interpolazione log-lineare: Gemini zero ~3.000 frasi, Gemini few ~3.700, nickprock ~60.000 (ma a 44k la differenza è 0,2 punti)
- **Bootstrap multi-seed**: nuovo script `src/bootstrap_multiseed.py`. Calcola l'F1 medio sui tre seed per ogni ricampionamento (non l'F1 di un ensemble) e la differenza accoppiata rispetto ai baseline. Risultati nel punto "Seed 1 e 2" sopra. Differenza rispetto a nickprock: +0,2 punti [−0,3; +0,8], quindi parità; rispetto ai prompt +5,7/+6,6, significativi
- **Relazione aggiornata**: §5.1 Tabella 3 con media 3 seed e IC sulla media; §5.2 Tabella 4 con media 3 seed e nuovi divari vs Groq (+10,4/+8,4); §5.4 Tabella 5 con media per tipo (MISC 0,882 ± 0,011: il tipo più instabile tra seed); §5.5 completa con Tabella 6, Figura 2 e interpretazione in tre regimi; §7.1 RQ4 e §8 con i numeri reali della curva. Rimossi i riquadri "in aggiornamento"
- **Decisione di lettura della curva**: gli iperparametri restano fissi per tutte le taglie. È corretto per confrontare le taglie, ma penalizza le taglie piccole; la curva va letta come limite inferiore della qualità ottenibile con n frasi. Dichiarato nei limiti
- **Numeri da non sbagliare**: media 3 seed = 0,9695 ± 0,0025, non 0,971 ± 0,002 (valore provvisorio della bozza). Per tipo: PER 0,984, LOC 0,980, ORG 0,972, MISC 0,882 (non 0,891, che è il solo seed 0)
- **Secondo encoder avviato** il 9 novembre alle 11:27: `bash src/secondo_encoder.sh` (XLM-RoBERTa, seed 0 e 1, taglia piena, 4 epoche, ~25 min/run). Corretto il richiamo finale a `riassumi_seed.py` (il flag `--modello` non esisteva: ora passa la glob `outputs/test_ft_xlmr_s*.jsonl`). Da fare quando finisce: Tabella 7, Figura 3 (`figura_encoder.py` ancora da scrivere), errori condivisi anche per XLM-R
- **Commit**: dopo la griglia (fatto o da fare subito), dopo il secondo encoder, dopo gli errori multi-seed, alla versione finale
- **XLM-RoBERTa, primo tentativo fallito (11:35)**: `torch.OutOfMemoryError` a batch 32 (7,64 GB usati su 7,70). XLM-R base ha 278M parametri contro i 110M del BERT italiano, quindi la stessa config non entra in 8 GB. Ucciso il run del seed 1 (sarebbe crashito uguale) e aggiunto `--accum` a `addestra_ft.py`: micro-batch 8 × accumulo 4 = batch effettivo 32, con lo stesso schedule (lr, warmup, epoche) del BERT. La loss viene divisa per `accum`, l'ottimizzatore fa uno step ogni 4 micro-batch, `passi_previsti` e warmup contano gli step dell'ottimizzatore. Smoke test con `--max_steps 5 --n_train 200` passato (training, valutazione, salvataggio)
- **Secondo encoder rilanciato alle 11:38** con la nuova config. Velocità ~109 frasi/s, memoria ~6 GB, nessun warning di OOM. Stima: ~13,5 min/epoca, ~54 min/run, ~2 h per i due seed (fine ~13:35). Nota: `valuta()` processa una frase alla volta, quindi la valutazione su 2000 frasi non rischia OOM
- **Secondo encoder completato** il 9 novembre alle 13:17 (seed 0 alle 12:29, seed 1 alle 13:17; ~50 min/run con micro-batch 8 + accumulo 4). Risultati test 500: seed 0 → 0,957 (P 0,955, R 0,959); seed 1 → 0,948 (P 0,942, R 0,955). Media **0,9524 ± 0,0061**; senza MISC 0,9638 ± 0,0046; parziale 0,9681 ± 0,0034; confini 0,9701 ± 0,0061. Validazione: 0,9498 e 0,9503, migliore epoca 4 in entrambi (nessuna saturazione: possibile margine con più epoche o lr diverso)
- **Lettura del risultato XLM-R**: il paradigma supervisionato regge (sopra Gemini zero di +4,9 [+2,9; +7,0], few di +4,0 [+2,0; +5,9], osiria di +7,6), ma XLM-R sta **1,7 punti sotto il BERT italiano** [+0,6; +3,0] e 1,5 sotto nickprock [−2,8; −0,2]. Senza MISC il vantaggio su Gemini few scende a +1,2 [−0,3; +2,8], non significativo. Conclusione per la relazione: il confronto va letto come due pipeline, non come misura pura del paradigma. Ipotesi del divario: pre-training multilingue vs solo italiano, tokenizer SentencePiece, protocollo non ottimizzato per XLM-R (278M parametri)
- **Per tipo XLM-R** (media 2 seed): PER 0,976, LOC 0,963, ORG 0,918, MISC 0,868. Il divario dal BERT si concentra su ORG (−5,4 punti, ma solo 77 entità) e LOC (−1,7); su PER e MISC è sotto 1,5 punti
- **Errori condivisi con XLM-R come sesto sistema**: entità non trovate da nessuno 12/1.014 (1,2%, erano 14 con cinque sistemi); le due recuperate sono "Maine" e "Slávičie"; "Baja"/"California" restano le uniche trovate solo dal BERT. Trovate da tutti: 847 (83,5%)
- **Relazione aggiornata e ricompilata**: 24 pagine. §5.6 con Tabella 7 (2 seed + media), Figura 3, interpretazione e nota tecnica sull'accumulo del gradiente; §6.4 con il sesto sistema; §7.5 e §8 riscritti di conseguenza; abstract e presentazione allineati. Tabella 7 compattata con `&nbsp;` per evitare che "media ± ds" vada a capo
- **Handoff per Simone creato**: `handoff_simone.md` con stato della relazione, cosa produrre, comandi per le varianti, piano quota su 7 giorni, struttura della §5.7, criteri di lettura della varianza (soglie 0,01/0,03/0,05), scadenze (conferma 20 nov, run 30 nov, testo 5 dic) e commit di riferimento

## 17 novembre

- **Slide per l'esposizione create**: `slide/slide.md` + `slide/stile_slide.css` + `src/compila_slide.py`, compilate in `slide/slide.pdf` (22 slide, 16:9). Struttura: problema e RQ, dati, sistemi, metodo, risultati principali, barre, senza MISC, per tipo, few-shot, curva, tre regimi, XLM-R e interpretazione, errori, gold, meccanismi, costi, limiti, conclusioni, chiusura
- **Scelte grafiche**: stesso blu della relazione (#2b6cb0), tabelle leggibili, barre orizzontali con asse troncato 0,85–1,00 dichiarato in nota, figure riprese da `report/`. Le slide non contengono la §5.7, ancora senza risultati
- **Note per l'orale** in `slide/note_orali.md`: tempi per slide (~15–17 min), cosa dire, domande probabili con risposta breve, percorso ridotto da 10 minuti
- **README aggiornato** con la cartella `slide/` e il comando di compilazione

## 8 dicembre

- **Deck ridotto da 22 a 15 slide** per stare sotto i 20 minuti: assorbite le barre dentro "Risultati principali"; "senza MISC" e "per tipo" in un'unica slide; curva e tre regimi in un'unica slide; i tre lucidi su XLM-R in uno; errori e entità condivise in uno; costi spostati in una riga di "Perché vince il fine-tuning"
- Rimaste fuori come slide autonome: le barre (ridondanti con la tabella) e "Quanto costa?" (un solo punto, ora in una riga)
- Nuovi stili compatti in `slide/stile_slide.css` (`.compatta`, `.kpi.verticale`) e figure ridimensionate per evitare tagli da `overflow: hidden`; verificato ogni fotogramma
- `slide/note_orali.md` riscritto: 15 voci, ~15 minuti di parlato, tetto 20, percorso ridotto da 10 minuti aggiornato alla nuova numerazione

## 8 dicembre (inglese)

- **Relazione e slide tradotte in inglese**, come richiesto. La traduzione parte dalla versione corretta del branch `correzioni-revisione` (Tabella 2 con XLM-R, Tabella 5 rifatta, figure 1–3 nell'ordine di apparizione, citazione Conneau, costi in tempo di run, nota sulla frase id 722), **senza fare merge**: il branch resta separato e intatto
- **Figure rigenerate in inglese** (`figura_curva.py`, `figura_encoder.py`, `figura_errori.py`): etichette di assi, legende e tick tradotti; i numeri non cambiano
- Aggiornati `src/compila_relazione.py` (titolo dell'indice "Contents", `lang="en"`) e le intestazioni di `report/stile.css` e `slide/stile_slide.css`
- `slide/note_orali.md` riscritto in inglese, 15 voci, ~15 minuti di parlato, tetto 20
- Il prompt in Appendice A resta in italiano: è il testo realmente inviato ai modelli, tradurlo avrebbe falsato la riproducibilità. Anche i nomi delle entità citate restano in italiano
- **Commit locale senza push** (su richiesta: niente push senza autorizzazione)

## 8 dicembre (inglese, §5.7 di Simone)

- Nel frattempo `origin/correzioni-revisione` è avanzato a `a93223a`: la §5.7 non è più un segnaposto, contiene le varianti reali (parafrasi, JSON indentato, ordine degli esempi, ripetizione), la Tabella 8 compilata e due paragrafi su allineatore e limiti. Il branch **non è stato unito**: il contenuto è stato ripreso e tradotto a mano su `master`
- **Relazione inglese aggiornata alla §5.7 nuova** (25 pagine): testo tradotto, Tabella 8 con i valori reali (Groq zero-shot 0,844–0,883, dispersione 0,039; Gemini 0,015), paragrafi su entità assenti/sovrapposte e sui limiti. Verificato che i numeri coincidano uno a uno con la versione italiana
- Resta un segnaposto dichiarato in inglese: **[TO BE COMPLETED …]** per la parafrasi 3 di Gemini e la ripetizione del base, ancora in corso sul branch (stop il 9 dicembre alle 18:00)
- Corrette due frasi che erano diventate incoerenti col nuovo contenuto: la §7.3 non dice più che lo studio di robustezza «non c'è ancora», e la conclusione aggiorna i tre sviluppi futuri
- **Slide**: aggiunta la slide "Does the gap depend on the prompt?" (dopo il few-shot) e **rimossa l'ultima slide di chiusura con "Questions?"** su richiesta esplicita; il deck resta a **15 slide**, ~15–16 minuti di parlato
- `slide/note_orali.md` aggiornato alla nuova numerazione (15 slide, senza chiusura) e arricchito con le domande sulla robustezza dei prompt
- **Commit solo locale, nessun push** (regola: mai push senza autorizzazione)

## 8 dicembre (palette Unibo)

- Slide passate al **rosso istituzionale Alma Mater Studiorum** (Pantone 1805 C, `#BB2E29`) come colore primario, con il grigio Cool Gray 11 (`#53565A`); copertina e sfondi scuri in bordeaux profondo (`#6E1613`)
- Font passato a **Carlito**, equivalente libero di Calibri, tra i caratteri indicati dal manuale di identità di Ateneo; verificato che nessuna slide vada in overflow
- Figure delle slide rigenerate nella stessa palette con `FIG_UNIBO=1` (`figura_curva.py`, `figura_encoder.py`, `figura_errori.py`) e salvate in `slide/`; **le figure della relazione restano blu e non cambiano**
- Nessun push

## 9 dicembre (§5.7 chiusa e rifinita)

- La §5.7 è completa: parafrasi 3 di Gemini zero-shot **0,892**, ripetizione del base Groq **0,884** (contro 0,886: il modello non è cambiato), JSON indentato Gemini zero-shot **0,901**, parafrasi few-shot Gemini 1 e 2 **0,904** e **0,905**, Groq 1 e 2 **0,874** e **0,876**
- **Tolto il segnaposto** `[TO BE COMPLETED …]` dalla §5.7 e chiuso il paragrafo: con gli otto esempi le parafrasi non spostano più il risultato (Gemini +0,1; Groq −1,0/−1,2, intervalli che contengono lo zero), dispersione few-shot 0,002 su Gemini e 0,012 su Groq
- **`src/riassumi_varianti.py` adeguato all'inglese**: etichette della Tabella 8 e della slide, decimali col punto, e le parafrasi mappate sia su zero-shot sia su few-shot. Con `--aggiorna_relazione --aggiorna_slide` rigenera `risultati/varianti.csv` (ora 18 righe, incluse le `fs_parafrasi`) e le due tabelle
- **Allineati i numeri**: §8 passa da "7 to 9" a **6,5–9**; §7.5 dichiara le parafrasi few-shot; il limite sul possibile aggiornamento del modello cita la ripetizione Groq che lo esclude; la slide 9 e le note orali riportano 0,016, 6,5–9 e il nuovo risultato sul few-shot
- Relazione **24 pagine**, slide **15**; nessun segnaposto nel PDF. **Nessun push**

## 9 dicembre (rifiniture prima della consegna)

- **Ordine degli esempi dichiarato non eseguito**: in `outputs/` non esiste nessuna run `fs_ordine2`, quindi la §5.7 lo segna come "planned, not executed because of quota limits", toglie "example order" dalla slide 9 e dalle note orali e corregge la frase dei limiti che diceva "the order of the examples changes" contraddicendo "the examples were never changed"
- **"Best prompt" corretto in "base few-shot"** nella §5.7: 0,903 è il base sulle 300 frasi, il migliore è 0,905 (parafrasi 2 few-shot); il divario di 0,067 è quello dal base, come già diceva la slide
- **Soglie della dispersione chiuse**: 0,01–0,05 dichiarare, sopra 0,05 ridimensionare; 0,039 cadeva in un intervallo che il testo non definiva
- **Riproducibilità**: aggiunta una frase in §3.5 che rimanda a `README.md` per i comandi e a `outputs/` per le risposte grezze, dato che la §9 non c'è più
- **Archiviati `TODO.md` e `handoff_simone.md`**: dicevano ancora "parafrasi 3 in corso" e "mancano Tabella 8 e §5.7"
- Relazione **24 pagine**, slide **15**, nessun segnaposto. **Nessun push**

## 9 dicembre (rilettura di Simone, numeri ricalcolati dagli output)

- **Ricalcolati tutti i numeri** con gli script del repository: tabelle 1, 3–8, 10, 11, intervalli bootstrap, F1 per tipo, deviazioni tra seed, curva e incroci (3.000 / 3.700 / 60.000), tetto 0,993, validazione per epoca, troncamento della §2.3 (max 425 subword, 99° percentile 91, 99,9° 132, una frase oltre 384). Tornano tutti
- **Corretti nel testo**: §6.1 differenza di **quattro** entità corrette tra seed 0 e seed 1–2 (non cinque); didascalia della Tabella 10, Gemini few-shot scarta **4** entità sulle 500 frasi (2 era il valore sulle 300); §5.5 distanza validazione–test (0,3–0,6 punti a 2.000 e 5.000, non "sempre 1,5–3"); §7.5 date delle run (LLM inizio ottobre, varianti dicembre, non "novembre"); §8 **14** entità non trovate da nessuno dei cinque sistemi (12 era con XLM-R); §8 sviluppi futuri con il few-shot già in parte fatto; §7.2 gli spurious degli LLM non sono un effetto dell'allineamento (sono entità allineate e assenti dal gold, §6.2); §7.1 il match parziale riduce i divari di 1,3–4,1 punti (non 2–5)
- **Imprecisioni**: dispersione few-shot di Gemini 0,0015; Groq zero-shot 628–692 entità predette; sovrapposte 7–10 solo nelle varianti zero-shot; scarti sotto l'1,6% nelle run principali (fino al 3,6% nelle varianti); §7.2 "0.98 F1" solo su PER e divario 5,7–6,6; §5.5 margini a 5.000 e 10.000 frasi; §4.3 otto sistemi e i 14 confronti della §5.7; §7.5 cita la ripetizione di Groq; frase sui confronti multipli nella §5.7
- **Abstract e §1.2** citano la verifica di robustezza dei prompt (sei contributi)
- **Tabella 8**: "Example order 1" rinominata "Repetition of base", tolta la riga vuota "Example order 2"; `riassumi_varianti.py` ora omette le righe tutte "–" e rigenera la tabella identica
- Unito con il commit di Gigi `f047e47` (ordine esempi non eseguito, soglie 0,01–0,05, frase sulla riproducibilità): nei punti comuni vale la sua versione
