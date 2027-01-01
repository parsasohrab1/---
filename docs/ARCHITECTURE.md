# Architecture / Rollout Plan

```text
Public SETAD notices / authorized contract + ساتع exports / curated CSV
              |
    [Authorized source adapters]
              |
   [Raw snapshots + provenance]
              |
   [Validation + normalization + dedupe]
              |
  [Canonical PostgreSQL + secure object storage]
              |
  [Risk rules] [Persian NLP] [ML ranking, after real labels]
              |
   [Evidence-backed review and corrections]
              |
  [RBAC API] ---> [Persian RTL dashboards]
              |
    [Audit + observability + reporting]
```

Only the demo API and rules engine are implemented in v0.1.
1. Confirm stakeholder scope, ساتع identity, legal obligations and data sharing.
2. Ingest and reconcile historically published, authorized records.
3. Build Persian extraction, dedup and benchmark labels with oversight experts.
4. Implement secure workflows, monitoring, explainability and independent evaluation.
5. Pilot in a relevant institutional setting and assemble TRL-5 evidence.
