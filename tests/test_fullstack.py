import base64, tempfile, unittest, os, gzip
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app.screening import screen_case
from app.provenance import import_ocds
from app.nlp import suggest
import json

class TestFullStack(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.TemporaryDirectory()
        self.old={k:os.environ.get(k) for k in ("NPIP_DB","NPIP_OPERATOR_KEY","NPIP_AUDITOR_KEY")}
        os.environ.update(NPIP_DB=self.dir.name+"/test.db",NPIP_OPERATOR_KEY="test-operator-key-123",NPIP_AUDITOR_KEY="test-auditor-key-456")
        self.client=TestClient(app).__enter__()
        self.op=self.auth("test-operator-key-123")
        self.aud=self.auth("test-auditor-key-456")
    def tearDown(self):
        self.client.__exit__(None,None,None)
        for k,v in self.old.items():
            if v is None: os.environ.pop(k,None)
            else: os.environ[k]=v
        self.dir.cleanup()
    def auth(self,key):
        r=self.client.post("/api/login",json={"key":key});self.assertEqual(r.status_code,200)
        return {"Authorization":"Bearer "+r.json()["token"]}
    def case(self):
        return self.client.get("/api/cases",headers=self.op).json()[0]["id"]
    def screen(self,cid):
        r=self.client.post(f"/api/cases/{cid}/screen",headers=self.op);self.assertEqual(r.status_code,200);return r.json()
    def test_health_ui_and_public_mode(self):
        self.assertEqual(self.client.get("/health").json()["mode"],"synthetic")
        self.assertIn("NAPAS",self.client.get("/").text)
        self.assertEqual(self.client.get("/static/app.js").status_code,200)
    def test_auth_required(self):
        self.assertEqual(self.client.get("/api/cases").status_code,401)
    def test_wrong_key(self):
        self.assertEqual(self.client.post("/api/login",json={"key":"incorrect-key-value"}).status_code,401)
    def test_seed_and_summary(self):
        s=self.client.get("/api/summary",headers=self.op).json()
        self.assertEqual(s["cases"],21);self.assertEqual(s["offers"],84);self.assertEqual(s["screened_cases"],0)
    def test_roles(self):
        self.assertEqual(self.client.post(f"/api/cases/{self.case()}/screen",headers=self.aud).status_code,403)
        self.assertEqual(self.client.get("/api/audit",headers=self.op).status_code,403)
    def test_screen_explanations(self):
        r=self.screen(self.case());self.assertFalse(r["legal_decision"])
        self.assertEqual(len(r["results"]),4)
        self.assertEqual(len(r["input_sha256"]),64)
        self.assertTrue(any(x["outcome"]=="exception" for x in r["results"]))
        self.assertTrue(all(x["checks"] for x in r["results"]))
    def test_auditor_review_and_csv(self):
        cid=self.case();r=self.screen(cid);oid=next(x["offer_id"] for x in r["results"] if x["requires_review"])
        path=f"/api/runs/{r['id']}/offers/{oid}/review"
        body={"action":"request_correction","note":"Sample exception disposition"}
        self.assertEqual(self.client.post(path,headers=self.op,json=body).status_code,403)
        self.assertEqual(self.client.post(path,headers=self.aud,json=body).status_code,200)
        self.assertEqual(len(self.client.get(f"/api/runs/{r['id']}/reviews",headers=self.aud).json()),1)
        self.assertIn("preliminary_outcome",self.client.get(f"/api/cases/{cid}/report",headers=self.op).text)
        self.assertTrue(any(x["action"]=="review" for x in self.client.get("/api/audit",headers=self.aud).json()))
    def test_case_offer_upload(self):
        body={"title":"آزمایش","organization":"فرضی","procedure":"public_single","deadline":"2027-01-20T12:00:00Z","estimate_irr":100000,"required_docs":["registration"],"min_technical":70,"synthetic":True}
        r=self.client.post("/api/cases",headers=self.op,json=body);self.assertEqual(r.status_code,201);cid=r.json()["id"]
        self.assertEqual(self.client.post("/api/cases",headers=self.op,json={**body,"synthetic":False}).status_code,422)
        r=self.client.post(f"/api/cases/{cid}/offers",headers=self.op,json={"supplier":"فرضی یک","submitted_at":"2027-01-19T12:00:00Z","amount_irr":90000,"technical_score":80})
        self.assertEqual(r.status_code,201);oid=r.json()["id"]
        content=base64.b64encode("شناسه: ۱۲۳۴۵".encode()).decode()
        r=self.client.post(f"/api/offers/{oid}/documents",headers=self.op,json={"name":"demo.txt","kind":"registration","content_b64":content})
        self.assertEqual(r.status_code,201);self.assertEqual(r.json()["candidate_identifiers"],["12345"]);self.assertFalse(r.json()["verified"])
        self.assertEqual(self.screen(cid)["results"][0]["outcome"],"exception")
    def test_logout(self):
        self.assertEqual(self.client.post("/api/logout",headers=self.op).status_code,200)
        self.assertEqual(self.client.get("/api/cases",headers=self.op).status_code,401)
    def test_persistence(self):
        cid=self.case();r=self.screen(cid)
        self.assertEqual(self.client.get(f"/api/cases/{cid}",headers=self.op).json()["latest_run"]["id"],r["id"])

    def test_batch_and_stale(self):
        r=self.client.post("/api/cases/screen-all",headers=self.op)
        self.assertEqual(r.status_code,200);self.assertEqual(r.json()["offers_screened"],84)
        cid=self.case()
        self.assertTrue(self.client.get(f"/api/cases/{cid}",headers=self.op).json()["latest_run"]["stale"] is False)
        r=self.client.post(f"/api/cases/{cid}/offers",headers=self.op,json={"supplier":"new synthetic","submitted_at":"2027-01-19T12:00:00Z","amount_irr":90000,"technical_score":80})
        self.assertEqual(r.status_code,201)
        self.assertTrue(self.client.get(f"/api/cases/{cid}",headers=self.op).json()["latest_run"]["stale"])
        self.assertEqual(self.client.get(f"/api/cases/{cid}/report",headers=self.op).status_code,409)
        self.assertFalse(self.screen(cid)["stale"])

class TestRules(unittest.TestCase):
    def test_nlp_synthetic_label(self):
        r=suggest("ضمانت نامه بانکی شرکت در مناقصه")
        self.assertEqual(r["suggested_type"],"guarantee")
        self.assertTrue(r["synthetic_training"])
        self.assertIsNone(suggest("")["suggested_type"])
    def test_auction_rank_ties_and_missing(self):
        c={"procedure":"auction","required_docs":["registration"],"deadline":"2027-01-20T12:00:00+00:00","min_technical":70,"estimate_irr":100}
        def offer(i,amount): return {"id":str(i),"documents":[{"kind":"registration","verified":True,"id":"D"+str(i)}],"submitted_at":"2027-01-19T12:00:00+00:00","technical_score":90,"amount_irr":amount}
        rows=screen_case(c,[offer(1,120),offer(2,150),offer(3,150),offer(4,90),offer(5,None)])["results"]
        self.assertEqual([r["provisional_rank"] for r in rows],[2,1,1,None,None])
        self.assertEqual(rows[3]["outcome"],"criteria_not_met");self.assertEqual(rows[4]["outcome"],"exception")
    def test_import_provenance_and_minimization(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"test.json";dest=Path(d)/"out"
            path.write_text(json.dumps({"releases":[{"ocid":"fixture","date":"2020-01-01","tender":{"title":"fixture tender","value":{"amount":10,"currency":"USD"}},"parties":[{"private":"exclude"}]}]}))
            m=import_ocds(path,dest,"https://example.org/public.json","test fixture only")
            self.assertEqual(m["records"],1)
            self.assertNotIn("parties",(dest/"notices.json").read_text())
            self.assertFalse(m["source_verified_by_operator"])

    def test_jsonl_gzip_import(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"sample.jsonl.gz";dest=Path(d)/"out"
            with gzip.open(path,"wt",encoding="utf-8") as f:
                f.write(json.dumps({"ocid":"fixture","tender":{"title":"test"}})+"\n")
            m=import_ocds(path,dest,"https://example.org/public.jsonl.gz","test fixture only")
            self.assertEqual(m["records"],1)
