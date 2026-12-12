# Quali canali aumentano gli stage distinti?

## Prova del 12 dicembre

Il comando `python3 -m scripts.promotion_preview` richiede Node e Python. Sostituisce il comando NL nel flusso di staging della PR #222, sempre disattivato. Riutilizza in memoria sitemap e pagine dello stesso ciclo, con divieto di accessi esterni nella seconda verifica. Il test live ha richiesto 4 GET, 459.653 byte e 21,8 secondi inclusa la simulazione. Nessun GET aggiuntivo per confrontare i cataloghi.

| Ambito | ID prima e dopo | Correnti prima e dopo | Dirette | Lead visibili |
|---|---:|---:|---:|---:|
| Tutti | 1.593 → 1.595 | 637 → 639 | 29 → 29 | 335 → 335 |
| NL | 606 → 608 | 214 → 216 | 16 → 16 | 77 → 77 |

Il riferimento è il replay di bfca18b con la [correzione tedesca](inventari-pubblici-2026-12-12.md) già applicata. Il sito al momento della verifica riportava 638 correnti. Per i lead si usa opportunityCounts del frontend, che esclude chiusi e record nascosti. I due stage della PR #222 sono gli stessi della prova e vanno contati una sola volta.

- [Rechtbank Noord-Nederland, Groningen](https://www.werkenvoornederland.nl/vacatures/stage-personeel-organisatie-RO-2026-9134), scadenza indicata 25 dicembre.
- [Ministero degli affari sociali, Den Haag](https://www.werkenvoornederland.nl/vacatures/meewerkstage-campus-recruiter-SZW-2026-1910), scadenza indicata 22 dicembre.

Il controllo ripete process_source per il singolo URL con il datore della scheda e confronta due finalizzazioni temporanee allo stesso istante. Blocca prove discordanti, candidature dirette, record scaduti e modifiche ai record preesistenti rispetto al controllo. Zero ID persi. Il filtro prudenziale sul titolo può scartare offerte omonime. Un errore di formato può interrompere il campione. Nessuna chiusura per assenza. Prima della pubblicazione servono un ciclo di riconferma e ritiro, verifica delle sovrapposizioni con le fonti attive e autorizzazione. PASS resta separato.

## Portali specializzati

Controlli preliminari e confronto agenzia inclusi, 37 GET, 3.391.171 byte e 235,783 secondi sommando le singole richieste, incluse risposte di errore. Nessuna acquisizione quotidiana aggiunta.

- [Stageplaza HBO HR](https://stageplaza.nl/stage/hr-hrm/hbo/), quattro pagine, 37 ID. Il classificatore sui soli titoli ne seleziona 7 con 5 titoli distinti. Coppie 150445/150446 e 151511/151512 da non sommare senza conferma. La [sitemap](https://stageplaza.nl/sitemap-internship.xml) generale conta 464 URL di stage di ogni tipo. [Robots](https://stageplaza.nl/robots.txt) con intervallo di cinque secondi, [condizioni](https://stageplaza.nl/beleid/voorwaarden/) §14 con diritti riservati. Solo scoperta.
- Per Jeff & Jill, dopo i controlli [sul sito](https://www.jeffjill.nl/algemene-voorwaarden/) e [sul portale](https://jeffjill.recruitee.com/robots.txt), nessuno dei 24 titoli [ufficiali](https://jeffjill.recruitee.com/api/offers/) conferma lo stage. Nessun nuovo annuncio ammesso. Gli altri titoli restano da qualificare.
- [ESPA](https://www.espauk.com/job-sitemap.xml) espone sette URL senza segnali HR nei percorsi. [Training Experience](https://www.trainingexperience.org/sitemap.xml) non presenta un indice dedicato riconoscibile. Risultati limitati alle sitemap.
- Arresto ai robots per [ErasmusIntern](https://erasmusintern.org/robots.txt) (403) e [Internship Italy](https://www.internshipitaly.it/robots.txt) (503). [Spain Internship](https://spain-internship.com/terms-and-conditions-spain-internship) limita l'automazione, feed escluso.

## Reti di agenzie

Confronto con scripts/catalog_growth.mjs tra 82ff1e1 del 6 dicembre e bfca18b del 12 dicembre. Su tutto il portale 585 → 638 correnti, 139 ID nuovi tra i correnti, due nuovi con candidatura diretta, 59 rientri e 145 uscite dal conteggio. Le fonti abilitate con staffing_agency più employer-adecco-group producono 164 correnti, 17 ID nuovi e zero dirette. Alcune verifiche sono parziali o fallite, dunque non si può dedurre un tasso giornaliero stabile.

Adecco Group passa da zero a 38 correnti, tutti in Francia. Solo tre ID sono nuovi. Ultimo controllo parziale con 176 richieste contro cinque di Adecco Italia (31 correnti, quattro ID nuovi nel periodo). I costi riguardano il singolo controllo, i nuovi ID l'intero intervallo. [Limiti del percorso di candidatura](lead-adecco-entry-2026-11-21.md). Il [sito globale Randstad](https://www.randstad.com/terms-and-conditions/) richiede autorizzazione per ricerche automatizzate al §3.3. Valutare i domini nazionali separatamente.

Priorità proposta per sette giorni di staging autorizzato: misurare nuovi ID confermati, dirette, uscite e richieste per fonte e paese. Controllare prima le fonti che perdono la verifica più spesso. Evitare di proiettare i 38 rientri e ingressi di Adecco Group su altri paesi.

## Perché 145 ID sono usciti dai correnti

Incrocio per ID dei due snapshot con gli stessi filtri di catalog_growth.mjs. Tutti gli ID rimangono nel catalogo.

- 119 chiusi dal sistema, di cui 102 con risposta 404 da EURES, 10 ritirati per le condizioni della fonte L’Oréal, cinque per scadenza, uno con candidatura disabilitata e uno senza motivazione nel campo closure_reason. Il ritiro di una fonte non dimostra la chiusura del posto.
- 25 con stato stale, tra cui BMW Group (3), Randstad Italia, Tempo-Team NL e Schaeffler (2 ciascuno). Controllare se il dettaglio ufficiale figura ancora in inventario prima di investire ulteriori richieste. Nessuna riapertura sulla sola base della vecchia verifica.
- Uno ancora elencato da un servizio pubblico ma oltre la soglia di 180 giorni.

Anche recuperando tutti i 25 casi di freschezza, il divario verso 20.000 resterebbe molto ampio. Misurare l’apporto di inventari nazionali indipendenti al netto di EURES.
