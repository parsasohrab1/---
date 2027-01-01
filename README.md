# NAPAS | سکوی ملی غربالگری هوشمند مناقصات و مزایدات

**v0.3.0 — full-stack source-field-inspired synthetic MVP, proposed for Iran Plan and Budget Organization; not endorsed, not production-ready, not TRL-5.**

## هدف
حذف غربالگری دستی روزمره با اجرای خودکار کنترل‌های مستند و قابل تکرار: کامل بودن مدارک، مهلت دریافت، معیار فنی و مالی، رتبه‌بندی مقدماتی و تفکیک موارد مبهم. نتیجه، تصمیم حقوقی نهایی، احراز اصالت رسمی یا تعیین برنده نیست. تنها موارد استثنا به مسیر ناظر ارسال می‌شوند.

## قابلیت‌های اجرایی
- Persian RTL dashboard, search and filters, seven procedure types, creating synthetic cases/offers.
- FastAPI + SQLite persisted cases, proposals, document metadata, sessions, immutable-by-API screening runs and reviewer actions.
- Operator/auditor separation, expiring hashed sessions, logout, server-side authorization.
- Single-case and batch screening (deterministic DEMO-2.0 policy); evidence per rule, missing/failed/matched distinction, equal-price ties, auction price direction, no direct-award ranking.
- Text/PDF extraction, Persian OCR (Tesseract fas when installed), Persian digit normalization, candidate ID extraction, SHA-256 document fingerprints and optional detached Ed25519 demo verification. **Uploaded files remain unverified**; no official identity verification. Raw file not retained; excerpt/metadata stored.
- CSV reports, audit feed, stale-result invalidation if offers/documents change.
- 21 reproducible fictional cases with 84 proposals, each visibly synthetic.
- Source-field-inspired simulation: 1,500 fictional notices, 7,366 offers, distinct SETAD procurement and SATE research profiles. Separate simulation dashboard, filters, explanations, model benchmark, SETAD adoption into demo workflow.
- Synthetic-only trained ridge price estimate and logistic price-signal detection with disjoint holdout; MAPE 14.535% vs 18.747% baseline, F1 89.26%, recall 81%. Signals never affect screening.
- Persian document-type suggestion via a trained character n-gram Naive Bayes model; disjoint synthetic template holdout metrics in data/synthetic/nlp_metrics.json. Never verifies authenticity or changes screening outcomes.
- Public procurement OCDS import utility with minimal fields and provenance; **no actual public or official Iranian dataset downloaded**; imported metadata stays outside the demo screening workspace.

## اجرا (Docker)
1. Copy .env.example to .env. Set two distinct long random keys (operator and auditor, minimum 12 characters). Keep them private.
2. Run:
```bash
docker compose up --build
```
Open http://127.0.0.1:8017 (dashboard), http://127.0.0.1:8017/docs (API), http://127.0.0.1:8017/health.
Only localhost is exposed by Compose. Database persists in the npip_runtime named volume.

## Local Python (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:NPIP_OPERATOR_KEY = Read-Host "Operator access key"
$env:NPIP_AUDITOR_KEY = Read-Host "Auditor access key"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8017
```
Use the appropriate key in the login screen. Set strong keys, never commit them.
Linux/macOS: activate .venv/bin/activate and export the two environment variables.

## Test
```bash
python -m pytest -q
python -m compileall -q app
node --check frontend/app.js
```
Optional real browser smoke: install playwright, run playwright install chromium, then python scripts/browser_smoke.py. Tests use isolated temporary databases.

## Data, security and scope boundaries
All operational records here are fabricated. Do not upload real or confidential bid packets. The application is a local sandbox, not an approved governmental system. Login uses shared role keys, not individual government identities; audit storage is append-only through the API, not tamper-proof. DEMO-2.0 is illustrative and not approved legislation. No live SETAD/ساتع/Sajat connectors, official digital signatures, sealed envelope handling, accredited production screening, external AI validation, or production security assessment. Real operation requires verified policy, authorized integration, individual SSO, independent validation, institutional review/appeal, privacy and security acceptance.

## Simulation & model reproduction

```bash
python -m scripts.generate_simulation
python -m scripts.train_analytics
python -m scripts.evaluate_workflows
```
[Compressed dataset](data/simulation/population.jsonl.gz) · [Manifest](data/simulation/manifest.json) · [Metrics](data/simulation/metrics.json) · [Workflow metrics](data/simulation/workflow_metrics.json). These are original synthetic records, NOT actual portal exports or calibrated Iranian market data. Docker installs OCR language files; native environments need Tesseract and Persian language data plus poppler-utils for scanned PDF.

## Documents
- [BRS](docs/BRS.md), [SRS](docs/SRS.md), [Architecture](docs/ARCHITECTURE.md)
- [Data acquisition](docs/DATA_SOURCES.md), [Pilot & TRL evidence](docs/TRL5_PLAN.md)
- [API and policy](docs/SCREENING_POLICY.md), [Module status](docs/MODULES.md)
- [Simulation schema and provenance](docs/SIMULATION_PROFILE.md), [Validation report](docs/VALIDATION_REPORT.md)
