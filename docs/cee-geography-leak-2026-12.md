# Diagnosi delle località CEE — 5 dicembre 2026

## Stato: incompleto

Base main `f09d39e`, branch `fix/cee-geography-leak-20261205`. Nessuna modifica alla risoluzione e nessuna raccolta dopo una correzione: i dati osservati non dimostrano un paese recuperabile senza inferenza. Sia usa SmartRecruiters, escluso dalle istruzioni: non letta nel tentativo protetto. Non pubblicare il catalogo diagnostico.

Il comando ordinario fallisce sulle fonti universal-employer perché `Client` non espone `check()`. Per la prova si è usata strumentazione temporanea, poi rimossa, con `BudgetClient` e budget per fonte della raccolta ordinaria; l’host SmartRecruiters è stato bloccato esplicitamente. Un precedente tentativo interrotto ha richiesto il robots di jobs.smartrecruiters.com (404): l’esclusione resta in vigore. Un primo tentativo non aveva telemetria completa; costo totale di tutti i tentativi non disponibile.

## Misure della prova protetta

| Fonte | Stato | Operazioni client | Byte letti | Secondi | Raccolti |
|---|---|---:|---:|---:|---:|
| auto-jde-peet-s | partial | 7 | 741065 | 7.17 | 4 |
| auto-philip-morris-international | partial | 71 | 7036785 | 53.48 | 57 |
| auto-sia | failed | 0 | 0 | 0.0 | 0 |
| employer-procter-gamble | partial | 17 | 2489858 | 9.5 | 10 |
| employer-marriott | partial | 62 | 25377093 | 44.7 | 24 |
| employer-hpe | ok | 9 | 759349 | 6.02 | 3 |

Totale prova protetta: 166 operazioni client, 36.404.150 byte letti, 120,87 secondi-fonte; 121,38 secondi a orologio. I contatori client non misurano separatamente GET, retry e redirect: non presentarli come conteggio esatto delle GET. I byte non comprendono necessariamente i corpi degli errori. Sia: zero operazioni, bloccata dalla guardia.

## Risultati e limiti

- JDE: quattro scarti HR con località estratta vuota; tre URL condividono il posting ID `744000158480949`. Il dominio non prova il paese.
- Marriott: 15 scarti, tutti con paese dichiarato fuori copertura; P&G: 7, tutti fuori copertura; HPE: 3, tutti fuori copertura. Non vanno assegnati a paesi CEE.
- PMI: 57 record con geografia irrisolta, 56 stringhe estratte vuote e una «80»; includono pagine informative, non necessariamente vacancy. Nessuno è stato classificato come ruolo HR nella prova.
- Sia: nessun inventario leggibile rispettando l’esclusione. Città non mappate, formato multi-sede e Remote/EMEA non sono dimostrati dagli scarti acquisiti.
- Identificativi: catalogo iniziale e output diagnostico 1.421 → 1.421, zero ID persi. Questo non è un confronto prima/dopo correzione e non dimostra recuperi per paese.
- La località sotto è il campo estratto dal collector, non una trascrizione garantita della stringa grezza della pagina. L’elenco non copre Sia e può includere pagine non vacancy. Le prove complete restano in `.staging/diagnostic-budgeted.jsonl` locale.

## Record osservati

| Tipo | Fonte | Titolo | URL | Località estratta |
|---|---|---|---|---|
| unresolved | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/job-posting-detail?id=744000158480949&return_url=%2Fjob-search%2F | ∅ |
| unresolved | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000158480949&return_url=%2Fnl-NL%2Fvacatures%2F | ∅ |
| unresolved | auto-jde-peet-s | Stage - Assistant(e) Ressources Humaines \| L’Or - Senseo – Tassimo | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000159652250&return_url=%2Fnl-NL%2Fversterk-ons-wereldwijd%2F | ∅ |
| unresolved | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000158480949&return_url=%2Fnl-NL%2Fversterk-ons-wereldwijd%2F | ∅ |
| discarded | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/job-posting-detail?id=744000158480949&return_url=%2Fjob-search%2F | ∅ |
| discarded | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000158480949&return_url=%2Fnl-NL%2Fvacatures%2F | ∅ |
| discarded | auto-jde-peet-s | Stage - Assistant(e) Ressources Humaines \| L’Or - Senseo – Tassimo | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000159652250&return_url=%2Fnl-NL%2Fversterk-ons-wereldwijd%2F | ∅ |
| discarded | auto-jde-peet-s | Supply Chain HR Intern | https://careers-nl.jdepeets.com/nl-NL/job-posting-detail?id=744000158480949&return_url=%2Fnl-NL%2Fversterk-ons-wereldwijd%2F | ∅ |
| unresolved | auto-philip-morris-international | VOTRE CARRIÈRE ÉCRIT L’HISTOIRE #MAKE HISTORY | https://www.pmi.com/careers/make-history/suisse | ∅ |
| unresolved | auto-philip-morris-international | #MAKE HISTORY IN YOUR CAREER | https://www.pmi.com/careers/make-history/switzerland | ∅ |
| unresolved | auto-philip-morris-international | #MAKE HISTORY IN YOUR CAREER | https://www.pmi.com/careers/make-history/uk/overview | ∅ |
| unresolved | auto-philip-morris-international | Our awards | https://www.pmi.com/careers/our-awards | ∅ |
| unresolved | auto-philip-morris-international | PMI certified as Global Top Employer for a sixth consecutive year | https://www.pmi.com/careers/pmi-certified-as-global-top-employer-for-a-sixth-consecutive-year | ∅ |
| unresolved | auto-philip-morris-international | PMI is Great Place to Work® certified for 2023-2024 in eight affiliates | https://www.pmi.com/careers/pmi-is-great-place-to-work-certified-for-2023-2024-in-eight-affiliates | ∅ |
| unresolved | auto-philip-morris-international | PMI receives Global Top Employer certification for the seventh year running | https://www.pmi.com/careers/pmi-receives-global-top-employer-certification-for-the-seventh-year-running | ∅ |
| unresolved | auto-philip-morris-international | PMI certified as Global Top Employer for the 10 th year running | https://www.pmi.com/careers/pmi-certified-as-global-top-employer-for-the-10th-year-running | ∅ |
| unresolved | auto-philip-morris-international | Frequently asked questions about careers | https://www.pmi.com/faq-section/careers-at-pmi | ∅ |
| unresolved | auto-philip-morris-international | Cronista - «Liderar con propósito, trabajando con la mirada en un futuro mejor» | https://www.pmi.com/markets/argentina/es/noticias/cronista---liderar-con-proposito-trabajando-con-la-mirada-en-un-futuro-mejor | ∅ |
| unresolved | auto-philip-morris-international | Cronista - «Un futuro sin cigarrillos y libre de humo: en qué está trabajando la industria tabacalera» | https://www.pmi.com/markets/argentina/es/noticias/cronista---un-futuro-sin-cigarrillos-y-libre-de-humo-en-que-esta-trabajando-la-industria-tabacalera | ∅ |
| unresolved | auto-philip-morris-international | Careers | https://www.pmi.com/markets/pakistan/en/careers | ∅ |
| unresolved | auto-philip-morris-international | Profesyoneller | https://www.pmi.com/markets/turkey/tr/careers/professionals | ∅ |
| unresolved | auto-philip-morris-international | Kariyerinin başındakiler | https://www.pmi.com/markets/turkey/tr/careers/early-careers | ∅ |
| unresolved | auto-philip-morris-international | Kariyer etkinlikleri | https://www.pmi.com/markets/turkey/tr/careers/early-careers/career-events | ∅ |
| unresolved | auto-philip-morris-international | Willkommen bei Philip Morris Austria | https://www.pmi.com/markets/austria/de/karriere | 80 |
| unresolved | auto-philip-morris-international | “Endless Experience“ - Karriere und Entwicklung | https://www.pmi.com/markets/austria/de/karriere/karriere-und-entwicklung | ∅ |
| unresolved | auto-philip-morris-international | Unser WOW Ansatz – New Ways of Working | https://www.pmi.com/markets/austria/de/karriere/unser-wow-ansatz | ∅ |
| unresolved | auto-philip-morris-international | Das Philip Morris Austria Team | https://www.pmi.com/markets/austria/de/karriere/das-philip-morris-austria-team | ∅ |
| unresolved | auto-philip-morris-international | Unsere Benefits | https://www.pmi.com/markets/austria/de/karriere/unsere-benefits | ∅ |
| unresolved | auto-philip-morris-international | Careers | https://www.pmi.com/markets/hungary/en/careers | ∅ |
| unresolved | auto-philip-morris-international | კარიერა | https://www.pmi.com/markets/georgia/ka/careers | ∅ |
| unresolved | auto-philip-morris-international | საუკეთესო დამსაქმებელი | https://www.pmi.com/markets/georgia/ka/careers/%E1%83%A1%E1%83%90%E1%83%A3%E1%83%99%E1%83%94%E1%83%97%E1%83%94%E1%83%A1%E1%83%9D-%E1%83%93%E1%83%90%E1%83%9B%E1%83%A1%E1%83%90%E1%83%A5%E1%83%9B%E1%83%94%E1%83%91%E1%83%94%E1%83%9A%E1%83%98 | ∅ |
| unresolved | auto-philip-morris-international | Top Employer | https://www.pmi.com/markets/georgia/en/careers/top-employer | ∅ |
| unresolved | auto-philip-morris-international | Carrières | https://www.pmi.com/markets/belgium/fr/carrieres | ∅ |
| unresolved | auto-philip-morris-international | Carrières | https://www.pmi.com/markets/belgium/nl/carrieres | ∅ |
| unresolved | auto-philip-morris-international | Kariera | https://www.pmi.com/markets/poland/pl/careers | ∅ |
| unresolved | auto-philip-morris-international | Carrières | https://www.pmi.com/markets/netherlands/nl/carrieres | ∅ |
| unresolved | auto-philip-morris-international | Kariéra | https://www.pmi.com/markets/czech-republic/cs/careers | ∅ |
| unresolved | auto-philip-morris-international | Кар’єра | https://www.pmi.com/markets/ukraine/uk/careers | ∅ |
| unresolved | auto-philip-morris-international | Кар'єрні можливості для професіоналів | https://www.pmi.com/markets/ukraine/uk/careers/career-opportunities | ∅ |
| unresolved | auto-philip-morris-international | Випускникам та студентам | https://www.pmi.com/markets/ukraine/uk/careers/students-graduates | ∅ |
| unresolved | auto-philip-morris-international | Часті запитання про INKOMPASS | https://www.pmi.com/markets/ukraine/uk/careers/students-graduates/inkompass-faq | ∅ |
| unresolved | auto-philip-morris-international | Working for Philip Morris Spain | https://www.pmi.com/markets/spain/en/careers | ∅ |
| unresolved | auto-philip-morris-international | Equal pay and an inclusive culture | https://www.pmi.com/markets/spain/en/careers/equal-pay-and-an-inclusive-culture | ∅ |
| unresolved | auto-philip-morris-international | Workplace culture, benefits, and wellbeing | https://www.pmi.com/markets/spain/en/careers/workplace-culture-benefits-and-wellbeing | ∅ |
| unresolved | auto-philip-morris-international | Advance your career at Philip Morris Spain | https://www.pmi.com/markets/spain/en/careers/advance-your-career-at-philip-morris-spain | ∅ |
| unresolved | auto-philip-morris-international | Areas of work | https://www.pmi.com/markets/spain/en/careers/areas-of-work | ∅ |
| unresolved | auto-philip-morris-international | קריירה בפיליפ מוריס | https://www.pmi.com/markets/israel/he/careers | ∅ |
| unresolved | auto-philip-morris-international | ההון האנושי: האנשים שלנו | https://www.pmi.com/markets/israel/he/careers/our-people | ∅ |
| unresolved | auto-philip-morris-international | Working in Philip Morris | https://www.pmi.com/markets/italy/en/careers | ∅ |
| unresolved | auto-philip-morris-international | Equal Salary and Inclusion | https://www.pmi.com/markets/italy/en/careers/diversity-and-inclusion | ∅ |
| unresolved | auto-philip-morris-international | Meet our people | https://www.pmi.com/markets/italy/en/careers/meet-our-people | ∅ |
| unresolved | auto-philip-morris-international | Captain and first fan: the passion for People Care | https://www.pmi.com/markets/italy/en/careers/meet-our-people/captain-and-first-fan-the-passion-for-people-care | ∅ |
| unresolved | auto-philip-morris-international | Courage and initiative: key skills in an evolving manufacturing sector | https://www.pmi.com/markets/italy/en/careers/meet-our-people/courage-initiative-soft-skills | ∅ |
| unresolved | auto-philip-morris-international | Let's #MAKEHISTORY together | https://www.pmi.com/markets/italy/en/careers/meet-our-people/make-history | ∅ |
| unresolved | auto-philip-morris-international | Returning to work after maternity leave: experiencing smooth reintegration at Philip Morris | https://www.pmi.com/markets/italy/en/careers/meet-our-people/returning-to-work-maternity-leave | ∅ |
| unresolved | auto-philip-morris-international | Talent Coaching for the development of female leadership: a story of personal growth | https://www.pmi.com/markets/italy/en/careers/meet-our-people/talent-coaching-female-leadership-development | ∅ |
| unresolved | auto-philip-morris-international | Technology and gender equality: our initiatives to support women in science | https://www.pmi.com/markets/italy/en/careers/meet-our-people/technology-and-gender-equality-our-initiatives-to-support-women-in-science | ∅ |
| unresolved | auto-philip-morris-international | Working in Philip Morris | https://www.pmi.com/markets/italy/en/work-with-us | ∅ |
| unresolved | auto-philip-morris-international | Incontra le nostre persone | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone | ∅ |
| unresolved | auto-philip-morris-international | Coraggio e spirito di iniziativa: competenze chiave in un settore manifatturiero in evoluzione | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/coraggio-e-spirito-di-iniziativa-competenze-chiave | ∅ |
| unresolved | auto-philip-morris-international | Curiosità e senso di adattamento: il bello di accettare le sfide nella realtà dinamica di un’azienda multinazionale | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/curiosita-e-senso-di-adattamento-il-bello-di-accettare-le-sfide-nella-realta-dinamica-di-un-azienda-multinazionale | ∅ |
| unresolved | auto-philip-morris-international | Empowerment femminile: l'orgoglio per la parità di genere | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/empowerment-femminile-l'orgoglio-per-la-parita-di-genere | ∅ |
| unresolved | auto-philip-morris-international | Capitano e primo tifoso: la passione per il People Care | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/fabrizio-varone | ∅ |
| unresolved | auto-philip-morris-international | Gioco di squadra e organizzazione: i comuni valori dello sport e del lavoro | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/gioco-di-squadra-e-lavoro | ∅ |
| unresolved | auto-philip-morris-international | Lavoro ibrido e smart-working: l’importanza della flessibilità per l’equilibrio vita lavoro | https://www.pmi.com/markets/italy/it/careers/incontra-le-nostre-persone/lavoro-ibrido-e-smart-working | ∅ |
| discarded | employer-procter-gamble | Human Resources Internship - Interlomas | https://www.pgcareers.com/eu/en/job/R000157247/Human-Resources-Internship-Interlomas | HUIXQUILUCAN; Mexico |
| discarded | employer-procter-gamble | Human Resources Manager Internship | https://www.pgcareers.com/eu/en/job/R000157398/Human-Resources-Manager-Internship | CINCINNATI; United States of America |
| discarded | employer-procter-gamble | Human Resources Intern - Tepeji Plant | https://www.pgcareers.com/eu/en/job/R000158090/Human-Resources-Intern-Tepeji-Plant | TEPEJI DEL RIO; Mexico |
| discarded | employer-procter-gamble | Human Resources Internship - P&G 2027 Management Internship | https://www.pgcareers.com/eu/en/job/R000159008/Human-Resources-Internship-P-G-2027-Management-Internship | Petaling Jaya; Malaysia |
| discarded | employer-procter-gamble | Summer Internship 2027: Human Resources | https://www.pgcareers.com/eu/en/job/R000160916/Summer-Internship-2027-Human-Resources | Istanbul; Türkiye |
| discarded | employer-procter-gamble | May/June 2027 Human Resources Internship | https://www.pgcareers.com/eu/en/job/R000162189/May-June-2027-Human-Resources-Internship | Taguig City; Philippines |
| discarded | employer-procter-gamble | Human Resources Intern | https://www.pgcareers.com/eu/en/job/R000162739/Human-Resources-Intern | LIMA; Peru |
| discarded | employer-marriott | Human Resources Intern (Batch January 2027 - July 2027) | https://careers.marriott.com/human-resources-intern-batch-january-2027-july-2027/job/P1-6825799-0 | Kota Tangerang; ID |
| discarded | employer-marriott | Human Resources Intern | https://careers.marriott.com/human-resources-intern/job/P1-6480036-0 | Abu dhabi; AE |
| discarded | employer-marriott | Human Resources Intern | https://careers.marriott.com/human-resources-intern/job/P1-7753476-0 | Lusail; QA |
| discarded | employer-marriott | Human Resources Intern | https://careers.marriott.com/human-resources-intern/job/P1-7765685-0 | PUTRAJAYA; MY |
| discarded | employer-marriott | Human Resources Intern | https://careers.marriott.com/human-resources-intern/job/P1-7837528-0 | Cam Lam; VN |
| discarded | employer-marriott | Intern, Employer Brand & Talent Projects (Jan-June 2027) | https://careers.marriott.com/intern-employer-brand-talent-projects-jan-june-2027/job/P1-6294426-0 | Singapore; SG |
| discarded | employer-marriott | Intern, HR Compensation and Benefits (Jan-June 2027) | https://careers.marriott.com/intern-hr-compensation-and-benefits-jan-june-2027/job/P1-6285922-0 | Singapore; SG |
| discarded | employer-marriott | Intern, HR Operations (Jan-June 2027) | https://careers.marriott.com/intern-hr-operations-jan-june-2027/job/P1-6285881-0 | Singapore; SG |
| discarded | employer-marriott | Intern, HR Services (Jan-June 2027) | https://careers.marriott.com/intern-hr-services-jan-june-2027/job/P1-6287426-0 | Singapore; SG |
| discarded | employer-marriott | Intern, HR Technology & Analytics (Jan-June 2027) | https://careers.marriott.com/intern-hr-technology-analytics-jan-june-2027/job/P1-6285947-0 | Singapore; SG |
| discarded | employer-marriott | Intern - Human Resources | https://careers.marriott.com/intern-human-resources/job/P1-7756035-0 | Bandar Penawar; MY |
| discarded | employer-marriott | Intern, Talent Acquisition (Jan-June 2027) | https://careers.marriott.com/intern-talent-acquisition-jan-june-2027/job/P1-6930458-0 | Singapore; SG |
| discarded | employer-marriott | Intern, Talent Acquisition & Talent Management (Luxury) (Jan-June 2027) | https://careers.marriott.com/intern-talent-acquisition-talent-management-luxury-jan-june-2027/job/P1-6285897-0 | Singapore; SG |
| discarded | employer-marriott | Talent Acquisition Intern - 12 months FTC | https://careers.marriott.com/talent-acquisition-intern-12-months-ftc/job/P1-7350135-0 | Western Cape; ZA |
| discarded | employer-marriott | University Intern (Human Resources) | https://careers.marriott.com/university-intern-human-resources/job/P1-7775836-0 | Kuala Lumpur; MY |
| discarded | employer-hpe | HR Compensation Intern | https://careers.hpe.com/us/en/job/1212388/HR-Compensation-Intern | Spring; United States of America |
| discarded | employer-hpe | People Care HR AI Agent - Process Improvement Project Management Intern | https://careers.hpe.com/us/en/job/1212389/People-Care-HR-AI-Agent-Process-Improvement-Project-Management-Intern | Spring; United States of America |
| discarded | employer-hpe | B-BBEE / HR support - Intern | https://careers.hpe.com/us/en/job/1218752/B-BBEE-HR-support-Intern | South Africa |

## Controlli offline

Python 3.9: 725 test, 3 fallimenti e 8 errori; non attribuiti con certezza alla versione. Node: 61 test riusciti. Valutazione senza errori, copertura, build, validazione, metrica paese e due provisioning idempotenti riusciti. File generati dal bot ripristinati. La CI usa Python 3.12. I dettagli sono nel log locale `.staging/tests-python.log`.

## Prossimo passo

Ottenere evidenza accessibile e autorizzata del testo di sede per i casi vuoti; correggere solo un difetto dimostrato, aggiungere test positivi e negativi e misurare un confronto prima/dopo. Sia richiede una decisione separata sull'accesso: non riabilitare SmartRecruiters implicitamente.
