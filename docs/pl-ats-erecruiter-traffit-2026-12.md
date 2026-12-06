# eRecruiter e Traffit per i datori polacchi in hold

Verifica del 6 dicembre 2026 su `main` `a79160a`. La [PR #181](https://github.com/nightlydeveloper8/eu-hr-internships/pull/181) riguarda ATS già supportati e lascia fuori queste due piattaforme. Si mantengono disabilitate le due fonti Traffit preparate e in hold tutti e cinque i datori individuati. Il [registro di staging](staging/pl-ats-activation-20261206.json) elenca prove ed esiti.

## Accesso e condizioni §4

Controlli diretti con `PeoplePlacementBot/1.0`, senza credenziali o CAPTCHA, almeno due secondi fra GET dello stesso datore. Applicati [RFC 9309, §2.2–2.3](https://www.rfc-editor.org/rfc/rfc9309.html#section-2.2) e il criterio più restrittivo di AGENTS §4 per 401, 403, 429, 5xx, timeout e challenge. Nessun robots esaminato ha reindirizzato. Le letture dei testi legali usano anche documenti ufficiali indicizzati. La tabella riguarda gli host e percorsi osservati il 6 dicembre.

| Host e robots | Risposta e decisione per i percorsi osservati |
|---|---|
| [erecruiter.pl](https://erecruiter.pl/robots.txt) | 200. `User-agent: *` esclude, fra gli altri, `/Offers/`, `/AsyncRecruitments/` e `*/FormTemplates/*`. |
| [system.erecruiter.pl](https://system.erecruiter.pl/robots.txt) | 200, `User-agent: *`, `Disallow: /`. I form e gli altri percorsi su questo host sono esclusi. |
| [skk.erecruiter.pl](https://skk.erecruiter.pl/robots.txt) | 404 ordinario. `/Offer.aspx` è consentito dal robots. L'evidenza pregressa riguarda un singolo dettaglio, senza inventario eRecruiter dimostrato. |
| [kariera.hicron.com](https://kariera.hicron.com/robots.txt) | 200, gruppo `*` con `Disallow:` vuoto. Il modulo ATS è su `system.erecruiter.pl`, con le regole di quell'host. |
| [kariera.ttpsc.com](https://kariera.ttpsc.com/robots.txt) | 200. Il gruppo `*` consente `/`, `/sitemap-joboffers.xml` e le altre sitemap, ed esclude `/api/` e `/_next/`. Le sitemap sono del datore. |
| [www.bidfood.pl](https://www.bidfood.pl/robots.txt) | 200, `User-agent: *`, `Allow: /` e sitemap del datore. Il modulo ATS è su `system.erecruiter.pl`. |
| [traffit.com](https://traffit.com/robots.txt) | 200. Il gruppo `*` esclude alcuni file in `/arek_files/`. `/pl/terms-pl/` è consentito. |
| [api.traffit.com](https://api.traffit.com/robots.txt) | 200 HTML della documentazione API, non un robots affidabile per l'ammissione di percorsi su questo host. Il feed è servito direttamente dal tenant e la documentazione è stata consultata come riferimento. |
| [soflab.traffit.com](https://soflab.traffit.com/robots.txt), [helprise.traffit.com](https://helprise.traffit.com/robots.txt), [jit.traffit.com](https://jit.traffit.com/robots.txt) | Ciascuno 404 ordinario della piattaforma, senza challenge osservata e senza restrizioni per il feed. |
| [traffit.traffit.com](https://traffit.traffit.com/robots.txt) | 404 ordinario. Sul tenant di Traffit è stato letto lo script pubblico del widget per confermare il percorso usato dalle career. |
| [jit.team](https://jit.team/robots.txt), [helprise.eu](https://helprise.eu/robots.txt), [soflab.pl](https://soflab.pl/robots.txt) | I primi due rispondono 200, con restrizioni su percorsi amministrativi o parametri di navigazione. `soflab.pl` non ha fornito una risposta HTTP al tentativo diretto e rimane fuori dalle letture automatizzate. Il feed SOFLAB usa esclusivamente il tenant sopra. |

### eRecruiter — fermo sui percorsi del lotto

- **Piattaforma.** Il regolamento SaaS §2.1 circoscrive il testo alle parti degli accordi. Il §6.8–10 limita l'uso contrattuale dell'applicazione, la messa a disposizione a terzi e la copia dei suoi elementi. Il regolamento dell'account candidato §6.6–7 prevede la risoluzione per copia, diffusione o interferenza con il servizio. La guida carriera distingue i siti del datore, i widget e le integrazioni concordate con eRecruiter. Testi consultati il 6 dicembre 2026. [Regolamento SaaS](https://erecruiter.pl/_files/Regulamin-swiadczenia-uslugi-eRecruiter.pdf#page=5), [regolamento candidato](https://erecruiter.pl/_files/konto_kandydata/Regulamin_swiadczenia_uslugi_Konto_Kandydata_2020-04-01.pdf#page=4), [guida alla pubblicazione](https://pomoc.erecruiter.pl/en/articles/9357550-how-can-you-integrate-the-erecruiter-system-with-your-career-web-page).
- **Hicron.** La privacy della career, aggiornata il 20 ottobre 2022 e consultata il 6 dicembre 2026, tratta registri HTTP al §I e rinvia alla disciplina dei siti esterni al §V. Il percorso eRecruiter collegato è vietato dal robots di `system.erecruiter.pl`. [Privacy della career](https://kariera.hicron.com/en/privacy-policy/).
- **Transition Technologies PSC.** L'informativa ufficiale consultata il 6 dicembre 2026 ai §§II e X disciplina trattamento e perimetro del profilo social. Non sono stati verificati termini specifici della career o un feed eRecruiter pubblico per il datore. [Informativa TT PSC](https://cdn-ttpsc.ttpsc.com/content/uploads/legal-documents/TT-PSC-Information-Clause-in-connection-with-the-processing-of-personal-data.pdf#page=2).
- **Bidfood.** La privacy ufficiale consultata il 6 dicembre 2026 ai punti 2–3 disciplina contatti, marketing e profilazione. La pagina offerte collega a `system.erecruiter.pl` per candidature spontanee e descrive il consenso per le selezioni future. Il robots di `system.erecruiter.pl` vieta il form. Bidfood serve come terzo riscontro sui clienti della piattaforma, fuori dall'inventario CEE. [Privacy](https://www.bidfood.pl/pl/polityka-prywatnosci), [offerte del datore](https://www.bidfood.pl/oferty-pracy), [caso cliente eRecruiter](https://media.erecruiter.pl/case-studies/automatyzacja-rekrutacji-w-rozbudowanej-organizacji/).

Condizione 1 fallita sul percorso Hicron e sul form Bidfood. Per PSC Transition il robots del dettaglio è permissivo, ma il formato pubblico d'inventario e i termini applicabili al percorso rimangono non verificati (§4, condizioni 2–4). I link eRecruiter al dettaglio e ai form sono stati riusati come prova d'inventario senza visitarli con il bot. Raccolta, adattatore e replay eRecruiter si fermano qui. La prossima verifica utile è un inventario eRecruiter pubblico, documentato e consentito, presso un datore in hold.

### Traffit — ammesso sul feed pubblico del widget

- **Piattaforma.** Il regolamento polacco §§II.13–14 e III.1 riguarda il servizio a conto. I §§III.15 e IV.2(c–d) riservano i diritti sul sistema e limitano copia e uso da parte di clienti e utenti del conto. La guida ufficiale descrive esplicitamente il prelievo automatico e la visualizzazione degli annunci pubblicati tramite l'API pubblica gratuita. La documentazione API, sezione *Get active job posts feed*, indica `GET /public/an/list/` senza autorizzazione. Le career JIT e SOFLAB fanno riferimento a `/public/an/generateJs/`; lo [script Traffit](https://traffit.traffit.com/public/an/generateJs/) richiama `public/an/list/` via GET. Testi consultati il 6 dicembre 2026. [Regolamento polacco](https://traffit.com/pl/terms-pl/), [guida API](https://knowledge.traffit.com/en/articles/9538662-public-integration-api-in-traffit), [riferimento API](https://api.traffit.com/#header-get-active-job-posts-feed).
- **Helprise.** L'informativa aggiornata il 14 settembre 2026, §§3–4, descrive il trattamento dei dati nei servizi e nelle selezioni. La career ufficiale rinvia alla privacy e il tenant pubblico è intestato a Helprise. Nessun divieto di accesso automatizzato agli annunci trovato nei testi ufficiali esaminati il 6 dicembre 2026. [Privacy](https://helprise.eu/privacypolicy), [career](https://helprise.eu/careers), [tenant](https://helprise.traffit.com/career/).
- **SOFLAB.** L'informativa ufficiale, sezione B sul reclutamento, disciplina finalità e durata del trattamento dei dati inviati. Il tenant pubblico è intestato a SOFLAB. Nessun divieto di accesso automatizzato agli annunci trovato nei testi ufficiali esaminati il 6 dicembre 2026. [Privacy](https://soflab.pl/wp-content/uploads/2025/04/Polityka-Prywatnosci.pdf#page=3), [tenant](https://soflab.traffit.com/career/).
- **JIT Team.** L'informativa punto 7b disciplina consenso e trattamento dei candidati. Nessun divieto di accesso automatizzato agli annunci trovato nei testi ufficiali esaminati il 6 dicembre 2026. Il feed è pubblico. La pagina successiva dell'inventario è arrivata troncata, quindi JIT resta in hold senza fonte preparata. [Privacy](https://jit.team/privacy-policy/), [career ufficiale](https://jit.team/career/), [tenant](https://jit.traffit.com/career/).

Condizioni 1–4 verificate per il JSON pubblico dei tenant Traffit leggibili. Budget per fonte di **8 GET, 45 s, pausa minima 2 s**, elevata se il robots indica un crawl delay maggiore. Un errore di accesso interrompe la lettura senza ripiego sulla raccolta generica. Il client di raccolta applica il robots del tenant prima del feed. L'adattatore usa `advertPublishId`, controlla coerenza del totale e duplicati tra pagine, usa soltanto località pubblicate e distingue la presenza nel feed dalla candidatura diretta verificata. Il feed non produce chiusure per assenza in questa preparazione.

## Inventario dei datori

Incrocio offline di 1.758 datori in hold, di cui 101 con `PL` in `target_countries` su questa base, e 545 righe staging, presenti sia in JSON sia in CSV. I 99 PL erano il conteggio nella base della diagnosi del 5 dicembre. Risultato: cinque datori in hold con evidenza ATS, due eRecruiter e tre Traffit. Il confronto usa gli URL registrati e gli indizi CEE. Gli ATS dei datori privi di indizi restano sconosciuti. L'inventario riusa l'evidenza salvata e ha impiegato al massimo tre GET dirette per datore, inclusi i robots già controllati per l'accesso. La registrazione dei feed per il replay è un passaggio successivo. [Staging CEE](staging/cee-member-candidates-2026-12-04.json).

| Datore | Prova dell'ATS | Esito |
|---|---|---|
| Hicron | Form `system.erecruiter.pl/FormTemplates/RecruitmentForm.aspx` nel markup salvato di `kariera.hicron.com` | Percorso eRecruiter vietato. |
| PSC Transition | Dettaglio `skk.erecruiter.pl/Offer.aspx?oid=5051683` nella career `/en/` salvata | Feed e termini di percorso incerti. |
| Helprise | Career intestata sul tenant `helprise.traffit.com` e feed osservato | Fonte preparata e disabilitata. |
| SOFLAB | Career registrata `soflab.traffit.com/career/` e feed osservato | Fonte preparata e disabilitata. |
| JIT | Form `jit.traffit.com/public/form/a/…` nella career salvata, career del tenant e prima pagina del feed | Seconda pagina incompleta. |

## Replay Traffit e conservazione degli ID

Registrazioni del 6 dicembre 2026, riprodotte offline con l'adattatore e `BudgetClient`. I tempi HTTP sono sommati per tenant e includono il robots riusato, senza pause o tempo di elaborazione. I byte includono il corpo dei robots HTTP 404 e i byte parziali al timeout di JIT. Le GET indicate misurano le registrazioni riprodotte, escluse le verifiche preliminari e legali. Il replay offline non ha fatto richieste in rete. I casi reali conservati nei test sono due ruoli ordinari in risposte ridotte. Il filtro polacco esclude ora anche una restrizione dell’ufficio del lavoro dichiarata solo nella descrizione. I casi positivi e le altre esclusioni sono variazioni dichiarate su quello schema, poiché i due inventari completi non contenevano stage HR.

| Datore | GET | Byte | Secondi HTTP | Pubblicazioni | Stage HR europei trovati |
|---|---:|---:|---:|---:|---:|
| Helprise | 2 | 300.155 | 3,94 | 43 | 0 |
| SOFLAB | 2 | 187.979 | 8,16 | 20 | 0 |
| JIT, prova incompleta | 3 | 1.598.267 | 36,91 | 100 di 182 nella prima pagina | Non determinabile |

Il replay ha mantenuto tutte le **1.427 → 1.427** righe del catalogo e i relativi ID, con **zero ID persi** e zero variazioni dei record. I 587 record con stato `open` (14 per PL), le 33 candidature dirette verificate (0 per PL) e i 426 lead azionabili (11 per PL) della base restano invariati. I numeri di catalogo sono prima/dopo riconciliazione offline. Le due fonti rimangono su `enabled: false` con hold; un eventuale rollout richiede una decisione separata. Per JIT serve uno snapshot completo entro budget. Nessuna raccolta di produzione è stata eseguita e le registrazioni non sono state pubblicate come artifact.

## Controlli

Python 3.12.16: 736 test. Node 24: 61 test. Valutazione: 219 esempi, zero errori. Copertura, build, validazione del catalogo e metrica paese superate. Due provisioning idempotenti mantengono 390 fonti attive. I file generati dal bot sono stati ripristinati. Le prove dei replay completi sono riproducibili dai campioni sanitizzati per il formato e le regole di dominio; i conteggi sopra derivano dalle registrazioni integrali della sessione.
