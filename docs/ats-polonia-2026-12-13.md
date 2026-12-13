# Ripristino della Polonia e quattro stage con modulo ufficiale

Il confronto usa il catalogo 31dee41 del [repository](https://github.com/nightlydeveloper8/eu-hr-internships/commit/31dee41), identico byte per byte al sito al controllo del 13 dicembre. Il file è aggiornato al 12 dicembre alle 22:12 UTC. Alla pubblicazione contava 638 correnti, 29 dirette e 334 lead visibili. Alle 06:15 UTC del 13 dicembre il frontend ne conta 624 correnti perché 14 verifiche hanno superato le 48 ore. Il finalizzatore esclude anche uno stage Randstad Italia con scadenza passata. A parità di orologio, 06:20 UTC, il confronto temporaneo restituisce i risultati seguenti.

| Scenario | Correnti | Dirette | Lead visibili | ID |
|---|---:|---:|---:|---:|
| Controllo | 623 | 29 | 346 | 1.593 |
| Correzione fonte PL già attiva | 633 | 29 | 336 | 1.593 |
| Solo quattro nuove fonti simulate | 627 | 33 | 346 | 1.597 |
| Combinato simulato | 637 | 33 | 336 | 1.597 |

Nessuna perdita di ID, seconda finalizzazione con lo stesso insieme di ID. Incrementi di dirette FR 3 → 4, DE 4 → 6, NL 16 → 17. Correnti FR 106 → 107, DE 70 → 72, NL 213 → 214, PL 7 → 17. Non si può escludere una copia anonima su un altro portale. Non è stato scritto il catalogo di produzione. Il merge della correzione PL avvierebbe il normale ciclo di raccolta. Le quattro nuove fonti rimarrebbero disabilitate con i datori in hold.

## Polonia

Le due sitemap già autorizzate [principale](https://www.randstad.pl/sitemaps/jobs/sitemap-jobdetails.xml) e [interna](https://www.randstad.pl/sitemaps/jobs/sitemap-jobdetails-internal.xml) contengono 963 e 11 riferimenti. Il formato numerico precedente non ne selezionava nessuno. Entrambe ora usano il percorso polacco znajdz-prace con UUID. La regola riconosce solo questo formato sul dominio già approvato. La selezione per ruolo restituisce nove più una scheda. I dieci identificativi numerici nel JobPosting coincidono con quelli storici. Restano invariati ID di catalogo e date della prima scoperta. Nessuna candidatura diretta attribuita.

Le letture hanno incluso un timeout sul dettaglio e la ripresa delle sole schede mancanti. Replay sui corpi acquisiti usando gli URL canonici senza barra finale. Anche la prova live senza barra finale ha restituito HTTP 200 e lo stesso ID 106504. Costi delle prove PL inclusi robots e ripresa, 19 richieste conteggiate dal client, 7.759.761 byte e circa 121,45 secondi cumulativi. Il costo del prossimo ciclo su GitHub può differire. Verificare assenza di errori di inventario, conservazione degli ID e freschezza, senza inferire chiusure da assenze.

## Nuove fonti in hold

- [Kickmaker, Parigi](https://jobs.lever.co/kickmaker/cbb4e455-1d74-4825-a04e-34d3ad2f886e). Stage di fine studi nel team HR. Prima 0 corrispondenze su 48. Dopo la correzione una candidatura Lever verificata. La regola richiede contesto HR, ricerca di candidati e reclutamento. Esclusa la variante Sales.
- [IMAP, Düsseldorf e Berlino](https://imap-gmbh-1.jobs.personio.de/job/1034236). Iscrizione richiesta dopo il quarto semestre. Un solo ID per le due sedi. Esclusa la posizione 2914552, valutazione di programmi pubblici senza evidenza HR sufficiente.
- [The Nunatak Group, Monaco](https://nunatak.jobs.personio.de/job/2905920). Studi in corso dal sesto semestre oppure conclusi. La scheda è accessibile anche a laureati. Portale Personio controllato, sito aziendale separato non consultato oltre robots 503.
- [O My Bag, Amsterdam](https://omybag.recruitee.com/o/hr-stage). Percorso HBO o WO, febbraio 2027. Feed XML e modulo Recruitee pubblicato dallo stesso datore.

Le quattro verifiche usano i metodi v2 esistenti, con nuovi controlli linguistici e requisiti espliciti di studio. Risposte riutilizzate localmente con le configurazioni definitive. Nessuna candidatura inviata. La rilevazione di prova IMAP comprende il costo della scheda poi scartata. I quattro campioni hanno richiesto 19 GET, 3.941.411 byte e 74,71 secondi cumulativi. Non estrapolare la resa a campioni casuali.

## Limiti e costi di ricerca

Oltre alla Polonia, precontrolli e letture ATS complessivi, incluse prove infruttuose e le quattro precedenti, 77 richieste conteggiate, 31.548.835 byte e 320,4 secondi sommando i tempi per fonte. Il controllo separato del catalogo del sito ha richiesto un GET, 4.113.384 byte e 5,17 secondi. Costi del client, escluse ricerche web. Nessuna nuova pianificazione.

Hotel Beveren e API europea Greenhouse per JD Sports France sospesi per robots 503. Heritage Holdings indica studi conclusi e il feed rinvia al dominio europeo. Nessuna promozione. Gli annunci indicizzati DIM erano già chiusi nel catalogo. Utilizzare i motori di ricerca solo come segnale iniziale e misurare il rendimento sui feed e moduli ufficiali. Il campione francese non dimostra cento aggiunte.
