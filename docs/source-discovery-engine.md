# Motore di discovery delle fonti (PP-31)

Trasforma le vacancy **già ricevute** dalle raccolte autorizzate in una coda spiegabile di datori da rivedere.
Non apre connessioni, non visita domini, non concede autorizzazioni, non scrive in `data/`. Solo libreria standard.
Misure e limiti: [benchmark](source-discovery-benchmark-2026-12-15.md).

## Componenti

| Modulo (`scripts/source_discovery/`) | Compito | Riusa |
| --- | --- | --- |
| `tap.py` | Osserva le risposte EURES/JobTech in memoria durante la raccolta, senza modificare `collector/` | `collect_public`, `BudgetClient` |
| `observe.py` | Osservazione minima `discovery-observation/1`; un estrattore per feed | `eures_record`, `jobtech_record`, `classify_role`, `student_eligibility_for_country`, `ats_identity` (#245), `board_hint` |
| `identity.py` | Riconciliazione con registro aziende, fonti, tenant, esclusioni | `name_key`, `host_excluded` (#245), elenco esclusioni di `weekly_discovery` |
| `store.py` | Stato incrementale SQLite, fuori dal repository | — |
| `queue.py` | Raggruppamento, 10 classi, tre indici, riapertura delle revisioni | `title_key` |
| `handoff.py` | Formati per registro #245 e manifesto PP-30; fase corrente di ogni candidato | profilo `source-discovery-v1` |
| `vault.py` | Cifratura di un lotto verso un certificato pubblico | `openssl` di sistema |
| `report.py`, `backtest.py`, `stress.py` | Report privato e aggregato, benchmark, prova di scala | storia Git del catalogo |

Configurazione: `discovery-registry/engine/priorities.json` (pesi) e `host-rules.json` (interpretazione degli host, esclusioni di gruppo).

## Uso locale

```sh
S=~/people-placement-private          # fuori da qualsiasi repository Git: i percorsi interni sono rifiutati
python3 -m scripts.source_discovery import-history --state $S/state.db          # storia pubblica del catalogo
python3 -m scripts.source_discovery import-dossier --state $S/state.db docs/staging/proven-hr-hirers-activation-20261207.json
python3 -m scripts.source_discovery import-catalog --state $S/state.db eures-state/state.json   # artefatto già scaricato
python3 -m scripts.source_discovery shadow RISPOSTE.json --batch $S/lotto.jsonl --cycle ID --observed-on 2026-12-15  # risposte registrate, offline
python3 -m scripts.source_discovery import --state $S/state.db $S/lotto.jsonl
python3 -m scripts.source_discovery report --state $S/state.db --private $S/report.md --public /tmp/aggregato.md
python3 -m scripts.source_discovery export --state $S/state.db --registry $S/coda.json --pp30 $S/pp30.json --mark
python3 -m scripts.source_discovery review --state $S/state.db 'CHIAVE' rejected --reason 'motivo'
python3 scripts/discovery_registry.py --dir $S/registro import $S/coda.json \
  --profile discovery-registry/profiles/source-discovery-v1.json --search-id PP-31 --origin source-discovery
```

Durante una raccolta: `python3 -m scripts.source_discovery tap --batch $S/lotto.jsonl -- collect --shards 1 --workers 1 --eures-lane --eures-mode search --output ...`
esegue `collector.daily` con gli stessi argomenti. Un errore dell'osservatore viene contato e ignorato.

## Dati conservati

Fonte e ID pubblico della vacancy, ciclo e data, paesi, luogo, datore, sito dichiarato (schema, host, percorso), tenant ATS riconosciuti, titolo,
segnali HR/stage/idoneità, lingua, data di pubblicazione. **Mai**: descrizione, contatti, `legalID`, parametri URL, link non ATS trovati nel testo.
Il nome del titolare nelle ditte individuali viene tagliato. Livelli di evidenza: 4 stage HR con idoneità confermata, 3 stage HR con idoneità non indicata,
2 solo stage, 1 solo HR, 0 nessuno o idoneità esclusa. Un link nell'annuncio indica un tenant, non prova l'accesso.

## Identità

- **Confermata**: due segnali indipendenti (nome e dominio) oppure tenant ATS esatto con un solo datore registrato.
- **Probabile**: un solo segnale. Solo nome, stesso dominio con altro nome, dominio nazionale, nome esteso, nome ambiguo.
- **Irrisolta**: nessuna corrispondenza.

Le somiglianze testuali non uniscono mai. Nome e dominio che indicano datori diversi producono `identity-conflict`. I tenant ATS restano distinti;
www e careers convergono sul dominio registrabile, calcolato con una regola breve e non con la Public Suffix List completa.
`loose_name` legge le forme legali puntate (`S.p.A.`, `s.r.o.`), che `name_key` della #245 spezza. Gli ID della #245 non cambiano.

Riesame degli indizi PP-27 (`alias-review`, solo CSV CEE; il CSV PP-13 non è accessibile): 99 coppie contro le 101 riportate.
70 solo testuali, 16 con dominio comune, 7 con domini diversi, 4 differenti solo per forma legale, 2 con domini nazionali.
Le 7 aziende con alias multipli differiscono solo per maiuscole. L'ID ATS discordante proviene dal PP-13 e **non è riesaminato**. Nessuna unione automatica.

## Esclusioni e priorità

Le esclusioni sono blocchi, calcolati prima del punteggio: unione di `excluded-hosts.json`, elenco di `weekly_discovery`, host Workday esclusi, piattaforme
(SmartRecruiters, Ashby, wd3), gruppi nominati in AGENTS.md, datori esclusi nel dossier del 7 dicembre, fonti sospese. L'intero dominio registrabile è bloccato.
Una revisione nel motore non toglie un blocco: serve modificare l'elenco documentato.

Tre indici 0–100 separati: evidenza, potenziale, costo tecnico. La priorità li combina (0,35 / 0,45 / 0,20) e ogni punto ha un motivo leggibile.
**Non è una probabilità e il benchmark non ne dimostra la superiorità.** L'inglese aggiunge punti e la lingua locale non ne toglie.

## Coda

Classi: `new-company`, `known-company-no-source`, `new-tenant-known-company`, `new-vacancy-known-source`, `disabled-source-to-reassess`, `active-source`,
`documented-exclusion`, `duplicate`, `identity-conflict`, `candidate-to-review`. Un candidato già rivisto resta chiuso finché non emergono almeno due nuove vacancy HR,
un'evidenza più forte o un nuovo tenant. Le fonti improduttive tornano dopo 60 giorni solo nei mesi di selezione. Le esclusioni mai. Emivita del potenziale: 45 giorni.

## Passaggi verso l'attivazione

| Fase | Ingresso | Uscita |
| --- | --- | --- |
| Discovery | vacancy ricevuta da raccolta autorizzata | evidenza 3 o 4 |
| Identità | entità con evidenza | nessun conflitto, duplicato o esclusione |
| Coda di revisione | stato aperto e canale ufficiale | **il maintainer accetta** |
| Pre-verifica PP-30 | **il maintainer** aggiunge host e percorsi legali e approva | robots leggibile, percorso consentito |
| Revisione dei termini | report PP-30 | **il maintainer** compila `access_review` e motivazioni |
| Verifica PP-16 | `authorize` della #245 e gate `admit` | inventario letto entro il budget |
| Esclusività | report PP-16 | almeno uno stage non riconciliato con il catalogo |
| Proposta | esclusività dimostrata | **decisione separata**; fonte disabilitata fino ad allora |

Il motore calcola la fase e prepara i file, non avvia nulla. La #247 accetta solo sei host fissi: per altri candidati va estesa in una sua revisione.

## Persistenza riservata

Il repository è pubblico. [GitHub](https://docs.github.com/en/actions/managing-workflow-runs/downloading-workflow-artifacts) consente di scaricare gli artefatti a chi
ha effettuato l'accesso e può leggere il repository, quindi **un artefatto in chiaro non è privato**. Cache e log non sono un'alternativa riservata.

| Opzione | Esito |
| --- | --- |
| Stato locale esterno | **Implementato.** Permessi 0600, scadenza a 180 giorni, transazioni atomiche |
| Artefatto cifrato verso un certificato pubblico | **Implementato e provato con chiavi temporanee, non attivo.** Nessun segreto in Actions |
| Repository privato o archivio esterno | Non scelto: richiede una credenziale |

Per la persistenza automatica servono tre decisioni del maintainer: generare in locale la coppia di chiavi e custodire quella privata; versionare solo il certificato;
modificare `eures.yml` così:

```yaml
      - run: |
          python -m scripts.source_discovery tap --batch "$RUNNER_TEMP/d.jsonl" -- collect ...argomenti attuali...
          python -m scripts.source_discovery seal "$RUNNER_TEMP/d.jsonl" "$RUNNER_TEMP/d.cms" --certificate discovery-registry/engine/recipient.crt
      - uses: actions/upload-artifact@v4
        with: {name: discovery-sealed, path: '${{ runner.temp }}/d.cms', retention-days: 14}
```

Rischi residui: il testo cifrato resta scaricabile, la dimensione è visibile, la perdita della chiave rende illeggibili i lotti. Il passo `seal` va reso non bloccante per la raccolta.
