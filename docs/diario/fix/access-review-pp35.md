## 15 dicembre 2026 — Correzione pre-verifica accessi PP-35
Riprodotto offline `TypeError` nel Markdown per host approvato; corretta `append` e aggiunto riepilogo budget interrotto con costi parziali.
Aggiunti 7 test end-to-end oltre ai 18 precedenti: output JSON/Markdown, robots/documenti HTTP, budget, approvazioni miste e sei host.
25 test mirati superati; workflow invariato, allowlist sempre di sei, nessuna richiesta reale o autorizzazione automatica.
Limite: estendere la lista host richiede ancora modifica di codice e revisione.
Prossimo passo: revisione PR; futura lista estensibile può stare in manifest revisionato, con limiti runtime e campi approval, senza input al dispatch.
