"""Local full-stack prototype. Authenticated synthetic workspace; no official transaction authority."""
import base64, binascii, csv, hashlib, hmac, io, json, os, re, secrets, time
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from .core import analyze
from .models import CaseInput, OfferInput, DocumentInput, ReviewInput, LoginInput, utc
from .screening import screen_case, POLICY_VERSION
from .nlp import suggest
from .document_tools import extract,verify_demo_signature,capabilities
from .simulation import population,case_index,clean_case,DATA
from .simulation_screening import screen_simulation,procurement_case
from .analytics import analyze_simulation
from .storage import ROOT, db, init, uid, now, payload, all_payload, audit, load_offers

@asynccontextmanager
async def lifespan(app):
    init()
    yield
app=FastAPI(title="NAPAS | غربالگری هوشمند معاملات",version="0.3.0",lifespan=lifespan)
app.mount("/static",StaticFiles(directory=ROOT/"frontend"),name="static")

def fail(status,detail): raise HTTPException(status,detail)
def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def configured_keys():
    return {k:os.getenv("NPIP_"+k.upper()+"_KEY","") for k in ("operator","auditor")}
def role(authorization: str|None=Header(None)):
    if not authorization or not authorization.startswith("Bearer "): fail(401,"Authentication required")
    token=authorization[7:]
    with db() as c:
        row=c.execute("SELECT role FROM sessions WHERE hash=? AND expires>?",(digest(token),int(time.time()))).fetchone()
    if not row: fail(401,"Session expired or invalid")
    return row["role"]
def operator(r=Depends(role)):
    if r!="operator": fail(403,"Operator required")
    return r
def auditor(r=Depends(role)):
    if r!="auditor": fail(403,"Auditor required")
    return r
def get_case(c,cid):
    result=payload(c.execute("SELECT payload FROM cases WHERE id=?",(cid,)).fetchone())
    if not result: fail(404,"Case not found")
    return result
def get_offer(c,oid):
    result=c.execute("SELECT * FROM offers WHERE id=?",(oid,)).fetchone()
    if not result: fail(404,"Offer not found")
    return result
def snapshot_hash(case,offers):
    return hashlib.sha256(json.dumps({"case":case,"offers":offers},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def latest(c,cid):
    row=c.execute("SELECT id,created_at,payload FROM runs WHERE case_id=? ORDER BY rowid DESC LIMIT 1",(cid,)).fetchone()
    if not row: return None
    result={"id":row["id"],"created_at":row["created_at"],**payload(row)}
    result["stale"]=result["input_sha256"]!=snapshot_hash(get_case(c,cid),load_offers(c,cid)) or result["policy_version"]!=POLICY_VERSION
    return result
def save(c,table,record,foreign=None):
    # Table names static at call sites.
    if foreign is None: c.execute(f"INSERT INTO {table} VALUES (?,?)",(record["id"],json.dumps(record,ensure_ascii=False)))
    else: c.execute(f"INSERT INTO {table} VALUES (?,?,?)",(record["id"],foreign,json.dumps(record,ensure_ascii=False)))
@app.middleware("http")
async def headers(request:Request,call_next):
    response=await call_next(request)
    response.headers["X-Content-Type-Options"]="nosniff"
    response.headers["X-Frame-Options"]="DENY"
    response.headers["Referrer-Policy"]="no-referrer"
    if request.url.path.startswith("/api/"): response.headers["Cache-Control"]="no-store"
    if request.url.path=="/" or request.url.path.startswith("/static/"):
        response.headers["Content-Security-Policy"]="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'"
    return response
@app.get("/")
def home(): return FileResponse(ROOT/"frontend/index.html")
@app.get("/health")
def health(): return {"status":"ok","mode":"synthetic","version":"0.3.0"}
@app.get("/records")
def records():
    return json.loads((ROOT/"data/synthetic/records.json").read_text(encoding="utf-8"))
@app.post("/api/login")
def login(data:LoginInput):
    keys=configured_keys()
    if not all(len(v)>=12 for v in keys.values()) or keys["operator"]==keys["auditor"]:
        fail(503,"Configure two distinct NPIP_OPERATOR_KEY and NPIP_AUDITOR_KEY values (12+ chars).")
    found=next((r for r,key in keys.items() if hmac.compare_digest(data.key.encode(),key.encode())),None)
    if not found: fail(401,"Invalid key")
    token=secrets.token_urlsafe(32)
    with db() as c:
        c.execute("DELETE FROM sessions WHERE expires<=?",(int(time.time()),))
        c.execute("INSERT INTO sessions VALUES (?,?,?)",(digest(token),found,int(time.time())+3600))
        audit(c,found,"login","session")
    return {"token":token,"role":found,"expires_in":3600}
@app.post("/api/logout")
def logout(authorization: str=Header(...),r=Depends(role)):
    with db() as c:
        c.execute("DELETE FROM sessions WHERE hash=?",(digest(authorization[7:]),))
        audit(c,r,"logout","session")
    return {"ok":True}
@app.get("/api/cases")
def cases(r=Depends(role)):
    with db() as c:
        rows=all_payload(c.execute("SELECT payload FROM cases ORDER BY rowid DESC"))
        for case in rows:
            case["offer_count"]=c.execute("SELECT count(*) FROM offers WHERE case_id=?",(case["id"],)).fetchone()[0]
            run=latest(c,case["id"])
            case["screened"]=bool(run and not run["stale"])
            case["stale"]=bool(run and run["stale"])
            case["exceptions"]=sum(x["requires_review"] for x in run["results"]) if run and not run["stale"] else None
        return rows
@app.get("/api/summary")
def summary(r=Depends(role)):
    with db() as c:
        rows=all_payload(c.execute("SELECT payload FROM cases"))
        results=[latest(c,x["id"]) for x in rows]
        screened=[x for x in results if x and not x["stale"]]
        counts={x:0 for x in ["criteria_met","criteria_not_met","exception"]}
        for result in screened:
            for item in result["results"]: counts[item["outcome"]]+=1
        return {"cases":len(rows),"offers":c.execute("SELECT count(*) FROM offers").fetchone()[0],
             "screened_cases":len(screened),"results":counts,"synthetic":True,"policy_version":POLICY_VERSION}
@app.post("/api/cases",status_code=201)
def make_case(data:CaseInput,r=Depends(operator)):
    record={"id":"SYN-"+uid(),**data.model_dump(),"deadline":utc(data.deadline)}
    with db() as c: save(c,"cases",record); audit(c,r,"create_case",record["id"])
    return record
@app.get("/api/cases/{cid}")
def case_detail(cid:str,r=Depends(role)):
    with db() as c:
        result=get_case(c,cid)
        return {"case":result,"offers":load_offers(c,cid),"latest_run":latest(c,cid)}
@app.post("/api/cases/{cid}/offers",status_code=201)
def make_offer(cid:str,data:OfferInput,r=Depends(operator)):
    record={"id":"SYN-B-"+uid(),**data.model_dump(),"submitted_at":utc(data.submitted_at)}
    with db() as c:
        get_case(c,cid); save(c,"offers",record,cid); audit(c,r,"create_offer",record["id"],cid)
    return record
@app.post("/api/offers/{oid}/documents",status_code=201)
def upload(oid:str,data:DocumentInput,r=Depends(operator)):
    try: raw=base64.b64decode(data.content_b64,validate=True)
    except (ValueError,binascii.Error): fail(422,"Invalid base64")
    if not raw or len(raw)>2_000_000: fail(413,"Maximum document bytes: 2 MB")
    name=Path(data.name).name
    try:
        extracted=extract(raw,name)
    except Exception: fail(422,"Document extraction failed or format unsupported")
    text=extracted["text"]
    signature=verify_demo_signature(raw,data.signature_b64,data.signer_key_id)
    # Even a valid demo signature does not establish real identity or official authenticity.
    normalized=text.translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩","01234567890123456789")).replace("ي","ی").replace("ك","ک")
    matches=re.findall(r"(?:شماره|شناسه)\s*[:：]?\s*([0-9]{3,20})",normalized)[:10]
    record={"id":uid(),"kind":data.kind,"name":name,"verified":False,"verification_basis":"unverified_upload",
            "sha256":hashlib.sha256(raw).hexdigest(),"excerpt":normalized[:1000],"candidate_identifiers":matches,"characters_extracted":len(normalized),"classification_suggestion":suggest(normalized),"extraction_mode":extracted["mode"],"extraction_status":extracted["status"],"signature_verification":signature}
    with db() as c:
        get_offer(c,oid); save(c,"documents",record,oid); audit(c,r,"upload_document",record["id"],oid)
    return record
def execute_screen(c,cid,r):
    case=get_case(c,cid); offers=load_offers(c,cid)
    if not offers: fail(409,"No offers to screen")
    result=screen_case(case,offers)
    rid=uid(); stamp=now()
    result["input_sha256"]=snapshot_hash(case,offers)
    c.execute("INSERT INTO runs VALUES (?,?,?,?)",(rid,cid,stamp,json.dumps(result,ensure_ascii=False)))
    audit(c,r,"screen",rid,cid+" "+POLICY_VERSION)
    return {"id":rid,"created_at":stamp,"stale":False,**result}
@app.post("/api/cases/screen-all")
def screen_all(r=Depends(operator)):
    with db() as c:
        ids=[x[0] for x in c.execute("SELECT DISTINCT case_id FROM offers ORDER BY case_id")]
        runs=[execute_screen(c,cid,r) for cid in ids]
    return {"cases_screened":len(runs),"offers_screened":sum(len(x["results"]) for x in runs)}
@app.post("/api/cases/{cid}/screen")
def run(cid:str,r=Depends(operator)):
    with db() as c: return execute_screen(c,cid,r)
@app.post("/api/runs/{rid}/offers/{oid}/review")
def review(rid:str,oid:str,data:ReviewInput,r=Depends(auditor)):
    with db() as c:
        row=c.execute("SELECT * FROM runs WHERE id=?",(rid,)).fetchone()
        if not row or not any(x["offer_id"]==oid and x["requires_review"] for x in payload(row)["results"]): fail(404,"Reviewable result not found")
        record={"id":uid(),**data.model_dump(),"at":now(),"role":r}
        c.execute("INSERT INTO reviews VALUES (?,?,?,?)",(record["id"],rid,oid,json.dumps(record,ensure_ascii=False)))
        audit(c,r,"review",record["id"],rid+" "+oid)
    return record
@app.get("/api/runs/{rid}/reviews")
def review_history(rid:str,r=Depends(role)):
    with db() as c:
        return [{"offer_id":x["offer_id"],**payload(x)} for x in c.execute("SELECT offer_id,payload FROM reviews WHERE run_id=? ORDER BY rowid",(rid,))]
@app.get("/api/audit")
def audit_log(r=Depends(auditor)):
    with db() as c: return [dict(x) for x in c.execute("SELECT * FROM audit ORDER BY seq DESC LIMIT 500")]
@app.get("/api/cases/{cid}/report")
def report(cid:str,r=Depends(role)):
    with db() as c:
        get_case(c,cid); run=latest(c,cid)
        if not run or run["stale"]: fail(409,"Screen current case inputs first")
    out=io.StringIO(); w=csv.writer(out)
    w.writerow(["offer_id","policy_version","preliminary_outcome","provisional_rank","rule","status","evidence"])
    def safe(value):
        s=str(value or "")
        return "'"+s if s.startswith(("=","+","-","@","\t","\r")) else s
    for row in run["results"]:
        for check in row["checks"]: w.writerow([safe(x) for x in [row["offer_id"],run["policy_version"],row["outcome"],row["provisional_rank"],check["code"],check["status"],check["evidence"]]])
    return StreamingResponse(iter(["\ufeff"+out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":"attachment; filename=screening.csv"})

@app.get("/api/simulation/summary")
def simulation_summary(r=Depends(role)):
    manifest=json.loads((DATA.parent/"manifest.json").read_text(encoding="utf-8"))
    metrics=json.loads((DATA.parent/"metrics.json").read_text(encoding="utf-8"))
    workflow=json.loads((DATA.parent/"workflow_metrics.json").read_text(encoding="utf-8"))
    return {"manifest":manifest,"metrics":metrics,"workflow":workflow,"capabilities":capabilities()}
@app.get("/api/simulation/cases")
def simulation_cases(source:str="ALL",offset:int=0,limit:int=25,r=Depends(role)):
    if source not in ("ALL","SETAD","SATE") or offset<0 or not 1<=limit<=100:fail(422,"Invalid filters")
    rows=[c for c in population() if source=="ALL" or c["source_profile"]==source]
    return {"total":len(rows),"offset":offset,"items":[{k:v for k,v in c.items() if k not in ("offers","split")} | {"offer_count":len(c["offers"])} for c in rows[offset:offset+limit]]}
@app.get("/api/simulation/cases/{cid}")
def simulation_detail(cid:str,r=Depends(role)):
    c=case_index().get(cid)
    if c is None:fail(404,"Simulation case not found")
    return {"case":clean_case(c),"screening":screen_simulation(c),"analytics":analyze_simulation(c)}
@app.post("/api/simulation/cases/{cid}/adopt",status_code=201)
def adopt_simulation(cid:str,r=Depends(operator)):
    c=case_index().get(cid)
    if c is None:fail(404,"Simulation case not found")
    if c["source_profile"]!="SETAD":fail(409,"SATE research calls use separate evaluation")
    case,offers=procurement_case(c)
    with db() as conn:
        if conn.execute("SELECT 1 FROM cases WHERE id=?",(cid,)).fetchone():fail(409,"Case already imported")
        save(conn,"cases",case)
        for o in offers:
            docs=o.pop("documents")
            save(conn,"offers",o,cid)
            for d in docs:save(conn,"documents",d,o["id"])
        audit(conn,r,"adopt_synthetic",cid,"SETAD profile simulation; not real portal data")
    return {"id":cid,"synthetic":True,"offer_count":len(offers)}
