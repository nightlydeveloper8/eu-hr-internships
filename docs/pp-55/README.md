# PP-55 — simulazione offline fonti dormienti

Base di ricerca PP-49 `51f6861`, dati `d536cac`. Per riprodurre da questo checkout, senza rete:

```sh
python3 -m scripts.dormant_simulation --output-dir /tmp/pp55
python3 -m unittest tests.test_dormant_simulation
```

[Segmentazione](segmentazione.csv), [42 scenari](politiche.csv), [coda di revisione](coda-revisione.csv), [conteggi per adapter e combinazione di paesi](riepilogo.json). Il perimetro è limitato alle 1.551 righe della matrice PP-49 con hold corrente #146; le due con hold wd3 successivo sono fuori perimetro. I paesi sono attribuiti come insieme dichiarato dalla fonte, non sommati per produrre aziende o vacancy nazionali. Ogni source_id compare una volta.

## Accesso e dati

- 1.551 fonti, tutte con hold: nessuna è ammessa automaticamente a rivalutazione operativa; lo script non ha una via di attivazione. Il campo `permission_basis` generico, la data della sospensione o il successo passato non attestano una review corrente di robots e termini. `access_review=unverified` significa insufficiente in questo audit, non dimostra l'assenza di una review in altri documenti.
- Rilevati 8 host nel registro di esclusioni (7 hanno anche un segnale tecnico) e 298 fonti con segnali di accesso/tecnici: in totale **299 fonti distinte** escluse dal modello condizionato. Non tutti i segnali sono divieti legali. La scansione di host, errori e note non è una revisione legale esaustiva e può mancare restrizioni. Le 1.252 senza segnale rilevato restano tutte non autorizzate.
- Ultima coverage: 1.241 parziali, 265 fallite, 45 `ok`; indipendentemente dallo status, 36 riportano inventario completo, 1.505 incompleto e 10 ignoto. `last_success` significa almeno una pagina letta in report `ok` o `partial`, non inventario completo o candidatura verificata. `last_hr_seen_catalog` usa solo il catalogo della base; una cella vuota non prova assenza storica.
- PP-49 attribuisce ID storici a 15 fonti; nessuna prova di staging positiva è riconciliata con queste 1.551 nella matrice. I 15 conteggi includono record storici, non necessariamente aperture o annunci distinti fra canali. Non ci sono dati sufficienti per stabilire stagionalità. Le 9 fonti della coda hanno evidenza storica e nessuno dei segnali bloccanti rilevati; rapporto indicativo ID/GET della singola lettura, con priorità a costi noti, non previsione di resa. Non sono fonti approvate.

## Modello

Due popolazioni distinte: `operational` è vuota; `conditional-review` è uno scenario di capacità sulle 1.252 fonti prive dei segnali rilevati, **ipotizzando esplicitamente** che ciascuna superi in futuro una revisione e una decisione separata. Non descrive una raccolta attualmente consentita. I vincoli esterni noti restano esclusi; non si può dedurre che il resto sia accessibile.

Durata 365 giorni sintetici, tre budget giornalieri 10/25/50. Le fonti partono in una fase ripartita con SHA-256, e ogni giorno sono scelte quelle scadute da più tempo, con ID come spareggio; dopo la visita la prossima scadenza è il giorno eseguito più il periodo. Il budget limita il numero di fonti, non GET, byte o tempo. Non si modella un cambio di stato in produzione né un ritorno al monitoraggio ordinario. Adattiva: 7 giorni per ID storici, 14 per staging, 30 per stagionalità documentata, 90 altrimenti; questi ultimi due segnali sono assenti nel perimetro. Le proprietà sono basate sulla fotografia iniziale, senza apprendere dal futuro.

Il costo di ogni visita è assunto uguale all'ultimo report per quella fonte: 1.551 hanno valori per GET, byte e secondi, anche quando il report è parziale o fallito. Non è un preventivo misurato e potrebbe sottostimare un inventario riuscito; i secondi sono somma di tempi fonte, **non tempo a muro**. Le colonne dei picchi sono massimi giornalieri separati, non necessariamente nello stesso giorno. Un costo mancante è contato in `unknown_cost_visits` e i totali sono solo somme dei valori noti. In questa fotografia quel conteggio è zero. La media degli intervalli considera solo coppie effettivamente simulate, non le fonti con una sola visita.

Non si interpolano risultati fra osservazioni: `unobserved_opportunities` vuoto significa non misurabile. Nessuna opportunità addizionale recuperata, nessuna stagionalità e nessuna durata a muro sono dimostrate. Gli ID storici dimostrano solo presenza attribuita nel catalogo storico; non si assume che fossero aperti nei giorni di visita ipotetici.

## Risultati selezionati

Nello scenario operativo tutte le politiche hanno zero visite e zero costo aggiuntivo; non è una stima del possibile valore dopo revisione. Nel solo scenario condizionato:

| Budget/giorno | Politica | Visite/anno | Fonti visitate | Intervallo medio giorni | GET/giorno | Byte/giorno | Secondi-fonte/giorno |
|---:|---|---:|---:|---:|---:|---:|---:|
| 10 | 7 giorni | 3.650 | 1.252 | 125,20 | 135 | 14.653.411 | 238 |
| 25 | 7 giorni | 9.125 | 1.252 | 50,08 | 336 | 36.463.197 | 592 |
| 25 | 60 giorni | 7.618 | 1.252 | 60,00 | 282 | 30.605.865 | 496 |
| 25 | 90 giorni | 5.071 | 1.252 | 90,00 | 187 | 20.120.799 | 329 |
| 25 | adattiva | 5.504 | 1.252 | 81,02 | 228 | 40.150.108 | 414 |
| 50 | 30 giorni | 15.233 | 1.252 | 30,00 | 563 | 61.097.348 | 991 |

Il CSV contiene anche 14 e 30 giorni, tutti i budget, i picchi e la copertura. Saturazione: con 25 fonti/giorno, 7, 14 e 30 giorni non raggiungono la cadenza desiderata; l'intervallo osservato è circa 50 giorni. L'adattiva ha una media complessiva di 81 giorni, non una garanzia per singola fonte. I byte più alti dell'adattiva riflettono la maggiore frequenza attribuita ad alcune fonti costose, non maggiore resa dimostrata.

Prossimo passo: revisione esplicita di accesso e prove per la coda, poi eventuale backtest con osservazioni datate indipendenti e misurazione dei costi di produzione. Non sono stati modificati hold, scheduler, catalogo o workflow; nessuna raccolta avviata.

## Verifiche locali

Sei test PP-55 e quattro test PP-49 superati; generazione ripetuta identica byte per byte. Suite Node: 67/67; valutazione, coverage, build, provisioning e validazione del catalogo sono riusciti. La suite Python completa con l'interprete disponibile 3.9 ha eseguito 999 test con 3 fallimenti e 15 errori: tra questi il requisito esplicito di Python 3.12 e `zip(strict=True)` non supportato. Gli altri fallimenti non sono stati attribuiti con certezza alla versione. Il CI richiesto usa Python 3.12: la sua esecuzione resta da verificare. I file bot generati dal controllo coverage sono stati ripristinati.
