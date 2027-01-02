# PP-205 — Distribuzione delle verifiche PPI

## Fase da 500
Mantenere un solo inventario e una sola esecuzione ordinaria. Il tetto di 1.010 richieste assume due letture per URL e dieci richieste di riserva. Il limite di 2.100 secondi lascia 20 minuti al resto del job di 55 minuti. Non garantisce il completamento. Dopo un esaurimento parziale ripartire dalla prima pagina rinviata ancora in lista. Il tempo di attesa per host resta invariato.

Il rapporto doc-watched-vacancies in data/coverage.json registra requests, bytes_read, duration_seconds, feed_records, unread_vacancies, resume_watch, end_streaks, retired_urls e monitored_next. Le serie iniziano con la prima raccolta dopo il merge. Una lettura fallita interrompe la serie. Il ritiro non elimina ID dal catalogo. Git conserva le versioni precedenti della lista.

## Progetto fino a 2.000 URL, da autorizzare separatamente
1. Alla preparazione congelare elenco, hash, permessi e identificativo di esecuzione. Deduplicare per URL canonico. Raggruppare per host includendo gli altri adattatori con lo stesso host.
2. Distribuire i gruppi nei 16 shard esistenti, assegnando prima quelli con durata storica maggiore allo shard compatibile meno carico. Prevedere otto gruppi logici da circa 250 pagine. Non duplicare host tra worker. Se un host supera la capacità, serializzare le pagine e usare un cursore tra cicli.
3. Fissare un tetto complessivo di 4.080 richieste distribuito in proporzione agli URL con riserva totale di 80. Rispettare robots, backoff e tempo residuo dello shard. Priorità alle verifiche vicine alle 48 ore e alle pagine rinviate. Un timeout non è una chiusura.
4. Riunire gli esiti sotto lo stesso source_id prima della riconciliazione. Rifiutare risultati duplicati o con hash diverso. In caso di shard mancante conservare la pubblicazione precedente. Nessun ritiro sulla base di esiti mancanti.
5. Provare offline 500, 1.000 e 2.000 URL con host concentrati, 429, redirect e ritardi. Confrontare per sette cicli richieste, byte, minuti runner sommati, durata massima, arretrato oltre 48 ore, stage confermati e candidature dirette distinte. Proposta di arresto se uno shard supera 45 minuti o oltre il 5% resta senza tentativo per due cicli. Tornare al pianificatore precedente preservando la lista, con rotazione entro il budget disponibile.
