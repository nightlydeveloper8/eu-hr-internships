# Preavviso sui cambi di inventario e verifica delle candidature ATS

## Risultato del 13 dicembre

Il catalogo del sito letto il 13 dicembre è identico a 31dee41 del 12 dicembre alle 22:12 UTC. Una lettura, 4.113.384 byte, 9,04 secondi. Contava 638 correnti alla pubblicazione. Nel confronto temporaneo delle 10:55 UTC del 13 dicembre i due cataloghi applicano le medesime scadenze e la soglia di 48 ore. Nessun aggiornamento diretto del sito.

| Ambito | Correnti | Dirette | Lead visibili | ID |
|---|---:|---:|---:|---:|
| Tutti | 623 → 624 | 29 → 30 | 346 → 345 | 1.593 → 1.593 |
| Germania | 70 → 71 | 4 → 5 | 82 → 81 | 189 → 189 |

Un solo rientro. Il confronto non include i risultati della PR #225.

## Verifica su feed mirati

- [Mynaric, Human Resources Praktikant](https://mynaric.jobs.personio.de/job/2864862), Monaco. Il testo richiede iscrizione presso un ateneo in Germania. L'ID di catalogo a952e42ea123bbc4bcdb e la data di scoperta restano invariati. [Feed XML](https://mynaric.jobs.personio.de/xml) con 28 posizioni, una idonea. [Modulo](https://mynaric.jobs.personio.de/job/2864862/apply) con lo stesso ID, titolo e campi richiesti. Il pulsante inizialmente disabilitato è ammesso dal controllo Personio esistente con queste prove. Nessun invio o verifica del completamento. GET di robots e [privacy](https://mynaric.jobs.personio.de/privacy-policy), 89.350 byte, 16,38 secondi. Verifica vera e propria, quattro GET con robots, 448.596 byte, 21,86 secondi.
- [Berenschot](https://berenschot.recruitee.com/), 54 offerte nel [feed XML](https://berenschot.recruitee.com/api/feeds/offers.xml), zero corrispondenze secondo il classificatore corrente. Nessuna chiusura dedotta. Precontrollo e prova, quattro GET con robots, 1.703.503 byte, 24,22 secondi.

La prova Mynaric riproduce il ramo del raccoglitore generico relativo al solo tenant, con i corpi appena ottenuti. Tre letture riprodotte in entrambe le configurazioni, oltre ai robots live. L'intero giro del sito aziendale non è stato eseguito. Il metodo richiede l'adesione esplicita per quel feed, host già ammesso, osservazione corrente e prova di iscrizione richiesta dal testo. Il finalizzatore ritira la prova se il feed viene rimosso o cambia l'identità. Nessuna attivazione di nuovi datori. Dopo integrazione verificare il ramo nel ciclo ordinario, in particolare la permanenza del medesimo ID e l'assenza di richieste supplementari.

## Rilevamento anticipato

Il confronto su 30 snapshot di coverage e catalogo da db06791 a 31dee41, usando i registri di ciascuna versione, ha prodotto quattro segnalazioni per la stessa fonte, Randstad Polska. Alla prima, bf23d49 dell'11 dicembre alle 23:31 UTC, dieci dei suoi undici record non chiusi erano correnti. La loro ultima prova era del 10 dicembre alle 22:37 UTC. Restavano circa 23 ore e 6 minuti prima della perdita di freschezza. È una ricostruzione retrospettiva. Le due sitemap conservate in staging hanno restituito 974 voci e 974 UUID non riconosciuti dalla vecchia regola. La correzione è nella PR #225. Nessun accesso aggiuntivo o nuovo host.

Il flusso proposto confronta le sitemap employer-sitemap dopo la raccolta. Segnala zero URL riconosciuti oppure un calo superiore al 60% con almeno 20 URL riconosciuti nel ciclo precedente. La seconda verifica richiede due campioni dotati dei nuovi contatori. Si escludono i rapporti invariati dalle segnalazioni di calo. Le liste stagionali possono produrre falsi allarmi. Nessuna riscrittura automatica di regole, chiusura o contatto esterno.

## Scoperta ATS senza nuove richieste

Il rapporto conserva soltanto le chiavi riconosciute di al massimo 20 bacheche per fonte nelle pagine HTML già lette dal raccoglitore generico. Nessun parametro di ricerca o indirizzo completo proveniente dai collegamenti viene copiato nel nuovo campo. Vengono esclusi i canali già registrati anche se disabilitati. Gli host presenti nella vecchia cache possono indicare rinvii ad altre aziende. Vanno controllati titolarità, termini, robots e inventario prima di qualsiasi utilizzo.

Ultimo confronto fdaf9bc → 31dee41, 11 coppie fonte-bacheca e 10 bacheche distinte. Due corrispondenze con lead su host del datore già autorizzati, Mynaric e Berenschot. Le altre nove coppie sono indizi. Il solo confronto in memoria ha richiesto circa 0,02 secondi. Lo storico non contiene ancora le nuove osservazioni dai link. Gli undici canali distinti nell'intera finestra non rappresentano undici nuove candidature.

Per riprodurre il rapporto da una copia della base con la modifica applicata.

```bash
mkdir -p .staging/metrics
git show fdaf9bc:data/coverage.json > .staging/metrics/coverage.json
python3 -m scripts.inventory_signals
```

Dopo l'integrazione il risultato dettagliato è previsto in inventory-signals.json nell'artefatto catalog-and-coverage. Lo step è facoltativo per la pubblicazione, così un errore diagnostico non interrompe la raccolta.

## Francia e Italia

Nel registro 133 datori includono la Francia nel perimetro di ricerca. Per 111 il campo storico indica not-yet-confirmed. Solo 16 riportano una delle etichette di conferma di un annuncio, anche eventualmente in un altro paese. In Italia le stesse etichette compaiono per 7 datori su 327. Non è giustificato chiamare questo campione cento datori francesi con stage già dimostrati. Su 31dee41 sono da approfondire 60 record non verificati di Adecco Group in Francia senza percorso specifico confermato e 37 di Gi Group in Italia, 36 dei quali con verifica limitata all'annuncio. Non sono un incremento previsto.
