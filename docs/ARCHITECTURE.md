# Architecture v0.3
```
Browser (RTL HTML/CSS/JS; same origin)
    -> Authenticated FastAPI
         -> validated case/offer records
         -> text/PDF extraction, normalized identifiers, fingerprint
         -> versioned deterministic screening engine
         -> SQLite cases/offers/documents/results/reviews/sessions/audit
         -> dashboard, CSV, exception-review workflow
Offline OCDS import -> data/real/local (ignored by Git; separate from demo)
```
Two role keys are for a local demo only; sensitive real data is not supported. No official API is connected. Audit events are append-only through API but administrators with filesystem access could alter SQLite. Uploaded raw files are not retained. For production, introduce individual SSO/MFA, encrypted object storage, isolated parser workers, PostgreSQL, immutable/auditable external logs, data segregation, formal policy approval and signed source and evidence provenance.


## v0.3 additions
Simulation gzip → cached schema profile store → source-specific screening + analytics → authenticated paginated API → RTL dashboard. SETAD adapter copies synthetic case and fixture docs into SQLite. SATE remains separate read-only simulated research workflow. OCR extracts from bounded ephemeral document files; Ed25519 checks demo trust; unverified metadata only. No live integration.
