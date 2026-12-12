# Stage HR aperti contemporaneamente e canali di candidatura

## Decisione

Dare priorità alla Francia per misurare gli annunci che mancano e a Recruitee e Personio per trovare percorsi di candidatura verificabili presso datori identificati. Non aumentare indiscriminatamente il numero di ricerche EURES o di siti interrogati. Mantenere invariati i criteri di pubblicazione.

Su 20 snapshot giornalieri del catalogo, dal 23 novembre al 12 dicembre incluso, il picco osservato è di 669 ID correnti nello stesso snapshot. In tutto sono comparsi 1.091 ID correnti almeno una volta, 59 con prova di candidatura diretta almeno una volta. All’ultimo aggiornamento di bfca18b erano 638 e 29. Nessuno dei correnti senza candidatura diretta ne aveva una confermata per lo stesso ID nelle altre rilevazioni. Le rilevazioni non coprono i movimenti infragiornalieri. Un cambio di ID può contare due volte lo stesso posto. Le valutazioni storiche includono il falso positivo tedesco poi corretto dalla PR #222.

Per sostenere 20.000 annunci contemporanei servirebbero in media circa 667 nuovi annunci distinti al giorno se restassero disponibili 30 giorni ciascuno, 333 con 60 giorni e 222 con 90 giorni. Sono scenari a volume stabile, senza ipotizzare che quelle durate siano reali. Il rapporto 20.000 / 669 è circa 30. Non abbiamo una stima affidabile dell’intero mercato europeo. La [Commissione europea](https://employment-social-affairs.ec.europa.eu/news/commission-takes-action-improve-quality-traineeships-eu-2024-03-20_en) conta tirocinanti di ogni disciplina, con dati del 2019. Quel totale non misura offerte HR simultanee.

| Paese | Ultima rilevazione | Picco | ID distinti nei 20 giorni | Dirette alla fine | Da EURES alla fine |
|---|---:|---:|---:|---:|---:|
| NL | 214 | 253 | 394 | 16 | 172 |
| FR | 106 | 109 | 174 | 3 | 36 |
| IT | 99 | 113 | 171 | 0 | 23 |
| DE | 72 | 111 | 142 | 4 | 19 |
| ES | 33 | 36 | 46 | 1 | 0 |
| BE | 29 | 31 | 44 | 2 | 22 |
| CH | 25 | 31 | 39 | 0 | 23 |
| PL | 17 | 17 | 20 | 0 | 0 |
| DK | 7 | 7 | 7 | 0 | 0 |
| HU | 7 | 8 | 8 | 0 | 0 |
| AT | 6 | 9 | 12 | 0 | 5 |
| FI | 5 | 5 | 7 | 0 | 5 |
| PT | 5 | 5 | 5 | 2 | 0 |
| SE | 4 | 7 | 10 | 0 | 0 |
| GB | 3 | 3 | 5 | 1 | 0 |
| LU | 2 | 3 | 3 | 0 | 0 |
| CZ | 1 | 1 | 1 | 0 | 0 |
| LT | 1 | 1 | 1 | 0 | 0 |
| MT | 1 | 1 | 1 | 0 | 0 |
| RO | 1 | 1 | 1 | 0 | 0 |
| BG | 0 | 0 | 0 | 0 | 0 |
| CY | 0 | 0 | 0 | 0 | 0 |
| EE | 0 | 0 | 0 | 0 | 0 |
| GR | 0 | 0 | 0 | 0 | 0 |
| HR | 0 | 0 | 0 | 0 | 0 |
| IE | 0 | 0 | 0 | 0 | 0 |
| LV | 0 | 0 | 0 | 0 | 0 |
| NO | 0 | 0 | 0 | 0 | 0 |
| SI | 0 | 0 | 0 | 0 | 0 |
| SK | 0 | 0 | 0 | 0 | 0 |

Uno zero indica assenza nel campione. Una vacancy con più paesi può comparire in più righe. Le colonne dei picchi non sono sommabili.

## Confronti indipendenti

- Francia. Il [barometro Stage.fr](https://www.stage.fr/barometre/) del 12 dicembre classifica per titolo 382 stage HR e 281 alternanze. Le seconde sono fuori perimetro. I 382 sono un confronto esterno con i 106 presenti sul portale. Non è possibile sottrarre i conteggi per stimare il guadagno. Prima del test su datori ufficiali servono controllo delle condizioni, identità, requisiti universitari, scadenze e confronto con EURES e con gli altri URL. Nessuna importazione da Stage.fr. [PASS](resa-inventari-2026-12-12.md) ha 24 voci nella categoria HR, di cui cinque oltre il filtro dei titoli.
- Italia. I [120 risultati della ricerca UCV](https://it.ucv.online/offerte-lavoro/stage-risorse-umane-italia-it) includono anche ruoli junior. La priorità è verificare i percorsi ufficiali degli attuali 99, zero dirette. Su Synergie Italia le due schede 361827 e 366228 mostrano un pulsante senza URL nella relativa apertura HTML. Nessuna prova del modulo per il medesimo ID. Nessuna interazione con il pulsante. Robots e due dettagli, 3 GET, 1.347.870 byte, 16,229 secondi.
- Germania. Per [#190](https://github.com/nightlydeveloper8/eu-hr-internships/issues/190) il 12 dicembre jobs.bosch.de/robots.txt restituisce ancora 404 DEPLOYMENT_NOT_FOUND. Arresto dopo 1 GET, 107 byte e 4,524 secondi. Nessun recupero dei 27 record o disattivazione della fonte.
- Svezia. JobTech ha fornito dieci ID nei 20 snapshot e quattro alla fine. Le [altre fonti nazionali già esaminate](fonti-pubbliche.md) richiedono un nuovo controllo di accesso prima di eventuali estensioni. Nessun inventario nazionale provato ha dimostrato centinaia di aggiunte nette.

## Candidature e scoperta

Recruitee 26 su 26, Personio 8 su 8, Lever 5 su 5, Greenhouse 3 su 3. La quota riguarda gli ID osservati come correnti con almeno una prova diretta nel periodo. Per employer-sitemap sono 3 su 272. Le differenze riflettono anche il metodo di verifica e la selezione delle fonti. Nel [campione del 23 novembre](ats-tenant-discovery-2026-11.md) su 300 bacheche Recruitee e 300 Personio i segnali HR erano rispettivamente sette e quattro. Privilegiare candidati con evidenze pregresse.

La nuova coda offline incrocia le pagine dichiarate dalle aziende con tre archivi di scansione, rimuove i canali registrati anche se disabilitati e ordina per copertura del paese e numero storico di dirette del relativo adattatore. Il limite di 25 aziende per paese si applica al campione dei link storici. Restano FUTRUE e VTG in Germania, Gemeente Achtkarspelen e Datamaran nei Paesi Bassi. Tutti e quattro in hold. Nessuna posizione dedotta dal paese di ricerca. Il controllo non contatta i datori, non verifica le condizioni correnti e non abilita nulla.

## Riproduzione

Usare un clone con la storia disponibile fino a bfca18b. Gli strumenti sono manuali e non aggiungono esecuzioni pianificate.

```bash
mkdir -p .staging/window-20261212
git log bfca18b --first-parent --format='%H %cs' -- data/catalog.json |
  awk '!seen[$2]++' | head -20 | while read -r sha day; do
    git show "$sha:data/catalog.json" > ".staging/window-20261212/$day.json"
  done
node scripts/market_window.mjs .staging/window-20261212/*.json > .staging/market.json
python3 -m scripts.ats_market_queue .staging/market.json
```

Per riprodurre la coda usare registro e scansioni della revisione 773c7fa. Per valutare una fonte nuova, confrontare gli ID correnti dopo deduplicazione a parità di orologio, le nuove dirette, i byte e le richieste. Non attribuire incrementi al solo numero di datori scoperti.
