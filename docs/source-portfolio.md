# Portafoglio delle fonti — analisi del 15 dicembre 2026 (PP-32)

Analisi offline della storia Git pubblicata. Nessuna richiesta alle aziende, nessuna modifica a catalogo, classificatore o scheduler. [Dati aggregati](source-portfolio-2026-12-15.json), [evidenze agenzia × paese](../discovery-registry/engine/agency-countries.json).

## Strumento

```bash
python3 -m scripts.source_portfolio --output /percorso/privato [--scan observations.json] [--public-summary file.json]
```

Serve la storia Git completa. `--scan` accetta l'artefatto già scaricato della discovery settimanale. `--output` viene rifiutato dentro un repository. Produce otto sezioni: produttività, esclusività, matrice agenzia-paese, graduatoria, costi, idoneità, strategie, anomalie.

## Finestre e definizioni

- Storia: 5 novembre–15 dicembre, 166 pubblicazioni, 153.749 esecuzioni. Confronti dal 25 novembre (31.940 esecuzioni), quando cambiò l'insieme delle fonti.
- Un ID conta una volta, anche se osservato in più pubblicazioni. `entrato` = primo avvistamento dopo l'inizio della finestra; lo stock trovato all'attivazione è `backlog`.
- Esclusivo = senza la fonte, l'opportunità sparisce. Ogni coppia è simmetrica: nessun merito a chi è stato letto prima. L'intervallo min–max copre le coppie non decidibili, quasi sempre annunci EURES con datore nascosto.
- Un trattino significa non misurato. I report non distinguono robots, dettaglio e rinnovi: il costo per tipo di richiesta **non è ricostruibile** per il passato.

## 1. Stock, flusso, esclusività

604 aperti = 588 opportunità distinte probabili (almeno 559). 31 candidature dirette. EURES: 273 attribuite, 233–270 esclusive.

Dal 25 novembre: 390 nuovi (208 dai feed), 260 chiusure, 525 uscite per perdita di verifica e 335 rientri. La freschezza muove più record delle chiusure. Dal 9 al 15 dicembre gli aperti scendono da 667 a 604.

| Famiglia | Fonti | Produttive | Aperti | Diretti | Nuovi esclusivi | GET | Nuovi / 100 GET |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Feed pubblici | 2 | 2 | 277 | 0 | 193 | 10.517 | 1,84 |
| Agenzie | 15 | 13 | 169 | 0 | 51 | 17.334 | 0,29 |
| sitemap-jobposting | 32 | 16 | 57 | 0 | 23 | 21.123 | 0,11 |
| employer-sitemap | 48 | 13 | 38 | 0 | 2 | 19.764 | 0,01 |
| sf-rmk | 17 | 9 | 32 | 0 | 5 | 5.324 | 0,09 |
| recruitee | 42 | 13 | 14 | 14 | 0 | 7.323 | 0 |
| employer-index | 24 | 5 | 7 | 7 | 1 | 25.411 | 0,00 |
| Crawler generico | 1.798 | 2 | 2 | 2 | 0 | 466.645 | 0 |

Il totale del crawler generico include le fonti sospese dal 25 novembre. Dal 9 al 15 dicembre, con 224 fonti ancora abilitate: 62.581 GET su 91.186 (69%) per 2 aperti e nessun nuovo ID. Il rapporto dei feed usa solo le letture pubblicate.

## 2. Agenzie

| Fonte | Aperti | Esclusivi (min–max) | Città | Ruoli distinti | Età mediana | Nuovi esclusivi | GET | Nuovi / 100 GET |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Adecco Group FR | 38 | 27–38 | 35 | 6 | 48 g | 1 | 10287 | 0,01 |
| Adecco Italia | 30 | 29–30 | 25 | 24 | 29 g | 9 | 1263 | 0,71 |
| Randstad Italia | 20 | 19–20 | 18 | 14 | 32 g | 7 | 1082 | 0,65 |
| Synergie Italia | 19 | 19–19 | 19 | 13 | 19 g | 10 | 1042 | 0,96 |
| Grupo RAS | 15 | 14–15 | 11 | 5 | 74 g | 1 | 739 | 0,14 |
| Tempo-Team | 14 | 5–14 | 12 | 12 | 14 g | 9 | 525 | 1,71 |
| Randstad Polonia | 10 | 10–10 | 3 | 10 | 145 g | 3 | 535 | 0,56 |

- **Perché rendono di più:** inventari nazionali grandi, filtrabili dall'indirizzo, con molte sedi. Non per gruppo: Randstad Germania ha 16.547 indirizzi e zero segnali HR.
- **Posizioni distinte:** 116 aperti, 112 coppie ruolo-città ma 60 ruoli. Adecco Francia ha 6 ruoli in 35 città: posti plausibilmente distinti, varietà bassa.
- **Interni o clienti:** il titolo lo dice solo per 9 annunci su 116 (7 interni, 2 clienti). Le descrizioni non sono conservate, quindi il resto non è dimostrabile.
- **Duplicati:** nessuna copia certa tra siti nazionali, corporate e feed; 100–116 esclusivi su 116.
- **Adattatore comune:** `employer-sitemap` più selezione dall'indirizzo. PP-16 non lo accetta e PP-30 ammette sei host fissi: oggi entrambi bloccano l'espansione.
- **Gi Group Italia:** 26 segnali, 2 aperti, 36 annunci mai verificati. Le pagine vengono lette, ma senza scadenza utilizzabile. Causa non dimostrata, perché la pagina non è conservata. EURES mostra già 20 suoi aperti: guadagno netto probabilmente inferiore.
- **Incoerenza da risolvere:** AGENTS.md esclude `adecco.com` dalla discovery, mentre due fonti attive (35 aperti) usano `www.adecco.com`.

### Matrice gruppo × paese

| Gruppo | Attiva | Ammessa, non attiva | Da verificare | Esclusa | Bloccata | Solo feed |
| --- | --- | --- | --- | --- | --- | --- |
| ARWA | – | – | – | – | – | DE |
| ASA Talent | – | – | – | NL | – | – |
| Adecco | ES, FR, IT | – | – | BE, DE, FR, PL, PT | NL | – |
| Antal | – | – | – | – | PL | – |
| Arca24 tenants (Etjca, Humangest, Orienta) | – | – | – | – | IT | – |
| Barona | – | – | – | – | FI | – |
| Crit | – | – | ES, FR | – | – | – |
| Eulen Flexiplan | – | – | – | – | ES | – |
| FERCHAU | – | – | – | – | DE | – |
| Gi Group | IT | – | CZ, DE, ES, PL, RO | – | – | CH |
| Grafton | – | – | – | CZ, PL, SK | – | – |
| Grupo RAS | ES | – | – | – | – | – |
| Hays | – | – | – | * | – | – |
| Intalentia | – | – | – | ES | – | – |
| JKS | DK | – | – | – | – | – |
| MAW | – | – | – | IT | – | – |
| ManpowerGroup | NL | – | BG, DE, HR, HU, LU, SE, SI | BE, FR, IT, PL, RO | ES | – |
| Morgan McKinley | – | – | – | * | – | – |
| Olympia | – | – | – | – | NL | – |
| Openjobmetis | – | – | IT | – | – | – |
| PageGroup | – | – | – | PL, PT | – | BE |
| Randstad | IT, NL, PL | – | AT, BE, DE, DK, HU, IE, LU, RO, SE | CZ, ES, FR | SK | – |
| StaffPoint | FI | – | – | – | – | – |
| Start People | – | – | – | BE, NL | – | – |
| Synergie | IT | – | ES | BE, FR | – | – |
| Tempo-Team | NL | – | – | – | – | – |
| Tempton | – | – | DE | – | – | – |
| Trenkwalder | – | – | HU, PL | – | – | – |
| Umana | – | – | – | IT | – | – |
| Uniflex | SE | – | – | – | – | – |
| YoungCapital | NL | – | – | – | – | – |

Eurofirms e Lugera: nessuna evidenza documentata. «Da verificare» non implica lo stesso ATS o gli stessi termini di un altro paese. Dei 29 casi da verificare, 13 hanno un inventario letto con zero segnali HR.

### I 20 interventi con più evidenza

Ordine: tentativi dedicati già falliti in fondo, poi segnali HR letti, precedenti nei feed, fonte preparata. Esclusioni e blocchi non entrano (per esempio Randstad Francia e Vodafone). È una coda di verifica, non una previsione.

| # | Obiettivo | Segnali HR | Precedenti nei feed | Preparata | Prossimo passo | Avvertenza |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | www.careers.jnj.com | 60 | 0 | no | verifica accesso PP-30 | segnali mondiali e multilingue, termini non letti |
| 2 | www.rohde-schwarz.com | 10 | 0 | no | verifica accesso PP-30 | segnali ripetuti per lingua, termini non letti |
| 3 | careers.ey.com | 8 | 0 | no | verifica accesso PP-30 | termini da verificare |
| 4 | careers.soprasteria.com | 7 | 0 | no | verifica accesso PP-30 | oggi solo crawler generico; ID link diverso da ID record |
| 5 | jobs.engie.com | 6 | 0 | sì | staging PP-16 | accesso ammesso, prova current listing non superata |
| 6 | axslogistiek.nl | 6 | 0 | no | verifica accesso PP-30 | quattro annunci senza ID di candidatura |
| 7 | jobs.danfoss.com | 5 | 0 | no | verifica accesso PP-30 | termini da verificare |
| 8 | www.3ds.com | 5 | 0 | no | verifica accesso PP-30 | quattro annunci senza ID di candidatura |
| 9 | Openjobmetis IT | 4 | 4 | sì | verifica accesso PP-30 | leggibile il 14/12, termini non letti |
| 10 | technicum.nl | 4 | 0 | no | verifica accesso PP-30 | agenzia letta solo dal crawler generico |
| 11 | basf.jobs | 3 | 0 | sì | staging PP-16 | prova current listing non superata |
| 12 | werkenbijdefensie.nl | 3 | 0 | no | verifica accesso PP-30 | oggi solo crawler generico |
| 13 | www.wrk.frl | 3 | 0 | no | verifica accesso PP-30 | più fonti sullo stesso host |
| 14 | join.pmicareers.com | 2 | 0 | sì | staging PP-16 | host già coperto o rientrato in hold |
| 15 | karriere.fresenius.de | 2 | 0 | sì | staging PP-16 | prova current listing non superata |
| 16 | www.careers.zurich.com | 2 | 0 | sì | staging PP-16 | prova current listing non superata |
| 17 | careers.egger.com | 2 | 0 | no | verifica accesso PP-30 | termini da verificare |
| 18 | jobs.landal.com | 2 | 0 | no | verifica accesso PP-30 | oggi solo crawler generico |
| 19 | praktika.ut.ee | 2 | 0 | no | verifica accesso PP-30 | portale universitario, segnali ambigui |
| 20 | werkenbijdewoco.nl | 2 | 0 | no | verifica accesso PP-30 | segnali ambigui |

Randstad Belgio resta fuori dai 20 (un segnale, un precedente), ma è già preparata e ha una scadenza al 31 gennaio 2027: costa poco deciderla subito.

## 3. Grandi gruppi

158 aperti da datori non agenzia. Guidano BMW (15), BCG e Capgemini (9), Accor e Marriott (8), Mercedes e Schaeffler (7). Settori: industria e auto 52, consulenza 23, ospitalità 22, consumo 21.

Il tratto utile è la dimensione dell'inventario: la quota di host con almeno un segnale HR passa dal 6% (meno di 100 indirizzi) al 23% (2.000–9.999), poi 15% oltre 10.000. È una correlazione su 1.605 sitemap leggibili in un solo giorno.

## 4. Idoneità studenti

60 confermati, 226 non dichiarati, 318 senza campo. La causa principale è il codice: la regola viene applicata solo ad alcune famiglie di adattatori. Per 278 dei 318 la regola del paese esiste ma non viene eseguita; per 40 manca la regola o i paesi sono più di uno. Tutti i 31 diretti sono tra i 318.

Con gli estratti già salvati: 24 confermabili, 37 non decisivi, 1 da escludere, 256 senza prova. I confermati salirebbero a 84 e quelli con candidatura diretta da 0 a 5. Solo 3 sono anche esclusivi con lingua esplicita. Per gli altri 256 servono nuove letture: assenza non equivale a conferma.

## 5. Budget

Backtest su due finestre: scelte fatte solo con dati precedenti (25 novembre–3 dicembre → 4–8 dicembre; 25 novembre–8 dicembre → 9–15 dicembre). I feed sono esclusi.

| Budget | Finestra | A attuale | B volume | D diretti | E equilibrata |
| --- | --- | --- | --- | --- | --- |
| 75–100% | entrambe | 100% · tutti | 100% · tutti | 100% · tutti | 100% · tutti |
| 25% | seconda | 99,7% · 33/37 | 99,5% · 32/37 | 99,5% · 32/37 | 99,5% · 32/37 |
| 10% | prima | 98,8% · 73/74 | 91,5% · 11/74 | 91,5% · 11/74 | 92,2% · 16/74 |
| 10% | seconda | 48,4% · 29/37 | 99,4% · 32/37 | 99,4% · 32/37 | 99,4% · 32/37 |
| 2% | seconda | 9,7% · 8/37 | 80,8% · 27/37 | 66,1% · 20/37 | 76,0% · 23/37 |

Celle: giorni-annuncio conservati · nuovi trovati. C (esclusività) coincide con B: quasi tutto è esclusivo.

- Il 25% in meno non perde nulla in nessuna strategia. **+25% e +50% non sono osservabili**: nessuna lettura aggiuntiva esiste nella storia e lo strumento lascia il budget inutilizzato invece di inventare resa.
- Concentrare sulle fonti note perde 63 nuovi su 74 nella prima finestra: venivano da fonti mute fino ad allora, sbloccate da attivazioni e modifiche. Serve una quota di esplorazione.
- Al 2% il compromesso è netto: B conserva l'81% del volume e l'8% dei diretti; D il 66% e il 98,5%; E il 76% e il 93% dei paesi deboli (B 71%, D 13%).
- Limiti: finestre brevi, dicembre, attivazioni in corso. Una fonte non osservata non è improduttiva.

## 6. Decisioni

1. **1.000 aperti con le fonti conosciute?** Non dimostrato. Anche sommando 588 distinti, 92 annunci restituiti ma senza prova, 36 mai verificati e 188 segnali al tasso osservato 0,49 si arriva a circa 810. È una somma generosa, non una previsione.
2. **Famiglia con più potenziale:** agenzie nazionali con inventario leggibile per resa dimostrata; feed pubblici per volume. Nessun altro feed è stato misurato.
3. **Dieci implementazioni:** diagnosi scadenza Gi Group; regole di idoneità su tutti gli adattatori; PP-16 per `employer-sitemap`; PP-30 oltre i sei host; decisione su Randstad Belgio; termini Openjobmetis; adattatori dedicati Sopra Steria e 3DS; sblocco ENGIE/BASF/Zurich/Fresenius; letture incrementali Adecco Francia (10.287 GET per 1 nuovo); tipo di richiesta nei report.
4. **Da ridurre:** crawler generici muti (a rotazione, non zero), ricerca Amazon (3.940 GET, 0 aperti), ricerca di singole aziende piccole.
5. **Per 2.500 e 5.000 mancano:** un ciclo stagionale completo, la resa di nuovi feed nazionali, il tasso di conversione su host mai letti, il volume reale del mercato. Nessuna stima è difendibile oggi.
6. **Volume, esclusività, studenti, diretti:** volume ed esclusività coincidono (agenzie e EURES); i diretti vengono solo da ATS piccoli. Nessun aperto è oggi confermato **e** diretto.

### Roadmap

| Passo | Successo | Abbandono |
| --- | --- | --- |
| Idoneità su tutti gli adattatori | almeno 84 confermati, zero falsi su campione di 50 | più di 1 falso confermato |
| Gi Group: salvare il motivo della scadenza scartata | almeno 10 aperti non presenti in EURES | meno di 5 dopo due cicli |
| Crawler generici muti settimanali | −50% GET, zero aperti persi in 14 giorni | un aperto perso per la rotazione |
| PP-16/PP-30 per agenzie, poi 5 host | almeno 2 host con 3 o più aperti esclusivi | zero su 5 |
| Grandi host 1–8 | almeno 10 aperti distinti | meno di 3 dopo 4 host |

Le soglie sono proposte operative, non misure.

## Anomalie dei dati

20 date mancanti o non ISO, 39 annunci oltre 90 giorni, 8 oltre 180, 12 ripubblicazioni nella stessa fonte, 4 copie tra fonti, 9 senza città, 1 che la regola nazionale escluderebbe, 32 host letti da più fonti attive.
