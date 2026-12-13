# Raccolta del 13 dicembre

Nel [primo tentativo](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49128840506/attempts/1) il gruppo 15 ha fallito prima della raccolta per HTTP 403 nell'indice APT Microsoft. Il [secondo tentativo](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49128840506/attempts/2) ha completato il gruppo in 85,59 s di raccolta, 186 richieste e 32.042.785 byte. Totale dichiarato dai 16 gruppi ordinari, 5.649 richieste e 986.229.710 byte. La pubblicazione ha respinto i 15 risultati del primo tentativo. Il sito serviva ancora il catalogo del 12 dicembre alle 22:12 UTC, identico byte per byte.

La modifica prova Chromium prima di richiedere pacchetti di sistema. Se necessario installa le dipendenze e ripete la prova, con errore bloccante. L'avvio effettivo resta da verificare su Ubuntu 24.04 in Actions. In locale il browser mancava e il download ha restituito 403.

Per i prossimi cicli la chiave contiene run GitHub e SHA del codice. Il numero di tentativo resta nelle cache. Restano obbligatori i controlli di completezza, unicità, assegnazione, impronta delle fonti e freschezza entro 24 ore. Un nuovo run o un commit diverso non può riusare i risultati. Un nuovo tentativo del vecchio workflow userebbe ancora la chiave precedente.

## Simulazione locale

Scaricati i 16 artefatti dallo stesso run su d9b20c5, verificato il prefisso 49128840506 e il tentativo 1 per tutti salvo il 15 (2). Sostituito solo run_id nelle copie con la nuova chiave, applicato collector.daily.merge su copie di catalogo e copertura senza importare stati separati EURES, Workday o corsia lenta. I risultati non prevedono il prossimo ciclo.

| Ambito | Correnti | Dirette | Da verificare |
|---|---:|---:|---:|
| Totale | 639 → 637 | 29 → 30 | 370 → 368 |
| PL | 17 → 17 | 0 → 0 | 7 → 7 |
| DE | 72 → 72 | 4 → 5 | 86 → 86 |
| IT | 100 → 100 | 0 → 0 | 61 → 57 |
| FR | 106 → 107 | 3 → 3 | 105 → 104 |

1.593 → 1.594 ID, nessuna perdita. I dieci ID Randstad PL risultavano già aperti. Il gruppo 4 riporta [Mynaric](https://mynaric.jobs.personio.de/job/2864862) con modulo Personio sullo stesso ID. Rientra [ING Parigi](https://careers.ing.com/en/job/paris/hrbp-intern-h-f-x/3121/44350719360). Un nuovo ID Adecco Milano. Cinque uscite dai correnti.

## Priorità

Dei 51 scaduti su fonti parziali, 7 con 404 e 5 con 410 sul dettaglio esatto. Per 39 manca un errore corrispondente nel rapporto. Nel replay 47 ancora da verificare, 4 chiusi e nessun recupero. Il controllo BMW su robots e sitemap (2 GET, 199.240 byte, 15,01 s) restituisce 22 URL candidati e nessuna coincidenza esatta con i sei scaduti RMK. L'assenza non dimostra chiusura.

Il rapporto giornaliero proposto separa riferimenti storici e collegamenti dalle pagine già lette. Riconosce otto famiglie ATS aggiuntive, senza seguire link o abilitare host. Workday wd3 escluso. Su 2.119 aziende, 14 identità storiche distinte riconosciute, quattro ulteriori rispetto ai filtri di registro e segnali osservati (MT Aerospace, Epta, Huhtamaki, Vermilion Energy). Possibili alias o siti inattivi. Nessun nuovo stage attribuibile a questa analisi, zero GET aggiuntive per i segnali.

EURES pesa 305 su 639 correnti nel catalogo iniziale. Il volume grezzo è poco indicativo. JobTech ha restituito 952 record nel rapporto iniziale. Confrontare i prossimi inventari per ID incrementali e candidature dirette.
