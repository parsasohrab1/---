import base64, copy, gzip, hashlib, io, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from PIL import Image, ImageDraw, ImageFont
from app.analytics import analyze_simulation
from app.simulation import DATA, population, clean_case, generate
from app.simulation_screening import screen_simulation
from app.document_tools import extract, ocr_languages, verify_demo_signature
from fastapi.testclient import TestClient
from app.main import app

class SimulationTests(unittest.TestCase):
    def test_manifest_and_splits(self):
        m=json.loads((DATA.parent/"manifest.json").read_text())
        cases=population()
        self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(),m["sha256"])
        self.assertEqual(len(cases),1500)
        self.assertEqual(sum(len(c["offers"]) for c in cases),7366)
        self.assertEqual(m["real_records"],0)
        self.assertTrue(all(c["synthetic"] for c in cases))
        groups={split:{c["organization_id"] for c in cases if c["split"]==split}|{o["supplier_id"] for c in cases if c["split"]==split for o in c["offers"]} for split in ["train","validation","test"]}
        self.assertFalse(groups["train"]&groups["test"] or groups["train"]&groups["validation"] or groups["validation"]&groups["test"])
        self.assertEqual(tuple(generate()),cases)
    def test_metrics_and_label_isolation(self):
        m=json.loads((DATA.parent/"metrics.json").read_text())
        a=m["signal"]["ALL"]["model"]
        self.assertEqual(sum(a[k] for k in ("tp","tn","fp","fn")),1478)
        self.assertFalse(m["independent_real_validation"])
        self.assertLess(m["price"]["ALL"]["ridge"]["mape_pct"],m["price"]["ALL"]["reference_baseline"]["mape_pct"])
        c=next(x for x in population() if x["split"]=="test")
        self.assertEqual(analyze_simulation(c),analyze_simulation(clean_case(c)))
        self.assertTrue(all(x["decision_impact"]=="none" for x in analyze_simulation(c)["results"]))
        with self.assertRaises(ValueError):analyze_simulation({**c,"synthetic":False})
    def test_distinct_policies_and_guarantee(self):
        c=copy.deepcopy(next(x for x in population() if x["source_profile"]=="SETAD" and x["guarantee_required_irr"]>0))
        c["offers"][0]["guarantee_irr"]=1
        c["offers"][0]["guarantee_expiry"]=c["published_at"]
        row=screen_simulation(c)["results"][0]
        checks={x["code"]:x["status"] for x in row["checks"]}
        self.assertEqual(checks["GUARANTEE_AMOUNT"],"fail")
        self.assertEqual(checks["GUARANTEE_EXPIRY"],"fail")
        self.assertIsNone(row["provisional_rank"])
        r=screen_simulation(next(x for x in population() if x["source_profile"]=="SATE"))
        self.assertEqual(r["ranking_method"],"weighted_research_quality_not_price")
        self.assertFalse(r["legal_decision"])
        self.assertTrue(all("research_score" in x for x in r["results"]))
    def test_detached_signature(self):
        k=Ed25519PrivateKey.generate()
        pub=base64.b64encode(k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)).decode()
        raw="نمونه آزمایشی".encode();sig=base64.b64encode(k.sign(raw)).decode()
        with patch.dict(os.environ,{"NPIP_DEMO_SIGNING_PUBLIC_KEY":pub}):
            self.assertEqual(verify_demo_signature(raw,sig,"DEMO-ED25519")["status"],"valid_demo_signature")
            self.assertFalse(verify_demo_signature(raw,sig,"DEMO-ED25519")["official_identity_verified"])
            self.assertEqual(verify_demo_signature(raw+b"!",sig,"DEMO-ED25519")["status"],"invalid_signature_or_key")
            self.assertEqual(verify_demo_signature(raw,sig,"UNTRUSTED")["status"],"untrusted_key")
    def test_ocr_behavior(self):
        im=Image.new("RGB",(1000,200),"white")
        font=ImageFont.truetype("DejaVuSans.ttf",size=64)
        draw=ImageDraw.Draw(im);draw.text((50,50),"شماره ۱۲۳۴۵",fill="black",font=font)
        b=io.BytesIO();im.save(b,format="PNG")
        with patch("app.document_tools.ocr_languages",return_value=["eng"]):
            self.assertEqual(extract(b.getvalue(),"demo.png")["status"],"farsi_language_unavailable")
        if "fas" in ocr_languages():
            actual=extract(b.getvalue(),"demo.png")
            self.assertEqual(actual["mode"],"ocr")
            self.assertEqual(actual["status"],"extracted")
            self.assertTrue(actual["text"].strip())
    def test_api_and_adoption(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,{"NPIP_DB":d+"/test.db","NPIP_OPERATOR_KEY":"simulation-test-operator","NPIP_AUDITOR_KEY":"simulation-test-auditor"}):
            with TestClient(app) as cl:
                def auth(key):return {"Authorization":"Bearer "+cl.post("/api/login",json={"key":key}).json()["token"]}
                op=auth("simulation-test-operator");aud=auth("simulation-test-auditor")
                self.assertEqual(cl.get("/api/simulation/summary").status_code,401)
                m=cl.get("/api/simulation/summary",headers=op).json()
                self.assertEqual(m["manifest"]["case_count"],1500)
                s=cl.get("/api/simulation/cases?source=SETAD&limit=1",headers=op).json()
                self.assertEqual(s["total"],1025)
                cid=s["items"][0]["id"]
                path="/api/simulation/cases/"+cid
                detail=cl.get(path,headers=op).json()
                self.assertNotIn("label_price_signal",str(detail))
                self.assertNotIn("injected_scenario",str(detail))
                self.assertEqual(cl.post(path+"/adopt",headers=aud).status_code,403)
                self.assertEqual(cl.post(path+"/adopt",headers=op).status_code,201)
                self.assertEqual(cl.post(path+"/adopt",headers=op).status_code,409)
                self.assertEqual(cl.post("/api/cases/"+cid+"/screen",headers=op).status_code,200)
                s=cl.get("/api/simulation/cases?source=SATE&limit=1",headers=op).json()["items"][0]["id"]
                self.assertEqual(cl.post("/api/simulation/cases/"+s+"/adopt",headers=op).status_code,409)
                self.assertEqual(cl.get("/api/simulation/cases?limit=101",headers=op).status_code,422)
