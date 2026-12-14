# Perché 116 annunci hanno perso la verifica

Le 116 posizioni erano aperte in 3358cb4, poi da verificare per scadenza della prova in 38bba36. Gli orari sotto sono UTC. Il 13 dicembre alle 23:28 il catalogo aveva 519 annunci aperti, 30 candidature dirette e 485 da verificare. Tutti i 1.593 ID sono rimasti presenti.

| Paese | Verifiche scadute | Annunci riconciliati nella raccolta non pubblicata |
|---|---:|---:|
| Italia | 69 | 68 |
| Spagna | 20 | 20 |
| Paesi Bassi | 18 | 18 |
| Danimarca | 7 | 7 |
| Ungheria | 2 | 2 |

## Sequenza verificata

1. L’ultima conferma pubblicata risaliva all’11 dicembre intorno alle 23:27. Il 12 dicembre le raccolte delle 18:38, 20:20 e 22:09 sono passate prima del limite di 24 ore fra letture. La [segnalazione sui ritardi](https://github.com/nightlydeveloper8/eu-hr-internships/issues/191) riguarda anche il 13 dicembre.
2. Il 13 dicembre la [raccolta 49128840506](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49128840506) ha scritto i checkpoint fra i tentativi 1 e 2. Il job publish ha respinto i risultati per identificativi di esecuzione discordanti. La correzione al run ID è già in main. Il controllo di coerenza rimane attivo.
3. Esaminati separatamente gli archivi GitHub dei gruppi 0, 6, 9, 11, 12, 13, 14 e 15 dopo verifica SHA-256. Per le dieci fonti interessate erano presenti 107 corrispondenze dirette di ID e otto con lo stesso URL e un ID provvisorio diverso. La funzione align_observations riconcilia 115 ID. Le prove riguardavano 98 annunci da sitemap e 17 da Teamtailor, senza dimostrazione di candidatura diretta. Il dettaglio Synergie Italia 364770 ha restituito 404, con scadenza indicata il 13 dicembre alle 23:59. Nessuna importazione da archivi di tentativi diversi.
4. I log di tutti gli otto gruppi della [raccolta successiva](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49143426358) confermano il ripristino di cache con chiavi del run 49128840506. Intorno alle 17:58 le letture recenti hanno rinviato i rinnovi anche se la verifica pubblicata aveva oltre 42 ore. Synergie ha restituito ancora 404. Nella [raccolta delle 23:28](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49178187563) le verifiche pubblicate hanno superato 48 ore.

## Modifica

Solo per le sitemap ordinarie già gestite dalla coda delle agenzie. Il controllo usa l’ora dell’ultima verifica pubblicata per URL e quella del report per fonte. Consente il rinnovo da 20 ore anziché 24 per prove di età compresa fra 20 e 72 ore. Fra 36 e 72 ore assegna priorità e permette un tentativo anticipato per la stessa prova. Attesa minima di sei ore, ridotta a un’ora se il checkpoint è successivo al report pubblicato. Un indicatore nel checkpoint evita di ripetere il tentativo anticipato a ogni esecuzione. Rimangono i controlli ordinari sulle modifiche dichiarate dalla sitemap e sulle nuove pagine. Un errore di dettaglio registra il tentativo senza certificare disponibilità.

Nessuna modifica ai controlli di identità, alla finestra di validità di 48 ore, al canale lento, agli host, ai limiti di richieste o alla pianificazione. Nessuna esecuzione aggiuntiva se il workflow non parte. Una coda piena può rinviare le scoperte meno urgenti.

## Misura riproducibile

Eseguire `python3 -m scripts.agency_renewal_replay` con la cronologia Git disponibile. Il replay ricostruisce i tempi dei checkpoint dagli orari delle fonti, assume lastmod invariato e confronta separatamente le decisioni di ogni ciclo. Non sommare i risultati. Le cache binarie non sono state lette.

- Alle 20:20 del 12 dicembre, ipotizzando cache allineata all’ultima prova, da 0 a 116 dettagli in coda.
- Alle 17:58 del 13 dicembre, impostando la cache sugli orari del run fallito, da 0 a 115 dettagli in coda oltre all’unico 404 già osservato. Il numero misura la selezione prima dei limiti di tempo, non le riconferme.
- Replay locale in 1,48 secondi, zero GET e zero byte del collector. Il run fallito ha usato sulle dieci fonti 265 richieste, 111.026.480 byte e 672,78 secondi cumulativi. Il successivo 32 richieste, 6.818.057 byte e 67,2 secondi cumulativi. Il costo dopo integrazione dipenderà dagli esiti del sito e dal budget residuo.

Controllare agency_renewals_due nei report delle fonti e confrontare i singoli ID con il catalogo della prima esecuzione riuscita. Una verifica nuova deve venire dalla fonte ufficiale, mai dal solo checkpoint.
