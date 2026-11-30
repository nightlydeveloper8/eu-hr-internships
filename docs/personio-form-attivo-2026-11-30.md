# Personio: form attivo e prove storiche — 30 novembre 2026


## Verifica dinamica richiesta: bloccata

Il 30/11 è stato avviato Playwright su Watson Farley & Williams con robots del tenant letto e `/job/2634127/apply` consentito. Il form usa script e stili da `assets.cdn.personio.de`; il [robots del CDN](https://assets.cdn.personio.de/robots.txt) risponde 200 e vieta `/` salvo `/calendar/ical/*`, quindi i percorsi degli script sono vietati. Le richieste CDN sono state bloccate; anche POST, altri metodi non GET e invii di form sono stati bloccati. Nessun dato è stato compilato o inviato.

Senza gli script la pagina non è idratata: lo stato del submit dopo la compilazione è **non dimostrato** per questo form e per gli altri quattro. Gli altri quattro form e il controllo Personio attivo non sono stati aperti: il primo tentativo ha identificato un blocco condiviso, non un risultato per loro. Non si allegano screenshot del markup non interattivo come prova del comportamento reale. Resta da ottenere una prova conforme alle regole di accesso; non è autorizzato aggirare robots.

Costi della prova: 5 GET robots dei tenant, 1 GET robots CDN, 1 navigazione al form Watson e 1 richiesta di risorsa dallo stesso host; le richieste a script e stili CDN sono state bloccate prima dell'invio. I cinque robots tenant valgono 115 byte e quello CDN 50 byte; byte complessivi e durata browser **non dimostrato** perché non misurati durante la prima ispezione. Non è stato inviato alcun modulo. Nessuna conclusione sulla transizione del submit può basarsi sul replay statico successivo.

Il replay riportato sotto resta la simulazione della regola statica proposta, non una misura del comportamento dopo compilazione. La PR resta in bozza finché la distinzione richiesta non è dimostrata.

## Regola precedente in cinque passaggi

1. Il lettore Personio associa il posting al feed XML pubblico dello stesso tenant e conserva l’ID.
2. La verifica controlla la pagina vacancy, titolo, scadenza, canonical e identificativi coerenti.
3. Un link osservato deve portare a `/job/<stesso ID>/apply` sullo stesso host.
4. La pagina di candidatura deve identificare la stessa vacancy e mostrare nome, cognome, email e CV.
5. Il vecchio gate accettava un submit abilitato **oppure disabilitato**; il frontend classificava come diretta una prova v2 recente con metodo e URL validi.

## Catalogo e osservazione live

Fotografia `0fb605a`, catalogo del 30/11 alle 14:42:51 UTC: cinque record diretti usano tutti il vecchio metodo che non conserva lo stato del pulsante. Pertanto la prova registrata di form attivo è non dimostrata per tutti e cinque. La lettura separata del 30/11 tra 15:20 e 15:21 UTC ha rilevato su tutti un submit disabilitato nel markup iniziale; non dimostra lo stato del pulsante al momento storico né esclude che il browser possa abilitarlo successivamente.

| ID catalogo | Fonte | Datore | Titolo | Direct prima → dopo |
|---|---|---|---|---|
| `2500a45f998ebbdf4d43` | `personio-watson-farley-williams-de` | Watson Farley & Williams LLP | Praktikant HR (m/w/d) - Recruiting & Employer Branding | 1 → 0 |
| `fd4accac753cab94e181` | `personio-vamo-de` | Vamo | Praktikant (m/w/d) Human Resources | 1 → 0 |
| `70240a34eef494f1548c` | `personio-ten23-health-ch` | ten23 health | People and Culture Intern e/v/e/r/y/o/n/e | 1 → 0 |
| `6b4416e246a332476df2` | `personio-bloomwell-group-de` | Bloomwell Group | Pflichtpraktikum HR Operations (m/w/d)* | 1 → 0 |
| `486d4fd54005a878cc1f` | `personio-studyflix-de` | Studyflix | Praktikum Recruiting / Personal / HR (m/w/d) | 1 → 0 |

Robots letto per ogni host e percorso `/apply` consentito; 10 GET, 406.090 byte, 11,594 secondi cumulati, senza invii. Il controllo live osserva il markup iniziale e non sostituisce una raccolta o una verifica dell’interazione nel browser.

## Correzione e replay

Il gate richiede ora un submit abilitato sullo stesso form visibile e restituisce un nuovo metodo, `personio-feed-same-id-enabled-form`. Il vecchio metodo non dimostra se il submit fosse attivo: la finalizzazione ritira la prova e porta il record a `unverified`, non a `closed`. Il frontend non considera più diretta la vecchia prova anche prima della successiva finalizzazione. Le nuove prove restano subordinate alla configurazione autorizzata della fonte.

Replay offline dei finalizzatori prima e dopo sullo stesso catalogo e stesso orologio: ID 1.328 → 1.328, **zero persi**, zero aggiunti; stage verificati 640 → 635; candidature dirette 42 → 37; lead 367 → 372. Nessun record interessato è chiuso. La tabella mostra tutte le fonti con variazioni nelle candidature dirette; le altre non cambiano. Non è una raccolta di produzione.

Le due prove Personio della PR #160 usano anch’esse il metodo precedente: la loro candidatura diretta secondo la nuova regola è non dimostrata fino a una verifica positiva. La PR non è integrata nel replay. Nessuna fonte è stata attivata.
