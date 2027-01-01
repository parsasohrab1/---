"""Price benchmark and anomaly-signal inference; synthetic-only, no fraud/award decisions."""
import json, math, statistics
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
MODEL=ROOT/"data/simulation/model.json"
CATS=("equipment","construction","services","it","assets","research","technology")
PROCS=("public_single","public_two_stage","restricted_single","restricted_two_stage","auction","quotation","direct_award","research_call")
def price_features(case):
    return [1.0,math.log(case["estimate_irr"])/25,case["complexity"]/5,math.log1p(case["quantity"])/4,case["duration_days"]/720]+[float(case["category"]==x) for x in CATS]+[float(case["procedure"]==x) for x in PROCS]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def price_prediction(case,model):
    coefficients=model["price_models"][case["source_profile"]]
    return max(1,round(case["estimate_irr"]*math.exp(dot(coefficients,price_features(case)))))
def signals(case,offer,prediction):
    amounts=[o["amount_irr"] for o in case["offers"] if o.get("amount_irr") and o["amount_irr"]>0]
    median=statistics.median(amounts)
    amount=offer["amount_irr"]
    spread=(max(amounts)-min(amounts))/median if len(amounts)>1 else 0
    tight=len(amounts)>=3 and spread<.025
    # Compare all bids only after artificial opening, not before.
    return [abs(math.log(amount/prediction)),abs(math.log(amount/median)),float(tight),math.log1p(len(amounts)),abs(math.log(amount/case["estimate_irr"]))]
def sigmoid(x):return 1/(1+math.exp(-max(-40,min(40,x))))
def anomaly_score(case,offer,model,prediction=None):
    pred=prediction or price_prediction(case,model)
    fs=signals(case,offer,pred)
    spec=model["anomaly"]
    standardized=[(v-m)/s for v,m,s in zip(fs,spec["means"],spec["scales"])]
    return sigmoid(spec["intercept"]+dot(spec["coef"],standardized))
@lru_cache(maxsize=1)
def load_model():return json.loads(MODEL.read_text(encoding="utf-8"))
def analyze_simulation(case,model=None):
    if case.get("synthetic") is not True:raise ValueError("Simulation-only model")
    model=model or load_model()
    pred=price_prediction(case,model)
    values=[o["amount_irr"] for o in case["offers"]]
    med=statistics.median(values)
    spread=(max(values)-min(values))/med if len(values)>1 else None
    results=[]
    for offer in case["offers"]:
        score=anomaly_score(case,offer,model,pred)
        flags=[]
        if score>=model["anomaly"]["threshold"]:flags.append("PRICE_SIGNAL")
        if len(values)>=3 and spread<.025: flags.append("TIGHT_PRICE_CLUSTER")
        if abs(math.log(offer["amount_irr"]/pred))>.35:flags.append("DEVIATION_FROM_SYNTHETIC_BENCHMARK")
        results.append({"offer_id":offer["id"],"benchmark_irr":pred,"relative_deviation_pct":round((offer["amount_irr"]/pred-1)*100,2),
                        "signal_score":round(score,4),"signal_detected":score>=model["anomaly"]["threshold"],"flags":flags,
                        "decision_impact":"none"})
    return {"model_version":model["version"],"synthetic":True,"market_price_claim":False,"fraud_claim":False,
            "benchmark_irr":pred,"peer_median_irr":round(med),"spread_pct":round(spread*100,2) if spread is not None else None,"results":results}
