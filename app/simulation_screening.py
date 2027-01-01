"""Versioned synthetic policy profiles. Not a legal eligibility or award engine."""
from .screening import screen_case

def procurement_case(raw):
    """Convert a SETAD-profile case, never a research call, to the demo workspace."""
    if raw["source_profile"]!="SETAD" or raw.get("synthetic") is not True:
        raise ValueError("Only synthetic SETAD cases can enter procurement workspace")
    case={k:v for k,v in raw.items() if k not in ("offers","split")}
    case["policy_profile"]="SETAD-DEMO-2"
    offers=[]
    for o in raw["offers"]:
        item={k:v for k,v in o.items() if k not in ("documents","label_price_signal","injected_scenario")}
        item["documents"]=[{"id":o["id"]+"-"+d["kind"],"kind":d["kind"],"name":d["kind"]+".simulated",
                             "verified":d["simulated_integrity"],"verification_basis":"synthetic_fixture",
                             "excerpt":"مدرک ساختگی؛ بدون احراز اصالت رسمی","sha256":None}
                           for d in o["documents"] if d["present"]]
        offers.append(item)
    return case,offers

def research_screen(case):
    if case["source_profile"]!="SATE" or case.get("synthetic") is not True:raise ValueError("Synthetic SATE only")
    rows=[]
    for offer in case["offers"]:
        checks=[]
        def check(code,label,status,evidence):
            checks.append({"code":code,"label":label,"status":status,"evidence":str(evidence)})
        for kind in case["required_docs"]:
            doc=next((d for d in offer["documents"] if d["kind"]==kind and d["present"]),None)
            check("DOC_"+kind,kind,"pass" if doc and doc["simulated_integrity"] else "unknown","کنترل آزمایشی مدرک؛ اصالت حقوقی احراز نشده")
        check("DEADLINE","مهلت ارسال","pass" if offer["submitted_at"]<=case["deadline"] else "fail",offer["submitted_at"])
        score=round(.4*offer["method_score"]+.3*offer["team_score"]+.3*offer["deliverable_score"],2)
        check("RESEARCH_SCORE","امتیاز روش، تیم و خروجی (وزن‌های نمونه)","pass" if score>=case["min_technical"] else "fail",f'{score}/{case["min_technical"]}')
        check("RESEARCH_BUDGET","بررسی سقف بودجه نمونه","pass" if offer["amount_irr"]<=case["research_budget_irr"] else "unknown",f'{offer["amount_irr"]}/{case["research_budget_irr"]} IRR')
        check("RESEARCH_DURATION","بررسی مدت پیشنهادی","pass" if offer["duration_days"]<=case["duration_days"] else "unknown",f'{offer["duration_days"]}/{case["duration_days"]} روز')
        status={c["status"] for c in checks}
        outcome="exception" if "unknown" in status else "criteria_not_met" if "fail" in status else "criteria_met"
        rows.append({"offer_id":offer["id"],"outcome":outcome,"checks":checks,"research_score":score,"provisional_rank":None,"requires_review":outcome!="criteria_met","legal_decision":False})
    scores=sorted({r["research_score"] for r in rows if r["outcome"]=="criteria_met"},reverse=True)
    for r in rows:
        if r["outcome"]=="criteria_met":r["provisional_rank"]=scores.index(r["research_score"])+1
    return {"policy_version":"SATE-DEMO-1","ranking_method":"weighted_research_quality_not_price","results":rows,"legal_decision":False,"warning":"ارزیابی شبیه‌سازی‌شده؛ معیارهای رسمی ساتع نیست."}
def screen_simulation(c):
    if c["source_profile"]=="SATE":return research_screen(c)
    case,offers=procurement_case(c)
    return screen_case(case,offers)
