from app.core import analyze, validate_record

def record(**kwargs):
    return {"id": "S1", "title": "demo", "source": "synthetic://demo", "record_type": "tender",
            "published_at": "2026-12-01", "entity": "demo", "synthetic": True, **kwargs}

def test_validate_good():
    assert validate_record(record()) == []

def test_validate_bad_date():
    assert "invalid_published_at" in validate_record(record(published_at="not-a-date"))

def test_single_bid_flag():
    assert "SINGLE_BID" in [x["code"] for x in analyze(record(bids_count=1))["flags"]]

def test_estimate_flag():
    assert "ABOVE_ESTIMATE" in [x["code"] for x in analyze(record(estimate_irr=100, award_irr=130))["flags"]]

def test_no_flags_for_auction():
    assert analyze(record(record_type="auction", bids_count=1))["flag_count"] == 0
