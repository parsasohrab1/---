# Software Requirements Specification — v0.2
## Implemented requirements
| ID | Functional requirement | Implementation |
|---|---|---|
| FR-01 | Role-authenticated local workspace | app/main.py: login/logout + authorization |
| FR-02 | Persistent synthetic case catalog, offer creation and search | SQLite + /api/cases and RTL UI |
| FR-03 | Seven procedure labels and configurable minimum technical, base/estimate, deadline and required document types | Pydantic CaseInput |
| FR-04 | Extract UTF-8 textual PDF/TXT; normalize Persian digits; evidence hash | upload endpoint |
| FR-05 | Automated deterministic screening and batch run, per-rule evidence, version and snapshot hash | app/screening.py |
| FR-06 | Preliminary match / mismatch / exception, rank by price with auction direction and ties | screen_case |
| FR-07 | Auditor-only exception action, append audit history | review + audit endpoints |
| FR-08 | Invalidate stale result after input changes; CSV export | latest(), report |
| FR-09 | Summary and procedure-wise UI and mobile layout | frontend/ |
| FR-10 | Reproducible 21 synthetic cases/84 fictional bids | scripts/generate_synthetic.py |
| FR-11 | Separate minimized public OCDS import and manifest | app/provenance.py + script |

## Deferred requirements
Formal policy authoring and signed approval, identity/qualification validation through authorized registries, per-user SSO/MFA, actual digital-signature and OCR validation, secure raw evidence access, two-stage envelope segregation and deadlines, scoring weights approved per procurement, corrections with formal versioned submissions, bidder-facing appeals, official registry synchronization, PostgreSQL and migration to production, tamper-evident external audit, privacy retention, storage encryption and relevant-environment deployment. No real-world training or accuracy claims; synthetic document-type classifier only.

## Nonfunctional
NFR-01 Source provenance and actual/synthetic separation mandatory.
NFR-02 Minimum local authentication with distinct keys and one-hour hashed session tokens; role enforcement on every restricted endpoint.
NFR-03 Local-only exposure; production requires TLS, individual identity, rate limits, access monitoring, DLP, hardened isolated extraction workers, backups, penetration and restore tests.
NFR-04 RTL and responsive UI; accessibility verification required before release.
NFR-05 P95 cached query <500ms and 99.5% availability are future pilot targets, not achieved measurements.
NFR-06 No protected portal scraping, CAPTCHA bypass, sealed bid leakage, or inference of official authenticity.
NFR-07 Objective criterion outcomes only preliminary; ambiguity and mismatch remain contestable.
NFR-08 Reproducible synthetic generation, tested endpoints and CI.


## v0.3 additional requirements
FR-11: authenticated paginated simulation API and profile filtering, source-specific checks and SETAD-only operator adoption. FR-12: price baseline/model and non-decisional signal explanations; no scenario labels in browse API. FR-13: bounded OCR for PNG/JPEG/scanned PDF with explicit availability/status, detached demo signature check; no identity inference. FR-14: dataset/model/versioned metrics, group-disjoint validation, reproducible tests. NFR: no production use, scope/limits visible.
