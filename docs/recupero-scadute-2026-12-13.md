# Verifiche scadute e recuperi per ID, 13 dicembre 2026

Catalogo 53853c9 delle 18:01 UTC. Dei 381 record da verificare, 110 hanno prova scaduta, 127 non hanno ingresso di candidatura accertato e 144 hanno altri motivi. Nessun recupero live attribuibile a questa modifica.

| Ultima osservazione sulla fonte | ID scaduti | Decisione |
|---|---:|---|
| Errore della fonte | 27 | Tutti Bosch. Errore HTTP 404, sospendere le richieste di dettaglio finché non torna l’inventario |
| Errore sulla stessa URL in raccolta parziale | 8 | Cinque 404, tre 410. Nessuna chiusura dedotta automaticamente |
| Parziale senza errore corrispondente | 40 | Separare rinnovi da assenze. Cinque EURES già oggetto della PR #232 |
| Fonte con esito positivo | 35 | Nessuna conferma individuale. Undici Randstad PL già oggetto della PR #231 |

Per paese DE 51, NL 17, PL 12, IT 9, FR 8, ES e BE 3 ciascuno, AT 2, LU CH SE HU GB 1 ciascuno.

## Confronto su ID invariati

```sh
python3 -m scripts.expired_recovery
git show ecb54ec:data/catalog.json > /tmp/old-catalog.json
git show ecb54ec:data/coverage.json > /tmp/old-coverage.json
python3 -m scripts.expired_recovery /tmp/old-catalog.json /tmp/old-coverage.json
```

Dal 10 dicembre alle 22:41 UTC al 13 dicembre, 92 verifiche inizialmente scadute, 88 irrisolte, 2 chiuse e 2 tornate aperte con prova v2 successiva alla base. Entrambe Gi Group Italia, livello annuncio, nessuna prova di candidatura diretta. La base precedente dcc04ab del 9 dicembre aveva 86 scadute, con 2 recuperi e 3 chiusure. I gruppi si sovrappongono. La misurazione confronta gli estremi, non conta recuperi intermedi poi scaduti.

## Modifica proposta

Gi Group utilizza una pausa di 120 secondi. L’ultimo rapporto contiene 34 righe raccolte, 8 tentativi di dettaglio e un arresto per tempo residuo insufficiente. La coda piena ora anticipa al massimo una scheda scaduta dopo i rinnovi prioritari. Deve essere dovuta e presente nella sitemap corrente. Il limite di 15 resta invariato. Si può rinviare una scoperta di una posizione. Nessun cambio a idoneità, scadenze o chiusure. Un solo candidato attuale, 1418491, subordinato alla sua presenza nell’inventario successivo.

Simulazione con 5 rinnovi e una scheda scaduta ultima in coda, tutte le letture dovute. Su 15, 18 e 34 righe passa rispettivamente dalla posizione 15, 18 e 34 alla sesta. A 8 righe la coda resta invariata. Zero GET e byte del collector nel replay. Il numero di richieste reali e le riconferme vanno misurati dopo eventuale integrazione.

## SuccessFactors

Lo strumento separato seleziona per revisione solo ID con prova precedente tra 48 ore e 14 giorni e senza scadenza nota superata. Su 11 record, 5 BMW, 2 Provinzial e 3 Schaeffler superano il filtro. La funzione probe richiede un client con budget, legge robots e sitemap, poi al massimo un dettaglio non presente tra i candidati restituiti. Verifica coincidenza ID, ruolo, paese, idoneità e segnali della pagina. Non scrive né certifica annunci. Nessuna chiamata dalla raccolta quotidiana.

Quattro tentativi esterni di consultare robots.txt (Bosch e tre host RMK) senza risposta leggibile. Nessun successivo accesso alle schede, byte e tempi di trasporto non disponibili. Confronto locale e selezione circa 0,16 s nella prova sul 9 dicembre. Prossimo passo misurare su raccolte successive il tasso di riconferma per ID e l’eventuale rinvio delle nuove scoperte.
