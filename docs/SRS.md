# Software Requirements Specification (SRS) — v0.1

## Architecture
Prototype: modular Python FastAPI service with auditable deterministic risk rules and separate synthetic records. Future: PostgreSQL, object storage, background ingestion, React RTL UI, documented connectors, controlled ML and monitoring.

## Functional
FR-001 Approved CSV/JSON/API ingestion with capture timestamp, original ID, URL, hash, access authorization and schema version.
FR-002 Normalize Persian/Arabic characters and numerals and Jalali dates while retaining raw source values.
FR-003 Preserve raw snapshots, support cautious record deduplication and manual resolution.
FR-004 Canonical record types: tender, auction, quotation, purchase, contract, direct award.
FR-005 Model single/two-stage, public/restricted tender dimensions separately.
FR-006 Calculate explainable risk indicators; keep score separate from a legal finding.
FR-007 Implement least-privilege roles, SSO/MFA for production, access logs and approval workflows.
FR-008 Preserve immutable audit logs, record corrections and source lineages.
FR-009 Dashboards by agency, period, geographic unit, procedure, competition and value.
FR-010 Persian document extraction with page/document references and sensitive-data safeguards.
FR-011 Expose versioned APIs for search, drilldown, flag review, exports and feedback.
FR-012 Benchmark models on independently labeled real records; use entity/time holdouts and leakage prevention.
FR-013 Provide correction/appeal process before any consequential use.

## Nonfunctional
NFR-001 Explicit synthetic vs real separation.
NFR-002 No bypass of login, CAPTCHA, bidder confidentiality or site access policy.
NFR-003 TLS, least privilege, audit, encryption and secrets management for production.
NFR-004 Target P95 cached-query response <500 ms at defined pilot scale (not achieved).
NFR-005 Target 99.5% pilot availability, tested backup and restore (not achieved).
NFR-006 Persian RTL, inclusive design and Jalali/Gregorian display.
NFR-007 Reproducible CI tests and security reviews.
NFR-008 Traceable reasons and reproducible source evidence for every risk flag.

## Implemented demo API
GET /health; GET /records; POST /analyze; interactive API docs at /docs.

## Entities
Source, Snapshot, ProcurementNotice, Procedure, ProcuringOrganization, Supplier, Bid, AuctionLot, Contract, Amendment, Payment, Milestone, RiskFlag, Review, AuditEvent, DatasetManifest.

## Acceptance stages
G1 synthetic demonstration; G2 verified lawful records; G3 independent benchmark; G4 security/integration pilot; G5 relevant-environment validation and agency sign-off for TRL-5.
