"""Minimal synthetic-only API for the procurement intelligence scaffold."""
import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .core import analyze

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title="Iran Procurement Intelligence — Prototype", version="0.1.0",
              description="Decision support only; no official SETAD/ساتع connection.")

class Record(BaseModel):
    id: str
    title: str
    source: str
    record_type: str
    published_at: str
    entity: str
    synthetic: bool
    bids_count: int | None = None
    estimate_irr: float | None = None
    award_irr: float | None = None

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/records")
def records() -> list[dict[str, Any]]:
    return json.loads((ROOT / "data/synthetic/records.json").read_text(encoding="utf-8"))

@app.post("/analyze")
def analyze_record(record: Record) -> dict[str, Any]:
    result = analyze(record.model_dump())
    if not result["valid"]:
        raise HTTPException(status_code=422, detail=result["errors"])
    return result
