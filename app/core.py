"""Explainable, non-decisional risk indicators — not legal findings."""
from datetime import date

REQUIRED = {"id", "title", "source", "record_type", "published_at", "entity", "synthetic"}
VALID_TYPES = {"tender", "auction", "quotation", "contract", "direct_award", "purchase"}

def validate_record(record: dict) -> list[str]:
    errors = [f"missing:{field}" for field in sorted(REQUIRED - record.keys())]
    if record.get("record_type") not in VALID_TYPES:
        errors.append("invalid_record_type")
    if record.get("synthetic") not in (True, False):
        errors.append("synthetic_must_be_boolean")
    try:
        date.fromisoformat(record["published_at"])
    except (KeyError, TypeError, ValueError):
        errors.append("invalid_published_at")
    if not record.get("source"):
        errors.append("missing_source")
    return errors

def analyze(record: dict) -> dict:
    errors = validate_record(record)
    if errors:
        return {"id": record.get("id"), "valid": False, "errors": errors}
    flags = []
    if record.get("bids_count") == 1 and record["record_type"] == "tender":
        flags.append({"code": "SINGLE_BID", "severity": "medium", "explanation": "Only one bid recorded; contextual review is required."})
    if record.get("estimate_irr") and record.get("award_irr"):
        if record["award_irr"] / record["estimate_irr"] > 1.2:
            flags.append({"code": "ABOVE_ESTIMATE", "severity": "medium", "explanation": "Award exceeds estimate by >20%. Threshold is illustrative and NOT a legal limit."})
    return {"id": record["id"], "valid": True, "flags": flags, "flag_count": len(flags), "human_review_required": bool(flags), "synthetic": record["synthetic"]}
