# Inventari pubblici indipendenti e aggiornamento di staging

## Misura dopo l'integrazione

Il [run 49010930187](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49010930187) ha prodotto bfca18b. Il catalogo del sito letto il 12 dicembre è identico byte per byte a quello di GitHub, aggiornato alle 18:42 UTC. Da 47f48c3 a bfca18b si passa da 648 a 638 correnti, con 29 dirette, un nuovo ID, quattro rientri, 13 chiusure, due passaggi a non verificato e nessun ID perso. Non attribuire la variazione alle PR senza un confronto controllato.

Il solo nuovo ID, fc330f6a6d0cfdb85d40, è un falso positivo. Il dettaglio EURES per lo stesso riferimento riporta directhire, team interno e richiesta di esperienza pluriennale. Controllo con robots e dettaglio, 2 GET, 10.519 byte e 16,582 s. La correzione esclude titoli tedeschi completi per ruoli di personale interni, senza generalizzare a ogni titolo contenente Intern. Replay del finalizzatore a parità di orologio, senza richieste, con 1.593 ID conservati, 638→637 correnti visibili e 29 dirette. L'ID resta reperibile come escluso per idoneità, senza inventare una chiusura.

## Paesi Bassi

[Werken voor Nederland](https://www.werkenvoornederland.nl/copyright) e [Werken bij de Overheid](https://www.werkenbijdeoverheid.nl/copyright) indicano CC0 salvo eccezioni. Nessuna immagine utilizzata. I [robots del primo](https://www.werkenvoornederland.nl/robots.txt) e [del secondo](https://www.werkenbijdeoverheid.nl/robots.txt) rispondono 200, dichiarano le sitemap pertinenti e non vietano i percorsi esaminati. Il primo esclude /login. Ritmo del pilota tre secondi o più fra accessi allo stesso host.

Le 92 voci della [sitemap stage](https://www.werkenbijdeoverheid.nl/sitemap-stages.xml) ricompaiono tutte, per segmento finale completo di riferimento, nelle 1.243 voci della [sitemap generale](https://www.werkenvoornederland.nl/sitemap-vacatures.xml). Non sommare i due inventari. Nel registro il primo host è già presente per singoli datori. Il pilota legge una sola volta l'inventario nazionale, con attribuzione del datore dalla scheda. Nessuna sostituzione delle fonti esistenti.

[Due riscontri live](staging/nl-public-2026-12-12.json). Il verificatore v2 accetta titolo, URL canonico, identificativo, JobPosting e scadenza per il livello di scheda corrente. Requisito HBO esplicito nelle due schede lette manualmente. Il filtro del codice controlla la presenza di segnali di livello, senza concludere autonomamente l'idoneità individuale. Nessuna corrispondenza esatta per URL o titolo nel catalogo a bfca18b. Rimane possibile una ripubblicazione con titolo diverso. Nessuna candidatura diretta confermata. Il redirector mmimir.nu vieta la lettura. Il controllo automatico ha bloccato anche la lettura della home del portale di candidatura Emply per un rilievo su robots. Nessun uso di percorsi esterni nel codice.

| Prova | GET misurate | Byte | Secondi |
|---|---:|---:|---:|
| Ricognizione NL su due portali, dettagli e due robots esterni | 12 | 663.875 | 65,816 |
| Prima prova NL | 4 | 459.653 | 17,541 |
| Ripetizione NL finale | 4 | 459.653 | 20,544 |
| PASS Francia con stato precedente, zero dettagli dovuti | 2 | 1.749.765 | 13,768 |

Ricognizione in tempi HTTP sommati, senza le operazioni bloccate. Prove degli script in tempo trascorso. La stessa coppia NL è ricomparsa nei due passaggi. La nuova voce olandese nel vocabolario copre la grafia con & di Personeel en Organisatie. MBO e comunicazione restano esclusi dal campione.

## Altri inventari

- Spagna, [Lanbide](https://opendata.euskadi.eus/catalogo/-/ofertas-de-empleo-de-lanbide/). La scheda indica CC BY 4.0, JSON e RSS. Il server apps.lanbide.euskadi.net ha restituito 503 per robots. Arresto prima del feed, 3 GET incluse pagina e regole del catalogo, 189.091 byte e 20,467 s.
- Germania, [Karriere.NRW](https://karriere.nrw/karriere.nrw-opendata-api.pdf). La documentazione descrive la ricerca JSON di offerte esplicitamente autorizzate come open data. Robots del portale 200 e dell'API 404, 2 GET, 210 byte e 10,828 s. La revisione automatica ha bloccato la ricerca per Praktikum. Nessuna resa attribuita.

## Aggiornamenti senza pubblicazione

La proposta public-inventories-staging.yml prevede PASS alle 04:43 e 16:43 UTC e NL alle 04:43 UTC. Solo su main e solo se PP_INVENTORY_STAGING vale enabled. Nessuna variabile configurata in questa attività. Nessun permesso di scrittura sul repository. Tetto nominale di 36 richieste giornaliere programmate tra le due fonti, senza avvii manuali. I job sono indipendenti. PASS riprende dalla cache di impronte, orari ed esiti. La perdita della cache può causare nuove letture. NL rilegge direttamente le schede e ruota la finestra se supera dieci candidati. I report di staging hanno durata di due giorni. Il flusso non modifica il catalogo e non chiude record per assenza. YAML e riepiloghi jq verificati localmente, esecuzione su Actions ancora da provare.

Ripetizione locale dalla radice con `python3 -m scripts.nl_public_inventory` e `python3 -m scripts.pass_inventory --details 10`. Prima di proporre la pubblicazione confrontare almeno sette giorni di risultati con gli inventari già attivi, misurando i candidati esclusivi, le uscite e le prove oltre 48 ore. Verificare in particolare i vincoli di studio e il collegamento fra duplicati. Tenere separati i dati di staging dai conteggi di produzione.
