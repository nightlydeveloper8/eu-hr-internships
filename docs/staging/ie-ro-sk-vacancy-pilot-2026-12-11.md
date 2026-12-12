# Primo campione di vacancy HR in Irlanda, Romania e Slovacchia

Rilevazione dell’11 dicembre 2026. Catalogo di riferimento `ecb54ecdea8c325cac0ccc4d761fe37809fef96e`, pubblicato il 10 dicembre alle 23:41 CET. Confronto con il catalogo per paese e ID esterno esatto o URL della vacancy. Più pagine sullo stesso annuncio sono un solo caso. Il campione comprende una prova negativa sul tipo di contratto e piste storiche da usare come riferimento.

| Paese | Stage correnti | Candidature dirette | Lead |
| --- | ---: | ---: | ---: |
| IE | 0 | 0 | 2 |
| RO | 1 | 0 | 0 |
| SK | 0 | 0 | 0 |

Il conteggio riproduce le funzioni del sito per freschezza e prova v2 sullo snapshot. Dei 12 casi, 3 trovano corrispondenza nel catalogo: due lead Lilly e un annuncio corrente SAP. Il primo giro ha dato zero nuovi stage ufficiali aperti e zero nuove candidature dirette verificate.

| Paese | Caso | ID catalogo | Esito | Evidenza |
| --- | --- | --- | --- | --- |
| IE | [Regeneron · HR Technology and Analytics](https://careers.regeneron.com/es/trabajos/r52961/intern-hr-technology-and-analytics/) | — | Chiuso per scadenza | Scadenza 4/12; stage per iscritti. Il dossier irlandese documenta termini restrittivi e perimetro del tenant incerto. |
| IE | [Fidelity · Human Resources Internship](https://jobs.fidelity.com/ie/jobs/2136467/human-resources-internship/) | — | Esito attuale incerto | Scheda ufficiale storicamente indicizzata; lettura attuale indisponibile. Il dossier documenta il divieto di crawl sul sito careers. |
| IE | [Eli Lilly · Intern – People Development](https://lilly.wd115.myworkdayjobs.com/CMP/job/Ireland-Kinsale/Intern---People-Development_R-115672) | `a0e8c31a4fafa7771849` | Lead già in catalogo | Fonte wd115 attiva nell’ultimo run, parziale; evidenza della vacancy corrente incompleta. Lettura indipendente indisponibile. |
| IE | [Eli Lilly · Intern – HR](https://lilly.wd115.myworkdayjobs.com/CMP/job/Ireland-Limerick/Undergraduate---HR_R-110797-1) | `1d870cf7e85c4b422f24` | Lead già in catalogo | Stessa fonte wd115. Percorso di candidatura corrente da provare. |
| IE | [Abbey Group · Internship HR Department](https://www.abbeyconferences.com/careers) | — | Manca la vacancy ufficiale | Segnale storico su Erasmus Careers, inizio indicato 4/1/2027. La pagina del gruppo mostra il programma generico e zero vacancy. |
| RO | [SAP · Talent Discovery Internship](https://jobs.sap.com/en/jobs/744000163204214/talent-discovery-internship-6-months-contract/) | `19fe8da3595547a417fb` | Corrente già in catalogo | Scheda e elenco ufficiali riscontrati; iscrizione ed inglese e tedesco espliciti. La CTA porta a SmartRecruiters, fuori dagli host autorizzati della fonte SAP. |
| RO | [Lactalis · Internship HR – Employer Branding](https://www.hipo.ro/locuri-de-munca/locuri_de_munca/272096) | — | Manca il canale acquisibile | L’annuncio su Hipo risulta aggiornato il 10/12. La CTA visibile porta al login Hipo. aInternship mostra due schede simili, datate 29/9 e 3/11, senza identità distinta o percorso ufficiale dimostrati. |
| RO | [SLB · Recruiting Intern](https://careers.slb.com/jobdescription.aspx?id=EF21976-en_US+1) | — | Esito attuale incerto | Il risultato indicizzato riportava la vacancy; l’apertura della scheda ha restituito il contenuto generico del sito. Nessuna prova esplicita di chiusura. |
| SK | [Lenovo · Benefits Team Intern](https://jobs.lenovo.com/en_US/careers/JobDetail/Benefits-intern/83398) | — | Esito ufficiale incerto | Identificata la scheda ufficiale Avature da un link del mirror. Scheda non leggibile. Una bacheca riportava scadenza 4/12. |
| SK | [Lenovo · Talent Acquisition Intern](https://rolewatch.irfanmiral.com/jobs/talent-acquisition-intern-lenovo-zdm4pf7a) | — | Manca la scheda ufficiale | Segnale da bacheche multiple. La risoluzione del link all’originale non ha restituito una scheda verificabile; gli annunci con lo stesso titolo non si contano separatamente. |
| SK | [Honeywell · Platená stáž na oddelení HR](https://kariera.zoznam.sk/pracovna-ponuka/1362361/prilezitost-pre-studentov-vs-platena-staz-na-oddeleni-hr) | — | Manca il canale acquisibile | Stage per universitari trovato su bacheca e campagna storica universitaria 2025. La vacancy corrente nel career site Honeywell resta da dimostrare. |
| SK | [Bratislavské centrum služieb · HR Intern – študent*ka](https://www.profesia.sk/praca/bratislavske-centrum-sluzieb/O5352067) | — | Escluso per tipo di contratto | Controllo negativo. La fonte indica una brigáda di 20 ore a settimana, con attività di supporto e nessun percorso di stage esplicito. |

## Prossima prova controllata

1. Usare Lilly `held-ie-eli-lilly-workday` come primo controllo sul collector. Riprendere dai due ID e verificare separatamente sitemap, pagina della stessa vacancy e percorso di candidatura consentito. Il registro del 10 dicembre mostra la fonte attiva, con esito parziale. Per una verifica incerta conservare il lead.
2. Testare per la Romania il percorso Lactalis a partire dal sito del programma e dalla singola vacancy. Servono un collegamento verificabile del datore, identità dell’annuncio e verifica di robots e termini. Le due date di aInternship e la data di aggiornamento di Hipo non identificano tre vacancy.
3. Usare Lenovo `83398` e Honeywell Stará Turá come test di scoperta in Slovacchia. Per il primo caso verificare l’inventario ufficiale Avature prima di sviluppare un adattatore. Usare il caso Bratislavské centrum služieb come negativo su impiego studentesco quando sarà disponibile una fixture di ingestione per la stessa tipologia.
4. Confrontare rotazione corrente e priorità da vacancy sugli stessi mercati, durante la stessa finestra e con identico tetto di richieste. Salvare per ogni braccio nuove vacancy correnti, candidature dirette v2, errori, byte, secondi e ritardo dalla prima pubblicazione osservata. Misurare il vantaggio su nuovi ID distinti e conservare gli ID preesistenti.

## Costi e limiti del giro

Il confronto del catalogo è stato eseguito offline sui dati pubblicati. La ricerca web e la lettura delle pagine pubbliche hanno prodotto i riferimenti del campione. Il terminale non risolveva gli host esterni e il browser si è interrotto sulla verifica SAP. Il giro non dispone di una traccia HTTP misurabile di runner, di byte o di tempi per fonte. Il confronto a pari budget resta da eseguire. Nessun collector eseguito, nessun invio di candidature e nessuna modifica al catalogo o alle fonti.

Riferimenti di progetto: [copertura per paese](https://github.com/nightlydeveloper8/eu-hr-internships/issues/126) · [run di produzione](https://github.com/nightlydeveloper8/eu-hr-internships/actions/runs/48663751313) · [dossier Irlanda](../irlanda-ssc-2026-11.md) · [ricerca a ritroso precedente](https://github.com/nightlydeveloper8/eu-hr-internships/pull/214).

Evidenze integrative: [Abbey su Erasmus Careers](https://www.erasmuscareers.org/traineeship-offers/internship-hr-department) · [SAP nell’elenco Bucarest](https://jobs.sap.com/en/jobs/?location=Bucharest) · [Lactalis su aInternship](https://ainternship.ro/company/lactalis/) · [Lenovo e scadenza del 4 dicembre](https://jobs.txo.world/sk/jobs/benefits-team-intern-lenovo-slovakia-sro-bratislava) · [campagna Honeywell sul sito universitario](https://fpedas.uniza.sk/images/pracovne_ponuky/stazista_honeywell_stara_tura.pdf).
