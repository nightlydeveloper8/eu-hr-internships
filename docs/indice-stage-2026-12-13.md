# Quali fonti verificare per prime

## Prova retrospettiva

Per ogni periodo ho ordinato le fonti attive per numero di ID aperti al primo snapshot, con spareggio alfabetico. Ho escluso JobTech ed EURES, che coprono molti datori. Ho contato soltanto ID assenti dal catalogo iniziale e ancora aperti alla fine. Le fonti entrate nel frattempo non fanno parte del denominatore.

| Snapshot iniziale e finale | Fonti di partenza | Nuovi ID aperti | Primi 20 | Primi 40 |
|---|---:|---:|---:|---:|
| 28 novembre – 5 dicembre, 283db61 e 7456ae1 | 384 | 34 | 28 | 31 |
| 1–8 dicembre, ccf4973 e 21bfdac | 384 | 41 | 24 | 32 |
| 5–12 dicembre, 7456ae1 e 31dee41 | 390 | 31 | 21 | 25 |

Le finestre si sovrappongono. La quota per le prime 40 va dal 78% al 91% del sottoinsieme. Nell'ultima finestra i nuovi ID aperti complessivi erano 143. Di questi 89 provenivano da EURES, uno da JobTech, 22 da fonti fuori dal gruppo di partenza e 31 dal gruppo valutato. Le prime 40 coprono quindi 25 su 143 dell'intero portale. Non limitare la raccolta a questa classifica. Riservare una quota a fonti nuove e mercati piccoli. I punteggi non sostituiscono le verifiche di accesso delle singole fonti.

Il comando `python -m scripts.vacancy_index --rank` stampa l'ordine per lo snapshot locale. Per ripetere la prova passare a `benchmark` le fonti del primo commit, i jobs del primo e del secondo catalogo e il limite. Nessuna modifica alla pianificazione.

## Indice delle vacancy

L'[estratto del catalogo del 12 dicembre](staging/board-signals-20261212.json) conserva solo le chiavi e i conteggi. Ho riconosciuto 52 identità di bacheche, tutte già rappresentate nel registro o negli host noti, comprese le fonti disabilitate. Su 30 bacheche gli URL contenevano segnali leggibili per 69 annunci, di cui 44 correnti, 18 da verificare e 7 chiusi. I percorsi con soli ID numerici non danno informazioni sul ruolo. Questi dati di controllo provengono dal catalogo, senza attribuzione a Common Crawl.

Prova live limitata alle sitemap ufficiali di quattro fonti già attive. Il filtro analizza i percorsi prima di richiedere i dettagli. Non ha generato richieste alle singole vacancy.

| Fonte | URL di offerte analizzati | Riscontri HR | GET | Byte | Secondi |
|---|---:|---:|---:|---:|---:|
| France Télévisions | 8 | 0 | 2 | 2.405 | 14,39 |
| Danish Crown | 194 | 1 | 2 | 41.608 | 9,75 |
| Girteka | 81 | 1 | 2 | 16.151 | 15,05 |
| JTI | timeout | ignoto | 2 | 252 | 24,03 |

[Cracovia](https://jobs.danishcrown.com/job/Krak%C3%B3w-Recruitment-&-Communications-Intern-31-155/1458890833) e [Vilnius](https://careers.girteka.eu/job/Vilnius-Intern-in-Recruitment-and-HR-Team/1375077055) erano già nel catalogo. Nessuna nuova candidatura provata. Una presenza in sitemap non prolunga la verifica.

## Ripristino degli indici

La [sintesi storica](ats-tenant-discovery-2026-11.json) documenta 19.482 chiavi di più piattaforme. Mancano i singoli tenant originali nel checkout, negli oggetti Git locali e nei risultati della ricerca dei file salvati. I due robots.txt di data.commoncrawl.org e index.commoncrawl.org riportano Disallow generale per i crawler con note separate per download e API. Non ho avviato una scansione automatica delle partizioni. Due GET, 388 byte, 8,50 s. Nessun recupero attribuito all'archivio storico.

Il nuovo strumento mantiene un database SQLite locale in .staging, separato dal catalogo. Conserva una sola osservazione per piattaforma, tenant, snapshot e percorso. Per gli inventari locali accetta le sei famiglie elencate in ROUTES. L'esportazione portabile include solo chiavi e identificativi dei crawl per quelle famiglie. Non è un backup automatico. I percorsi delle sitemap RMK sono ammessi solo sugli host attivi. Le tracce con URL vengono confrontate per stringa senza query e frammento, senza stabilire equivalenze fra alias.

Esempio da usare con un file inventory.json disponibile e un elenco JSON di URL pubblici già raccolti:

```sh
python -m scripts.vacancy_index --inventory .staging/ats-tenant-discovery/inventory.json --export-keys > .staging/keys.json
python -m scripts.vacancy_index --urls .staging/urls.json --snapshot 2026-12-13
```

La prova in memoria su 50.000 chiavi Recruitee sintetiche distribuite su due snapshot ha esportato 50.000 identità in 0,53 s, senza I/O di rete. Il risultato misura solo la capacità di elaborazione. Nessuna fonte abilitata.

## Verifica dopo l'integrazione

Le PR 228, 229 e 230 sono integrate in 381db44. La [raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49143426358) ha pubblicato 53853c9 e l'hash del catalogo del sito corrisponde. Da 639 a 623 correnti, da 29 a 30 dirette e da 370 a 381 lead. 1.593 ID conservati. Sono rientrate due schede, fra cui [Mynaric](https://mynaric.jobs.personio.de/job/2864862) con modulo diretto. Sono uscite 18 schede dai correnti. Dieci verifiche polacche e altre quattro sono scadute, tre schede Accor hanno perso la corrispondenza della candidatura e uno stage Randstad Italia ha superato la scadenza.

JobTech ha restituito 951 record. Da 182 annunci sono emerse 85 chiavi ATS, 47 Varbi, 20 Teamtailor, 17 ReachMee e una Recruitee. Una sola chiave con titolo HR di stage, già coperta dal servizio pubblico svedese. Nessuna espansione automatica. Il rilevamento non ha aggiunto GET.

## Randstad Polonia

Il rapporto del 13 dicembre indica 10 candidati, zero dettagli ispezionati e nessun errore. I 10 dettagli verificati nel precedente ciclo non pubblicato hanno lo stesso identificativo numerico strutturato del catalogo e un nuovo URL con UUID. La cache GitHub originaria non è stata ispezionata. Nella prova locale ho ricostruito la cache usando gli URL e i tempi dell'artefatto del gruppo 7 del run 49128840506.

La modifica proposta elimina dalla rotazione differita solo i nuovi URL UUID presenti nella sitemap Randstad PL con la stessa parte descrittiva di un URL numerico noto. La corrispondenza serve a decidere quali pagine rileggere. La verifica del contenuto e la riconciliazione degli ID restano invariate. Un URL UUID già pubblicato segue la rotazione normale. Se il datore riutilizza la stessa parte descrittiva, può essere letta una scheda in più entro il budget della fonte.

Prova live a budget invariato, 17 GET, 5.612.798 byte, 174,41 s. 10 schede selezionate, 4 verificate (106504, 94458, 106433, 105818), 6 timeout. Confronto locale tramite finalize allo stesso istante con e senza le quattro osservazioni. PL da 7 a 11 correnti e da 17 a 13 lead, zero dirette. Totale 623 → 627 correnti, 381 → 377 lead, 30 dirette e 1.593 ID invariati. Nessun recupero pubblicato dalla prova.
