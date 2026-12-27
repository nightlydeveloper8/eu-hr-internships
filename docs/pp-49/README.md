# PP-49 — origine degli hold, 16 dicembre 2026

Analisi interamente offline sul commit `d536cacec33ea1321777db332160b53858923211`; nessuna fonte, hold o configurazione operativa modificata. La [diagnosi PP-44](../pp-44-diagnosi-preliminare.md) resta il contesto. [Matrice](hold-matrix.csv) e [graduatoria con evidenza](top-30-internal.csv) sono riproducibili con:

```sh
python3 scripts/hold_root_cause.py --output-dir /tmp/pp49-output
python3 -m unittest tests.test_hold_root_cause
```

Occorre avere gli oggetti Git del commit base e della sua storia. Il programma legge solo Git locale, non fa richieste. Ogni riga rappresenta una fonte soggetta a un hold di fonte o del datore; se un datore in hold non ha fonte associata tramite `company_id`, è presente una riga senza fonte. I commit nella matrice sono SHA completi, consultabili offline con `git show SHA`. `company_hold_history` e `source_hold_history` conservano i passaggi osservati, incluse rimozioni e reintroduzioni. Per l'abilitazione sono registrate anche le fonti create disabilitate. La storia considerata è quella di integrazione first-parent, non tutti i commit di sviluppo dei rami; un merge può quindi essere il primo punto di introduzione osservabile, non il primo commit autore. Il commit e la data di sospensione sono separati da quelli dell'hold.

## Risposta sulle 1.553 fonti

Sono **1.553 fonti e 1.553 aziende distinte** con status `disabled-after-14-empty-cycles` e hold attuale sul datore. Per **1.551 fonti / 1.551 aziende** l'hold attuale è stato introdotto il 25 novembre da `fb6a6b0`, [PR #146](https://github.com/nightlydeveloper8/eu-hr-internships/pull/146), insieme alla sospensione operativa motivata da produttività/costo e per impedire il ripristino tramite provisioning. Il [dossier originale](../staging/prune-generic-20261125.md) descrive 14 cataloghi pubblicati senza stage aperti attribuiti, non 14 inventari sicuramente vuoti. Si tratta di una modifica massiva registrata in Git: non è stata trovata una regola corrente che disabiliti automaticamente dopo 14 cicli. La rimozione dell'hold non è autorizzazione alla raccolta; `collector/daily.py` richiede comunque una scelta esplicita di attivazione.

Per le **2 fonti / 2 aziende** restanti, Air Liquide e Infobip, il medesimo hold #146 fu rimosso il 2 dicembre e reintrodotto il 4 dicembre da `a7b39245`, [PR #175](https://github.com/nightlydeveloper8/eu-hr-internships/pull/175), come risposta al rate limit del cluster Workday wd3. La decisione è interna, in risposta a un limite tecnico esterno. Le vecchie fonti generiche conservano lo status dei 14 cicli: non confondere quel canale con il tenant Workday che ha motivato il nuovo hold sul datore.

Questi numeri attribuiscono **l'origine dell'hold**, non ripartiscono in modo esclusivo tutti i vincoli esterni. Per esempio, nella matrice alcuni datori della #146 hanno un controllo `website_check` con robots non disponibile o HTTP 403. Non è stato svolto un riesame esaustivo e attuale di ciascun host: non è quindi possibile dare un numero affidabile di fonti senza vincoli esterni, né sommare le categorie come se fossero cause indipendenti. Nessuna assenza di prova concede accesso.

## Universo e categorie

La matrice contiene 1.772 righe: **1.646 fonti** e **1.733 company_id distinti** (compresi datori associati a fonti con hold proprio). Tra le righe, 126 sono datori in hold senza fonte collegata tramite `company_id`; 29 fonti con hold non hanno `company_id` valorizzato. Non dedurre da questo che non esistano aziende associate altrove. Le categorie sono assegnate con regole conservative al messaggio del commit del hold attuale, con precedenza all'hold specifico della fonte. Eventuali motivi simultanei compaiono nelle note e richiedono revisione. Conteggi per categoria dell'origine ricostruita, fonti / company_id distinti:

| Categoria | Fonti | Aziende |
|---|---:|---:|
| A — esclusione documentata | 2 | 1 |
| B — limite tecnico | 15 | 13 |
| C — censimento/accesso da rivedere | 7 | 131 |
| D — fonte preparata / rollout separato | 39 | 35 |
| E — costo autonomo | 0 | 0 |
| F — produttività autonoma | 0 | 0 |
| G — sospensione massiva #146 | 1.554 | 1.553 |
| H — motivo specifico non ricostruito automaticamente o fuori A–G | 29 | 2 |

Tilburg University è in H perché il motivo documentato riguarda annunci di un aggregatore terzo, fuori dalle categorie A–G; Amazon è in C per robots 403 non verificabile, senza attribuirgli un divieto espresso. Le colonne azienda possono sovrapporsi fra categorie; i 27 casi H senza company_id non si prestano a un conteggio aziendale affidabile. Zero in E/F significa nessun commit classificato *autonomamente* in quelle categorie, non assenza di motivi di costo o produttività: la #146 li comprende ed è classificata G. Le etichette C e D descrivono il processo ricostruito, non un giudizio legale. Il rilascio richiede una decisione esplicita dopo verifica di identità, host, condizioni e prova di accesso; gli hold tecnici ed esclusioni richiedono inoltre la risoluzione e il riesame del vincolo pertinente.

## Casi richiesti

- **Wilhelmina Ziekenhuis Assen:** hold e disattivazione il 25 novembre, #146, per la sospensione massiva. Ultimo report conservato parziale, non prova di inventario vuoto. L'hold impedisce il provisioning; una diversa frequenza richiederebbe una decisione separata e verifica delle condizioni.
- **O My Bag:** fonte Recruitee e datore inseriti disabilitati con hold il 13 dicembre, integrazione `d9b20c5` delle #224–#227. [Dossier](../ats-polonia-2026-12-13.md): caso HR con modulo verificato in staging; decisione sul rollout separata, non avvenuta in questa analisi.
- **The Nunatak Group:** stessa integrazione e stesso hold di rollout. Il dossier riporta una vacancy Personio verificata in staging e robots 503 sul sito aziendale separato; il problema riguarda quel sito e non va trasferito automaticamente al tenant Personio. Nessuna autorizzazione nuova.

## Produttività e limiti della graduatoria

La graduatoria contiene **19 fonti**, non 30: 15 con almeno un ID attribuito alla fonte in uno snapshot storico del catalogo e quattro casi con prova separata di staging nel dossier del 13 dicembre. Le quattro prove di staging sono segnalate separatamente e non sommate agli ID del catalogo; possono sovrapporsi ad altri canali. Non vengono aggiunte 11 fonti senza evidenza per riempire la classifica. Gli ID sono deduplicati per fonte, non per opportunità fra fonti; presenza storica non prova apertura o candidatura attuale. La graduatoria non è esaustiva delle prove conservate in tutti i dossier o artefatti non versionati. Il numero di ID in uno snapshot storico non dimostra pubblicazioni dopo la disattivazione né opportunità aggiuntive rispetto ad altri canali.

Questo audit non sviluppa lo scheduler e non dimostra un beneficio di recupero. Prossimo passo: revisione delle 19 prove, dei motivi sovrapposti e delle fonti non coperte dai dati versionati, prima di qualsiasi proposta di simulazione o cambiamento operativo.
