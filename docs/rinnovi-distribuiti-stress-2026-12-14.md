# Rinnovi distribuiti: stress test offline

Base `bcdc784`; cron giornaliero 06:17 UTC, 16 shard e budget per fonte. Per le sitemap ordinarie di agenzia la coda attuale usa la prova pubblicata e consente rinnovi dopo 20 ore, urgenza a 36, con cooldown e un retry per prova. I checkpoint non sono prove. Le corsie EURES, Workday e lenta sono indipendenti. I 115 ripristini della PR #238 non sono nuove vacancy.

`python -m scripts.distributed_renewal_stress` richiede la storia Git dei commit `3358cb4` e `38bba36`, e legge 116 ID storici. Nessuna richiesta alle fonti. Confronta la funzione di produzione `agency_sitemap_due`, l'anticipo deterministico hash URL 20–28 ore (senza introdurre un nuovo orario di esecuzione) e una coda per età con uno slot minimo per scoperta, salvo urgenza. Gli esiti sono **una simulazione sintetica, non un replay dei risultati HTTP né una modifica di pipeline**.

Assunzioni comuni, non misurate: 18 cicli ogni sei ore in 108 ore, uno mancato a 30 ore, pubblicazione fallita a 24, due candidati nuovi per fonte e ciclo, 3 GET di inventario e 10 slot dettagli per fonte (ridotti se il massimo reale è inferiore), GET sempre riuscite; ogni richiesta occupa uno slot. Sono conteggi di selezioni ripetute, non ID distinti. Le 6 ore sono un'ipotesi di stress: il cron regolare è quotidiano e non viene cambiato. Non vengono simulati tempi, byte, retry HTTP, paginazione, errori, ID duplicati o la reale capacità residua. L'ordine viene valutato dopo la funzione attuale: la variante distribuita è una proposta conservativa, non un nuovo scheduler indipendente.

| Metrica | Attuale | Distribuita | Dinamica |
|---|---:|---:|---:|
| Scadute per osservazione; picco | 0; 0 | 0; 0 | 0; 0 |
| Rinnovi selezionati; possibili | 719; 606 | 581; 517 | 730; 596 |
| GET totali; picco per ciclo | 1.496; 111 | 1.409; 106 | 1.491; 111 |
| Candidati scoperta serviti; arretrato finale | 350; 10 | 352; 8 | 355; 5 |
| Fonti con arretrato finale | 5 | 4 | 5 |

Un secondo scenario usa il calendario giornaliero: 6 esecuzioni in 144 ore, una pubblicazione fallita a 24 ore e una esecuzione mancata a 48. Le altre ipotesi restano sintetiche. Le scadenze si contano **solo dopo i cicli eseguiti**, non durante il ciclo mancato; i conteggi non sono ID distinti.

| Metrica | Attuale | Distribuita | Dinamica |
|---|---:|---:|---:|
| Scadenze osservate; picco | 78; 45 | 78; 45 | 78; 45 |
| Rinnovi selezionati; possibili | 696; 426 | 524; 332 | 696; 409 |
| GET totali; picco | 666; 111 | 592; 111 | 666; 111 |
| Candidati tentati; arretrato | 60; 60 | 80; 40 | 77; 43 |
| Fonti con arretrato finale | 5 | 4 | 5 |

Nel calendario giornaliero la proposta distribuita non riduce il picco, e nessuna strategia riduce le scadenze osservate. Gli esiti di scoperta sono tentativi, non pubblicazioni riuscite o stage.

I candidati rinviati non sono necessariamente stage HR. Arretrato finale non dimostra esclusione permanente: servono prove su orizzonte più lungo e arrivi variabili. Il vantaggio della distribuzione è condizionato alla frequenza ipotizzata; con un solo run giornaliero gli offset potrebbero collassare nello stesso ciclo. La riduzione delle GET include meno rinnovi effettuati: non prova un risparmio a copertura equivalente. Byte e durata non sono stimabili dal costo medio aggregato senza attribuzione per richiesta e fonte.

La corsia lenta resta invariata: fixture sintetica di 39 URL, tre con prove e 36 di scoperta, limite 15 dettagli, quattro esecuzioni con una mancata e una pubblicazione fallita. Tutte le strategie ordinarie ricevono lo stesso risultato indipendente: 12 rinnovi selezionati e possibili, 72 GET ipotizzate, 96 posizioni di scoperta rinviate sommando le code, zero osservazioni scadute. Il dato non ricostruisce il vero host, crawl delay o durata e non dimostra assenza di esclusione; non sommarlo ai GET ordinari senza considerare le ipotesi.

Decisione: nessun cambio produttivo. Misurazione necessaria: acquisire in modo affidabile per più giorni, senza nuove raccolte manuali, code ordinate pre/post limite, orari di prova pubblicata e checkpoint, slot consumati da inventario/scoperta/rinnovo, URL realmente letti, esiti, byte e durata per fonte e corsia, oltre alla frequenza effettiva dei cicli. Confrontare poi strategie a pari calendario reale e budget, includendo stress su arrivi, esecuzioni mancate e pubblicazioni fallite; verificare rinnovi distinti, freschezza, latenza della scoperta e assenza di starvation.
