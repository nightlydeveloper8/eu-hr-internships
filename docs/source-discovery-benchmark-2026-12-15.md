# Benchmark della discovery (PP-31), 15 dicembre 2026

Base `38a324f`. Misure offline su storia Git del catalogo (18 novembre–15 dicembre), artefatti `eures-state` accessibili e dossier del 7 dicembre.
Zero richieste alle fonti. [Dati aggregati](source-discovery-benchmark-2026-12-15.json). Riproduzione: `python3 -m scripts.source_discovery.backtest` (serve la storia Git) e `... .stress`.

## In breve

1. Quasi tutti i domini «nuovi» di EURES non riguardano stage HR.
2. Le 13 fonti preparate dai datori EURES hanno portato 9 stage, **tutti già visibili su EURES**. Il guadagno è nella qualità della prova, non nella quantità.
3. Il punteggio proposto **non batte** la selezione casuale o i criteri semplici. I casi positivi sono troppo pochi per distinguere le strategie.
4. Il motore riduce il lavoro: 132 datori osservati, 11 da rivedere oggi.

## 1. Quanti domini appartengono a datori con stage HR

Le riverifiche EURES leggono solo stage HR già noti, quindi i loro conteggi misurano i domini qualificati.

| Germania | ID | Con sito | Domini | Assenti dal registro |
| --- | ---: | ---: | ---: | ---: |
| Ricerca, ciclo 1 (tutte le vacancy) | 1.437 | 641 | 356 | 349 |
| Ricerca, ciclo 2 (tutte le vacancy) | 1.393 | 612 | 344 | 338 |
| Riverifica (solo stage HR noti, run 49523044954) | 24 | 18 | 11 | **10** |

Tutti i paesi nella riverifica: 266 ID, 29 con sito, 19 domini, 17 assenti (somma per paese). Fuori da Germania e Belgio il sito è quasi sempre assente.
Cicli e fasi diversi: 10 su 349 è un ordine di grandezza, non un tasso. I nomi dei domini non sono esportati e **non sono stati ricostruiti**.

## 2. Offerta osservata nei feed (EURES e JobTech)

| Misura | Valore |
| --- | ---: |
| Datori nominati con stage HR in quattro settimane | 136 |
| di cui visibili il primo giorno | 85 |
| Nuovi per settimana ISO 47 / 48 / 49 / 50 | 13 / 10 / 9 / 19 |
| Con una sola vacancy distinta | 110 (81%) |
| Record senza datore dichiarato | 404 su 661 (61%) |
| Aperti EURES senza datore, oggi | 190 su 302, di cui 165 NL |

Per i record senza datore nessuna discovery basata sul datore può funzionare.

## 3. Esito reale dei datori già revisionati (7 dicembre)

103 datori visti nei feed e senza fonte attiva, revisionati a mano. È il solo campione con esito noto per ogni candidato.

| Misura | Valore |
| --- | ---: |
| Costo delle sonde | 497 GET, 54,3 MB, 232 s HTTP |
| GET per datore / per fonte preparata | 4,8 / 38,2 |
| Fonti preparate | 13 |
| Fonti con almeno uno stage HR nel catalogo | 8 |
| Stage da queste fonti | 9 (6 aperti, 2 con candidatura diretta) |
| **Stage già visti su EURES/JobTech** | **9 su 9** |
| Stage comparsi dopo il giorno di attivazione | 0 in 8 giorni |
| Costo per opportunità esclusiva | non calcolabile: denominatore zero |

La corrispondenza usa datore e titolo contenuto nell'altro; i nove casi sono stati riletti uno per uno.
**Anomalia:** 4 stage sono oggi aperti sia su EURES sia sulla fonte del datore, perché il titolo tedesco EURES aggiunge la professione tra parentesi e la deduplica esatta non li unisce. Il totale di 628 li conta due volte. Non corretto qui: cambierebbe la produzione.

## 4. Confronto tra strategie

**Etichettato.** Dati fino al 6 dicembre, 95 candidati visibili a quella data. Precision@k.

| Esito | k | A casuale (95%) | B frequenza | C prove universitarie | D proposto |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fonte ammessa (12) | 10 | 0,13 (0–0,30) | 0,10 | 0,20 | 0,10 |
| | 25 | 0,13 (0,04–0,24) | 0,20 | 0,12 | 0,12 |
| | 50 | 0,13 (0,06–0,18) | 0,14 | 0,10 | 0,14 |
| Fonte con stage HR (7) | 10 | 0,07 (0–0,20) | 0,00 | 0,10 | 0,00 |
| | 25 | 0,07 (0–0,16) | 0,12 | 0,04 | 0,08 |
| | 50 | 0,07 (0,02–0,12) | 0,10 | 0,04 | 0,06 |

**Temporale.** Registro congelato, vacancy nuove dello stesso datore nei giorni successivi. Il limite superiore conta ogni titolo diverso, quello inferiore esclude i titoli contenuti in uno precedente.

| Congelamento | Candidati | Giorni | Positivi (inf.–sup.) | A | B @10/25/50 | C @10/25/50 | D @10/25/50 |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| 20 novembre | 78 | 25 | 1–8 | 0,10 | 0 / 0,04 / 0,10 | 0,10 / 0,12 / 0,10 | 0 / 0,04 / 0,08 |
| 27 novembre | 85 | 18 | 0–6 | 0,07 | 0 / 0,12 / 0,08 | 0,10 / 0,12 / 0,08 | 0 / 0,04 / 0,04 |
| 4 dicembre | 97 | 11 | 0–5 | 0,05 | 0,10 / 0,12 / 0,10 | 0,10 / 0,08 / 0,06 | 0,10 / 0,04 / 0,04 |

Le precisioni usano il limite superiore. Lettura manuale del primo caso: dei 9 annunci con titolo diverso, 6 sono copie sul sito del datore, 2 probabili ripubblicazioni, 1 plausibilmente nuovo.
I tre periodi si sovrappongono e non sono prove indipendenti.

I pesi sono stati fissati prima di eseguire il benchmark e **non** ritoccati dopo, per non adattarli a pochi casi. Nessuna strategia esce dall'intervallo del caso. Fino a una calibrazione, l'ordine è una convenzione leggibile.

Altri conteggi: 13, 12 e 12 candidati hanno poi ricevuto una fonte attiva, quindi erano individuabili in anticipo. I falsi positivi documentati sono le 12 esclusioni per termini o accesso; a k=25 D ne contiene 4, B 3, C 4: non erano note prima della revisione.

## 5. Stato attuale

Stato privato con 28 giorni di feed, 9 artefatti EURES e revisioni del 7 dicembre.

| Misura | Datori |
| --- | ---: |
| Osservati | 132 |
| Con prove di stage HR | 129 |
| Senza corrispondenza nel registro o negli alias | 88 |
| Bloccati da esclusione o sospensione | 19 |
| Identità probabile / irrisolta (con prove) | 28 / 101 |
| Idoneità studentesca confermata | 1 |
| Con dominio o ATS osservato | 0: il catalogo non conserva il sito |
| Già revisionati e non riproposti | 94 |
| **Da rivedere ora** | **11** |

Con idoneità confermata risulta un solo datore perché il catalogo applica quel campo a parte dei record.

## 6. Dati sintetici: solo prestazioni

| Osservazioni | Import | Coda | Stato | Reimport completo | Stesso file | Ciclo +5% | Memoria |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.000 | 0,05 s | 0,06 s | 0,4 MB | 0,05 s | <0,01 s | <0,01 s | 74 MB |
| 10.000 | 0,48 s | 0,73 s | 4,0 MB | 0,45 s | <0,01 s | 0,03 s | 111 MB |
| 100.000 | 4,87 s | 8,63 s | 40,7 MB | 4,56 s | 0,03 s | 0,26 s | 581 MB |

Crescita circa lineare. Reimport: zero modifiche. Ordine casuale, righe doppie e 5% di righe corrotte: stato identico, righe corrotte respinte una per una.
Estrazione da una risposta grezza: circa 1,8 ms per riga con testo di 3.400 caratteri (fixture, macchina locale). Le righe ripetute nello stesso ciclo sono classificate una volta. Effetto su una raccolta reale **non misurato**.

## Limiti

- **Censura.** Un datore mai monitorato non è improduttivo. L'assenza di nuove vacancy copre 11–25 giorni di bassa stagione.
- **Selezione.** Il campione contiene solo datori con uno stage HR già nel catalogo. Non dice nulla sui datori con stage non HR.
- **Etichette.** 69 casi su 95 sono «incerti» per sonde a budget limitato, non esclusi.
- **Contaminazione residua.** Le esclusioni per nome di gruppo sono applicate anche alle date precedenti. Restringono il gruppo in modo identico per tutte le strategie, ma non lo ordinano.
- Dominio e ATS non esistono nei dati storici: il loro contributo al punteggio **non è stato valutato**.
- CSV PP-13 e dossier PP-14, 15, 18, 25 non accessibili in questa sessione.

## Benchmark prospettico

Registrare la coda con `export --mark` a ogni ciclo. Alla revisione annotare esito, GET e stage **non presenti su EURES o nel catalogo**. Dopo almeno 50 candidati rivisti e 10 positivi ripetere `labelled` sulle quattro strategie.
Criterio di arresto: se i primi 25 candidati con dominio osservato non producono almeno 2 stage esclusivi, usare il canale solo per migliorare la candidatura diretta.
