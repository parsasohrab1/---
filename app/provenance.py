"""Verified-source ingestion utility for public notice metadata; not bidder data."""
import gzip, hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

def import_ocds(source: Path, destination: Path, url: str, authorization: str):
    if urlparse(url).scheme!="https" or not urlparse(url).hostname:
        raise ValueError("HTTPS source URL required")
    if len(authorization.strip())<10:
        raise ValueError("Record actual publication rights or authorization")
    raw=source.read_bytes()
    if len(raw)>100_000_000: raise ValueError("Maximum file size 100 MB")
    if source.name.endswith((".jsonl",".jsonl.gz")):
        def lines():
            opener=gzip.open if source.name.endswith(".gz") else open
            total=0
            with opener(source,"rb") as f:
                for line in f:
                    total+=len(line)
                    if total>300_000_000 or len(line)>5_000_000:
                        raise ValueError("Public file exceeds decompressed import limit")
                    if line.strip():
                        record=json.loads(line)
                        yield record.get("compiledRelease",record)
        releases=lines()
    else:
        package=json.loads(raw)
        releases=package.get("releases") or [r.get("compiledRelease",{}) for r in package.get("records",[])]
    rows=[]
    seen=set()
    for r in releases:
        t=r.get("tender") or {}
        ocid=r.get("ocid")
        if not ocid or not t.get("title") or ocid in seen: continue
        seen.add(ocid)
        # Minimized public metadata only: no bidder details, award decisions or personal contacts.
        rows.append({"ocid":ocid,"title":str(t["title"])[:400],"date":r.get("date"),"status":t.get("status"),
                     "procurement_method":t.get("procurementMethod"),"currency":(t.get("value") or {}).get("currency"),
                     "value":(t.get("value") or {}).get("amount"),"synthetic":False})
    if not rows: raise ValueError("No valid public tender metadata")
    manifest={"source_url":url,"authorization_or_license":authorization,"imported_utc":datetime.now(timezone.utc).isoformat(),
              "raw_sha256":hashlib.sha256(raw).hexdigest(),"records":len(rows),"schema_version":"ocds-minimized-v1",
              "synthetic":False,"source_verified_by_operator":False,"use":"external benchmarking only; not official Iranian eligibility data"}
    destination.mkdir(parents=True,exist_ok=True)
    (destination/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    (destination/"notices.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest
