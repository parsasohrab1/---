# Business Requirements Specification — v0.3

Proposed beneficiary: Iran Plan and Budget Organization. No institutional endorsement assumed.

## Purpose
Replace routine manual screening work, not official legal authority. Run consistent, explainable checks across tenders, auctions and quotations. Operators prepare transaction data, the engine automatically applies the versioned criteria, and the oversight role handles exceptions, corrections and appeals.

## Requirements and acceptance
| ID | Requirement | Pilot acceptance target (unmeasured) |
|---|---|---|
| B-01 | Import authorized transaction metadata and evidence with source lineage | 100% provenance for real items |
| B-02 | Apply type-aware, criterion-level screening | 100% execution of approved deterministic criteria on complete structured inputs |
| B-03 | Extract structured information from Persian documents | >=98% field precision on independent annotated documents; report recall |
| B-04 | Route missing, ambiguous and mismatched criteria to exception queue | 100% uncertain cases not falsely marked satisfied |
| B-05 | Generate reason codes, policy version and reproducible evidence | 100% traceable results |
| B-06 | Rank comparable proposals using disclosed approved criteria | Agreement with blind expert benchmark, with ties and stage gates |
| B-07 | Maintain separate authority and appeal disposition | Zero automated binding legal award/exclusion |
| B-08 | Separate identities, protect sealed bids, log access and changes | Successful access control and security assessment |
| B-09 | Support bulk screening and dashboard | 90% reduction in routine manual time against measured baseline |
| B-10 | Support permitted SETAD, ساتع and related registry connections | Signed data-sharing and reconciliation |
## Stakeholders
Procurement officers, technical/financial committees, regulators, finance, auditors, data stewards and authorized suppliers. System owner must approve procedures, policy, and authority limits before pilot.
## Exclusions
Live procurement execution, legally binding disqualification or award, verification of legal authenticity from text, unapproved personal-data collection or protected bids. Individual identity, signed policies, formal appeals and official integrations are production gates.


## v0.3 scope extension
BR-11: automate illustrative routine checks for distinct SETAD procurement/auction and SATE research calls; keep ambiguity in exception route. BR-12: source-inspired synthetic population and segregated provenance. BR-13: price signals are advisory only; no automatic fraud/exclusion decision.
