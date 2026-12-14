# Verifica dell’identità della posizione

Confronto fra 3358cb4 e 38bba36, cataloghi del 13 dicembre alle 21:32 e 23:28 UTC. La [raccolta](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/49178187563) precede questa modifica. Gli ID di partenza sono i record unverified classificati da scripts.lead_conversion_audit.reason_category nelle tre categorie sotto.

| Categoria | Prima | Dopo | Errore osservato nelle ultime 48 ore |
|---|---:|---:|---:|
| application-id-not-matched | 23 | 19 | 11 |
| vacancy-identity-mismatch | 15 | 15 | 2 |
| application-identity-mismatch | 6 | 6 | 6 |

Tre ID già noti sono stati riconfermati allo stesso URL dalla sitemap Accor. JID 100313 in Spagna, 101855 e 101823 in Francia. Sono annunci correnti senza verifica del modulo. Yobbers resta da verificare per budget esaurito. I 40 rimasti sono in FR 16, NL 13, DE 6, IT 2, BE 2 e HU 1. La data dell’errore serve a distinguere problemi recenti e storici. Non certifica disponibilità.

## Regole aggiuntive

- Quattro dei 19 link senza corrispondenza presentano un numero pubblico finale di tipo jid e un UUID in catalogo (Sopra Steria 3, Accor 1). Se il dettaglio corrente espone un unico JobPosting con UUID, un link osservato sullo stesso host che ripete il numero pubblico nel percorso /apply/numero o nei parametri esatti jid oppure jobId può guidare una lettura. Il modulo deve essere unico e attivo, con titolo H1 identico e un solo JobPosting che confermi titolo e UUID. Nessuna deduzione di indirizzi. I percorsi di prova sono sintetici.
- Per una pagina di candidatura con titolo generico si richiedono un identificativo strutturato univoco nel dettaglio, lo stesso ID nell’URL finale e nel campo nascosto del modulo, titolo esatto come etichetta accessibile del modulo e controlli di candidatura attivi. Restano i controlli su scadenze, host e redirect. Fra i sei errori, quattro sono Dassault, uno Kenonz e uno DeFabrique. Non sappiamo se espongano questi campi.
- Nessun allentamento del controllo sul titolo del dettaglio. Dei 15 errori in questa categoria, 11 sono su SmartRecruiters e uno su Workday wd3, entrambi sospesi. Gli altri tre rimangono senza conferma.

## Risultati e costi

I due esempi principali di tests/test_application_identity.py passano da zero a due verifiche sintetiche positive. Tre letture simulate prima, quattro dopo. I casi negativi coprono ID in conflitto, URL di tracciamento, duplicati, form disabilitato, titolo errato, host diverso e redirect. Nella prima regola al massimo una richiesta aggiuntiva per annuncio entro i limiti esistenti. La seconda riusa il documento già letto.

Replay delle copie storiche in tests/fixtures/sprint18-batch2, verificando gli hash disponibili. AXS 24173 ha un ID di candidatura presente soltanto nel link. Per DeFabrique manca la copia del modulo esterno. Nessuna conferma, due dettagli locali per 244.002 byte decompressi, circa 0,2 s, zero GET del collector. Cinque tentativi esterni sui robots degli host di Sopra Steria, Dassault (due), Tyche Bank e Roland Berger. Solo www.3ds.com leggibile, host di candidatura non verificabile. Nessuna richiesta successiva alle schede. Tempi e traffico del servizio esterno non disponibili.

## Dato operativo separato

Il totale degli annunci aperti è passato da 623 a 519. Fra gli ID precedentemente aperti, 116 hanno perso la prova per decorso delle 48 ore, tutti con ultima verifica l’11 dicembre alle 23 UTC. Un altro ID ha perso la conferma per un motivo diverso. Sono tornati fra gli aperti dieci ID Randstad Polonia e i tre Accor. Nessuna conclusione sulla chiusura di queste offerte. Verificare separatamente l’intervallo di aggiornamento delle agenzie e la disponibilità della raccolta programmata.
