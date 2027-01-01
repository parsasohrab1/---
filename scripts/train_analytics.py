"""Train actual deterministic regressors and a logistic classifier. Strict synthetic holdouts."""
import json,math,statistics
from pathlib import Path
from app.simulation import population, DATA
from app.analytics import price_features,price_prediction,signals,anomaly_score,sigmoid,dot
DEST=DATA.parent
VERSION="NAPAS-SIM-RIDGE-LOGISTIC-v1"

def ridge(x,y,alpha=.2):
    n=len(x[0]);a=[[sum(row[i]*row[j] for row in x)+(alpha if i==j and i!=0 else 0) for j in range(n)] for i in range(n)]
    b=[sum(row[i]*v for row,v in zip(x,y)) for i in range(n)]
    aug=[r+[v] for r,v in zip(a,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda j:abs(aug[j][i]));aug[i],aug[p]=aug[p],aug[i]
        if abs(aug[i][i])<1e-12:raise ValueError("singular")
        d=aug[i][i];aug[i]=[v/d for v in aug[i]]
        for j in range(n):
            if j==i:continue
            d=aug[j][i];aug[j]=[a-d*b for a,b in zip(aug[j],aug[i])]
    return [round(r[-1],10) for r in aug]

def classification(labels,scores,threshold):
    tp=fp=tn=fn=0
    for l,s in zip(labels,scores):
        pred=s>=threshold
        tp+=bool(l and pred);fp+=bool(not l and pred);tn+=bool(not l and not pred);fn+=bool(l and not pred)
    p=tp/(tp+fp) if tp+fp else 0;r=tp/(tp+fn) if tp+fn else 0
    return {"tp":tp,"fp":fp,"tn":tn,"fn":fn,"precision":round(p,4),"recall":round(r,4),"f1":round(2*p*r/(p+r),4) if p+r else 0,
            "accuracy":round((tp+tn)/max(1,len(labels)),4)}

def fit():
    cases=population()
    split={s:[c for c in cases if c["split"]==s] for s in ("train","validation","test")}
    for field in ("organization_id",):
        ids=[{c[field] for c in split[s]} for s in split]
        assert not any(ids[i]&ids[j] for i in range(3) for j in range(i+1,3))
    ids=[{o["supplier_id"] for c in split[s] for o in c["offers"]} for s in split]
    assert not any(ids[i]&ids[j] for i in range(3) for j in range(i+1,3))
    model={"version":VERSION,"synthetic_only":True,"price_models":{}}
    for source in ("SETAD","SATE"):
        pairs=[(c,o) for c in split["train"] if c["source_profile"]==source for o in c["offers"] if not o["label_price_signal"]]
        model["price_models"][source]=ridge([price_features(c) for c,o in pairs],[math.log(o["amount_irr"]/c["estimate_irr"]) for c,o in pairs])
    # The price model is trained only on training cases. Logistic uses training signals only.
    X=[];Y=[]
    for c in split["train"]:
        pred=price_prediction(c,model)
        for o in c["offers"]:X.append(signals(c,o,pred));Y.append(float(o["label_price_signal"]))
    means=[statistics.mean(col) for col in zip(*X)];scales=[max(1e-8,statistics.pstdev(col)) for col in zip(*X)]
    X=[[1.]+[(v-m)/s for v,m,s in zip(row,means,scales)] for row in X]
    weights=[0.]*len(X[0])
    # Deterministic regularized batch gradient descent.
    for _ in range(350):
        grad=[0.]*len(weights)
        for row,y in zip(X,Y):
            err=sigmoid(dot(weights,row))-y
            for j,v in enumerate(row):grad[j]+=err*v
        weights=[w-.25*(g/len(Y)+(.003*w if j else 0)) for j,(w,g) in enumerate(zip(weights,grad))]
    model["anomaly"]={"means":[round(v,12) for v in means],"scales":[round(v,12) for v in scales],
                      "intercept":round(weights[0],10),"coef":[round(v,10) for v in weights[1:]],"threshold":.5}
    vpairs=[(c,o) for c in split["validation"] for o in c["offers"]]
    vy=[o["label_price_signal"] for c,o in vpairs];vs=[anomaly_score(c,o,model) for c,o in vpairs]
    # Threshold selected on validation, not test.
    threshold=max([i/100 for i in range(15,86,5)],key=lambda t:(classification(vy,vs,t)["f1"],t))
    model["anomaly"]["threshold"]=threshold
    results={"model":VERSION,"synthetic_only":True,"independent_real_validation":False,"split_counts":{k:{"cases":len(v),"offers":sum(len(c["offers"]) for c in v)} for k,v in split.items()},
             "price":{},"signal":{},"validation_threshold":threshold,"real_world_calibration":False}
    for source in ("SETAD","SATE","ALL"):
        pairs=[(c,o) for c in split["test"] if source=="ALL" or c["source_profile"]==source for o in c["offers"]]
        clean=[(c,o) for c,o in pairs if not o["label_price_signal"]]
        actual=[o["amount_irr"] for c,o in clean];pred=[price_prediction(c,model) for c,o in clean];baseline=[c["estimate_irr"] for c,o in clean]
        def error(p):
            return {"mae_irr":round(statistics.mean(abs(a-b) for a,b in zip(actual,p))),"mape_pct":round(statistics.mean(abs(a-b)/a*100 for a,b in zip(actual,p)),3)}
        results["price"][source]={"test_clean_offers":len(clean),"ridge":error(pred),"reference_baseline":error(baseline)}
        labels=[o["label_price_signal"] for c,o in pairs];scores=[anomaly_score(c,o,model) for c,o in pairs]
        results["signal"][source]={"test_offers":len(pairs),"model":classification(labels,scores,threshold),
                                  "simple_baseline":classification(labels,[abs(math.log(o["amount_irr"]/c["estimate_irr"])) for c,o in pairs],.35)}
    results["warnings"]=["All rows and scenario labels are generated; not actual market prices or actual collusion.","No use for legal exclusion, qualification, or award.","Train/validation/test use disjoint time and synthetic organization/supplier groups. Threshold selected on validation."]
    for name,data in (("model.json",model),("metrics.json",results)):
        (DEST/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(results,ensure_ascii=False,indent=2))
if __name__=="__main__":fit()
