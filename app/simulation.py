"""Schema-inspired simulation. No portal exports, real suppliers, or operational labels."""
import gzip, hashlib, json, math, random
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data/simulation"/"population.jsonl.gz"
SEED=14051011
CATEGORIES={"equipment":"تجهیزات صنعتی","construction":"عمران و ساختمان","services":"خدمات تخصصی","it":"فناوری اطلاعات","assets":"واگذاری اموال","research":"پژوهش کاربردی","technology":"توسعه فناوری"}
PROCEDURES=("public_single","public_two_stage","restricted_single","restricted_two_stage","auction","quotation","direct_award")
SOURCES={"SETAD":"https://apnp.gov.ir/auction-sale/","SATE":"https://aghigh.ac.ir/news-and-announcements/news-archive/697"}
def utc(dt):return dt.astimezone(timezone.utc).isoformat(timespec="seconds")
def money(n):return max(1,round(n/10000)*10000)
def generate(count=1500,seed=SEED):
    rng=random.Random(seed)
    group_sizes=(int(count*.60),int(count*.20))
    for i in range(count):
        split="train" if i<group_sizes[0] else "validation" if i<sum(group_sizes) else "test"
        group={"train":0,"validation":1,"test":2}[split]
        source="SATE" if rng.random()<.30 else "SETAD"
        proc="research_call" if source=="SATE" else rng.choices(PROCEDURES,weights=[30,20,10,10,12,12,6])[0]
        category=rng.choice(["research","technology"]) if source=="SATE" else ("assets" if proc=="auction" else rng.choice(["equipment","construction","services","it"]))
        dt=datetime(2024+group,1,1,tzinfo=timezone.utc)+timedelta(days=rng.randrange(300),hours=rng.randrange(10))
        deadline=dt+timedelta(days=rng.randint(12,35))
        qty=rng.randint(1,20) if source=="SETAD" else 1
        complexity=rng.randint(1,5)
        duration=rng.randint(30,540) if source=="SETAD" else rng.randint(120,720)
        real_base=({ "equipment":4e9,"construction":8e9,"services":2.5e9,"it":3e9,"assets":5e9,"research":1.9e9,"technology":3.8e9}[category])*(qty**.70)*(1+.16*complexity)*(1+.09*group)*math.exp(rng.gauss(0,.20))
        estimate=money(real_base*math.exp(rng.gauss(0,.17)))
        cid=f"SIM-{source}-{i+1:05}"
        authority=f"SIM-{source}-ORG-{group*40+rng.randrange(1,41):03}"
        minimum=70 if source=="SATE" else rng.choice([60,65,70,75])
        guarantee=money(estimate*rng.choice([.01,.02,.03,.05])) if source=="SETAD" and proc not in ("quotation","direct_award") else 0
        n=rng.randint(3,7) if proc!="direct_award" else 1
        cluster=source=="SETAD" and n>=3 and rng.random()<.09
        cluster_ratio=rng.uniform(.92,1.14)
        required=(["research_proposal","institution_letter","team_cv","methodology","budget_plan"] if source=="SATE" else ["registration","technical","price"]+(["guarantee"] if guarantee else []))
        c={"id":cid,"source_profile":source,"synthetic":True,"generated_from":"public_field_profile_v1","split":split,"organization_id":authority,
           "organization":f"دستگاه فرضی {authority}","title":f"{CATEGORIES[category]} — فراخوان فرضی {i+1}","procedure":proc,
           "category":category,"quantity":qty,"complexity":complexity,"duration_days":duration,
           "published_at":utc(dt),"document_deadline":utc(dt+timedelta(days=5)),"deadline":utc(deadline),
           "opening_at":utc(deadline+timedelta(days=1)) if source=="SETAD" else None,
           "estimate_irr":estimate,"guarantee_required_irr":guarantee,"min_technical":minimum,"required_docs":required,
           "location":"استان فرضی "+str(rng.randint(1,20)),"status":"historical_simulation","offers":[]}
        if source=="SATE": c.update({"research_field":CATEGORIES[category],"deliverables":["گزارش پژوهشی","نمونه آزمایشی"],"research_budget_irr":estimate})
        for j in range(n):
            bid_id=f"{cid}-P-{j+1:02}"
            outlier=rng.random()<.085
            baseline=real_base*(1+(.045*complexity if source=="SATE" else -.015*complexity))*math.exp(rng.gauss(0,.11))
            amount=money(estimate*cluster_ratio*math.exp(rng.gauss(0,.002))) if cluster else money(baseline)
            if outlier:amount=money(amount*rng.choice([rng.uniform(.36,.62),rng.uniform(1.6,2.25)]))
            docs=[{"kind":d,"present":rng.random()>.055,"simulated_integrity":rng.random()>.035} for d in required]
            qual=rng.randint(55,100)
            proposal={"id":bid_id,"supplier_id":f"SIM-{source}-SUP-{group*220+rng.randrange(1,221):04}","supplier":f"متقاضی فرضی {j+1}",
                      "amount_irr":amount,"submitted_at":utc(deadline+timedelta(days=1) if rng.random()<.06 else deadline-timedelta(hours=rng.randint(1,96))),
                      "technical_score":qual,"documents":docs,"guarantee_irr":(guarantee if rng.random()>.11 else money(guarantee*.5)) if guarantee else 0,
                      "guarantee_expiry":utc(deadline+timedelta(days=120 if rng.random()>.07 else -1)) if guarantee else None,
                      "label_price_signal":bool(outlier or cluster),"injected_scenario":"outlier" if outlier else "clustered_prices" if cluster else "ordinary",
                      "synthetic":True}
            if source=="SATE":
                proposal.update({"method_score":rng.randint(55,100),"team_score":rng.randint(55,100),"deliverable_score":rng.randint(55,100),"duration_days":max(30,duration+rng.randint(-60,90))})
            c["offers"].append(proposal)
        yield c
def write_population(path=DATA,count=1500):
    path.parent.mkdir(parents=True,exist_ok=True)
    counts={}
    offers=0
    with path.open("wb") as file, gzip.GzipFile(filename="",fileobj=file,mode="wb",mtime=0,compresslevel=9) as f:
        for case in generate(count):
            f.write((json.dumps(case,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode())
            key=case["source_profile"]+"_"+case["split"]
            d=counts.setdefault(key,{"cases":0,"offers":0});d["cases"]+=1;d["offers"]+=len(case["offers"])
            offers+=len(case["offers"])
    manifest={"dataset":"NAPAS-SIM-2027-v1","synthetic":True,"real_records":0,"seed":SEED,"case_count":count,"offer_count":offers,
              "sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"groups":counts,"source_fields_only":SOURCES,
              "license_note":"Original synthetic data; no actual portal rows, identities, price distributions or private proposals copied.",
              "split_design":"Temporal group 2024/2025/2026 and non-overlapping fictional organization and supplier ID ranges."}
    (path.parent/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return manifest
@lru_cache(maxsize=1)
def population():
    with gzip.open(DATA,"rt",encoding="utf-8") as f:return tuple(json.loads(line) for line in f)
@lru_cache(maxsize=1)
def case_index():return {c["id"]:c for c in population()}
def clean_case(case):
    return {**case,"offers":[{k:v for k,v in o.items() if k not in ("label_price_signal","injected_scenario")} for o in case["offers"]]}
