# Datori che hanno già pubblicato stage HR su EURES o JobTech

## Campione e accesso

Base `7012b8c` del 7 dicembre 2026. I due servizi pubblici contribuiscono 559 record aperti o chiusi, 344 con datore omesso. Restano 112 denominazioni senza fonte attiva con lo stesso nome. Sono state confrontate anche le fonti attive per alias e gruppo, accorpando sedi e traduzioni dello stesso datore. FERCHAU unisce Heilbronn, München e Rosenheim. Gi Group unisce le denominazioni italiana e di Luzern, con fonte del gruppo già attiva. BBL e OFCL sono la stessa autorità federale svizzera. La verifica ha riguardato 103 datori senza fonte attiva dopo 3 riconciliazioni con fonti esistenti.

Il registro riporta 11 ammessi in hold, 7 esclusi per accesso o termini, 2 rinviati per la riconciliazione degli ID e 83 incerti. Per ogni riga riporta le denominazioni e gli ID di partenza, il canale individuato e l’esito delle sonde. I casi incerti comprendono i siti senza pagina identificata, i percorsi vietati o non verificabili via robots e quelli per cui il budget si esaurisce prima di confermare un formato o i termini. [Registro e graduatoria](staging/proven-hr-hirers-activation-20261207.json)

Le letture dirette hanno usato `PeoplePlacementBot/1.0`, al massimo quattro GET per datore contando robots, redirect e tentativi falliti. Gli avvii delle richieste sono stati distanziati di almeno due secondi, con crawl delay applicato per host. Robots non leggibile ha fermato l’accesso al percorso. La ricerca indicizzata e le revisioni già registrate hanno guidato la scelta degli URL. Costo delle sonde dirette **295 GET, 31.296.694 byte, 143.267 secondi HTTP**. Per 11 tentativi privi di risposta HTTP sono inclusi tempo e tentativo. I secondi HTTP sommano le durate delle richieste. Le ricerche indicizzate sono fuori da questa misura. [Criteri di accesso](../AGENTS.md#4-fonti-e-raccolta-dati)

I casi più vicini all’ammissione richiedono interventi circoscritti. Refashion mostra lo stage RH sia nell’indice Teamtailor sia nella sitemap. Il dettaglio resta fuori dal campione. Greenhouse presenta una posizione Recruiting di The Quality Group a Elmshorn, Schleswig-Holstein, che il parser attuale lascia senza paese. Vekoma pubblica uno stage HR su un tenant Recruitee distinto dal sito careers, da verificare sul suo robots e feed. La revisione precedente ha escluso EVENTIM Benelux per l’accordo preventivo richiesto dai termini del portale. [Dossier EURES](eures-to-direct-2026-11.md)

## Graduatoria del replay

| Pos. | Datore | Piattaforma | Stage HR per paese | Prova nella simulazione | Inventario |
| ---: | --- | --- | --- | --- | --- |
| 1 | Amac | Recruitee XML | 1 NL | lead | partial |
| 2 | DENYS | Teamtailor | 1 BE | lead | partial |
| 3 | Diakonie Stetten | Softgarden | 1 DE | current listing | ok |
| 4 | Perceptric AI | Indice pubblico e JobPosting | 1 SE | lead | partial |
| 5 | Ron Gastrobar Groep | Recruitee JSON | 1 NL | diretta | ok |
| 6 | WVV | Softgarden | 1 DE | current listing | partial |
| 7 | Bechtle | SAP SuccessFactors RMK | 0 | — | partial |
| 8 | BorgWarner | Workday wd5 | 0 | — | partial |
| 9 | Refashion | Teamtailor | 0 | — | partial |
| 10 | StaffPoint | Indice pubblico e JobPosting | 0 | — | partial |
| 11 | The Quality Group | Greenhouse JSON | 0 | — | ok |

Il replay finale ha riconosciuto **6 stage HR sulle fonti dei datori** (BE 1 · DE 2 · NL 2 · SE 1). Le evidenze simulano una candidatura diretta, due current listing e tre lead. Lo stage Amac corrisponde a un annuncio EURES già noto. Il campione a zero di BorgWarner comprende un solo slug HR, negli Stati Uniti. Le fonti parziali hanno risposte mancanti o coprono una parte dell’inventario.

`python3 -m collector.daily collect` ha elaborato i registri di una copia isolata in `.staging/`, prima sulla corsia ordinaria e poi su quella Workday. Sono state riprodotte solo le risposte HTTP già salvate. `collector.daily merge` ha riconciliato il catalogo nella stessa copia. I marcatori di prova misurano il comportamento del collector sulle risposte registrate. A ogni futura attivazione servono evidenza fresca e autorizzazione del maintainer.

Il primo confronto avrebbe assorbito due ID EURES di Noël Franklin e un ID JobTech di Fall Forward come duplicati delle fonti datoriali. Le due fonti sono state rimosse dalla proposta. Per Noël Franklin due record pubblici hanno lo stesso titolo e il campione ha letto un solo dettaglio. Per Fall Forward il dettaglio Teamtailor contiene lo stesso ruolo LIA che JobTech attribuisce al gruppo. Il recupero richiede un collegamento d’identità che conservi gli ID prima della deduplicazione. [Risultati e ID](staging/proven-hr-hirers-activation-20261207.json)

| Misura sul catalogo al tempo del replay | Prima → dopo |
| --- | ---: |
| ID primari distinti | 1.450 → 1.455 |
| ID primari persi | 0 |
| Stage verificati, tutti i livelli | 651 → 654 |
| Candidature dirette verificate | 32 → 33 |
| Current listing | 280 → 282 |
| Listing correnti dei servizi pubblici | 339 → 339 |
| Lead | 297 → 299 |

Il confronto usa la stessa ora e la stessa regola di freschezza di 48 ore per entrambi i cataloghi, limitandosi agli stage visibili. La ripartizione per paese nel registro conta un annuncio multicountry in ciascun paese. L’incremento di cinque ID nel replay richiede riconciliazione con eventuali copie storiche prima di stimare la crescita delle opportunità distinte.

Il provisioning lascia invariati i due registri, con 387 fonti attive prima e dopo. Ogni fonte della graduatoria è disabilitata e ogni datore corrispondente ha l’hold. I file generati dal bot sono stati ripristinati dopo i controlli.
