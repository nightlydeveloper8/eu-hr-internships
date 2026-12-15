## 15 dicembre 2026 — Registro persistente di discovery (PP-24)

Nuovo `scripts/discovery_registry.py` (solo libreria standard, nessuna rete) e dati in `discovery-registry/`, fuori da `data/`, `src/`, `collector/**` e dal build Cloudflare.
Riusa `canonical_url`, `identify_channel`, `company_key`-style e il gate PP-16 `admit`: importa CSV/JSON con profilo, deduplica, classifica in 6 classi, accoda le identità incerte.
L'import non concede mai autorizzazioni: `authorize` richiede revisione esplicita e `export-pp16` rilegge il gate.
Registro vuoto: nessun dato reale importato né catalogo toccato. Da fare: primo import dei CSV PP-13 e delle sessioni precedenti dopo la revisione.
