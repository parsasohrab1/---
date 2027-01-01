"""Local persistent demo store. Real restricted bids are not supported."""
import json, os, sqlite3, uuid
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")
def uid(): return uuid.uuid4().hex
def db_path(): return Path(os.environ.get("NPIP_DB",str(ROOT/"runtime/npip.sqlite3")))
@contextmanager
def db():
    path=db_path(); path.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(path,timeout=10); conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback(); raise
    finally: conn.close()
def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS offers(id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,offer_id TEXT NOT NULL REFERENCES offers(id),payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,case_id TEXT NOT NULL REFERENCES cases(id),created_at TEXT NOT NULL,payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reviews(id TEXT PRIMARY KEY,run_id TEXT NOT NULL REFERENCES runs(id),offer_id TEXT NOT NULL REFERENCES offers(id),payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(seq INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, target TEXT NOT NULL, detail TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sessions(hash TEXT PRIMARY KEY,role TEXT NOT NULL,expires INTEGER NOT NULL);
        """)
        if c.execute("SELECT count(*) FROM cases").fetchone()[0]==0:
            seed=json.loads((ROOT/"data/synthetic/cases.json").read_text(encoding="utf-8"))
            for case in seed:
                offers=case.pop("offers")
                c.execute("INSERT INTO cases VALUES (?,?)",(case["id"],json.dumps(case,ensure_ascii=False)))
                for offer in offers:
                    docs=offer.pop("documents")
                    c.execute("INSERT INTO offers VALUES (?,?,?)",(offer["id"],case["id"],json.dumps(offer,ensure_ascii=False)))
                    for doc in docs: c.execute("INSERT INTO documents VALUES (?,?,?)",(doc["id"],offer["id"],json.dumps(doc,ensure_ascii=False)))
            audit(c,"system","seed","synthetic","Seeded synthetic fixtures only")
def payload(row): return json.loads(row["payload"]) if row else None
def all_payload(rows): return [payload(r) for r in rows]
def audit(c,actor,action,target,detail=""):
    c.execute("INSERT INTO audit(at,actor,action,target,detail) VALUES (?,?,?,?,?)",(now(),actor,action,target,detail))
def load_offers(c,case_id):
    offers=all_payload(c.execute("SELECT payload FROM offers WHERE case_id=? ORDER BY id",(case_id,)))
    for o in offers: o["documents"]=all_payload(c.execute("SELECT payload FROM documents WHERE offer_id=? ORDER BY id",(o["id"],)))
    return offers
