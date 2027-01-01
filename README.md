# National Procurement Intelligence | سکوی هوشمند مناقصات و مزایدات

**Status: v0.1 prototype scaffold — not government-deployed and not TRL-5.**

An explainable decision-support and oversight platform proposed for Iran's Plan and Budget Organization. Covers one/two-stage and public/restricted tenders, auctions, quotations, direct awards, contracts, amendments, and budget oversight. It must integrate with, not replace, official SETAD and other legally authorized systems. The exact identity of the user-mentioned ساتع system needs confirmation with its owner.

## Project contents
- docs/BRS.md — business requirements and intended KPIs
- docs/SRS.md — detailed system and data requirements
- docs/ARCHITECTURE.md — architecture and delivery gates
- docs/DATA_SOURCES.md — candidate real-data sources and governance
- data/synthetic/records.json — 3 clearly synthetic examples
- data/real/README.md — real data is not yet acquired
- app/core.py — transparent indicators for analyst review
- app/main.py — FastAPI demo endpoints
- tests/test_core.py — rule-engine unit tests
- Dockerfile, docker-compose.yml, GitHub Actions workflow

## Local run
```bash
python -m venv .venv
# activate your virtual environment
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8017
python -m pytest -q
```
API docs: http://127.0.0.1:8017/docs
Or run `docker compose up --build` (localhost port 8017).

## Data and deployment safeguards
No public procurement records have been downloaded or verified. All example records are fabricated, marked `synthetic=true`. No actual AI model has been trained. Do not treat illustrative rule thresholds as law. No automatic supplier exclusion, binding award, or corruption allegation. Official API authorization, provenance, protected-bid controls, formal pilot evaluation, and deployment are future milestones.

### Official/public starting points
- https://setadiran.ir
- https://fe.setadiran.ir/centralboard/#/central-board-0
- https://cdb.mporg.ir (availability/permissions to verify)
- https://regulation.tax.gov.ir/lwvi?lid=txs5000109732&ty=qh&txt=

### Licensing
Software licensing remains unspecified pending project-owner and government publication decisions. Never push government-sensitive records to a public repository.
