# Candidate real-world sources and acquisition plan

| Source | Status | Required gate |
|---|---|---|
| https://fe.setadiran.ir/centralboard/#/central-board-0 | Public notice board identified; not downloaded | Access/license/policy checks; provenance and schema |
| https://setadiran.ir | Official portal identified | Approved data-sharing interface for systematic collection |
| https://cdb.mporg.ir | Contract portal referenced in public transparency regulations; live access unverified | Legal scope, reachability and usage rights |
| Official organization/ساتع exports | Not available | Named owner, permitted fields, confidentiality agreement |

Real data is **NOT** included in this version. Never misclassify invented synthetic records as measured data.

## Manifest contract
Each acquired row/batch must carry: dataset_id, source_system, source_url, retrieval_utc, original_record_id, sha256, authorization_or_license, pii_classification, schema_version, synthetic=false, verified_by.

## Model benchmarks
After permitted collection, establish labels from independent subject-matter reviewers; split by calendar period and procuring entity, report precision/recall/F1 and false-positive rates, drift, subgroup performance, confidence intervals and analyst decisions. Do not claim TRL-5 without a relevant-environment pilot.

## Boundaries
Public notice metadata does not authorize collecting confidential envelopes or personal/financial details. No use of private undocumented APIs or CAPTCHA bypass. Legal thresholds vary by year, must be versioned and verified before use.
