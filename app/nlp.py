"""Small explainable character n-gram naive Bayes classifier. Synthetic benchmark only."""
import collections, json, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def normalize(text):
    return re.sub(r"\s+"," ",text.replace("ي","ی").replace("ك","ک").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩","01234567890123456789"))).strip()
def features(text):
    t=" "+normalize(text)[:20000]+" "
    return collections.Counter(t[i:i+n] for n in (2,3,4) for i in range(len(t)-n+1))
def train(rows):
    labels=sorted({r["label"] for r in rows})
    counts={label:collections.Counter() for label in labels}
    docs=collections.Counter()
    for r in rows:
        counts[r["label"]].update(features(r["text"])); docs[r["label"]]+=1
    return {"version":"synthetic-char-nb-v1","vocab_size":len(set().union(*[set(c) for c in counts.values()])),
            "labels":labels,"counts":{k:dict(sorted(v.items())) for k,v in counts.items()},
            "totals":{k:sum(v.values()) for k,v in counts.items()},"docs":dict(docs)}
def classify(text,model):
    if not text.strip():return {"suggested_type":None,"score":None,"model_version":model["version"],"synthetic_training":True}
    f=features(text)
    scores={}
    for label in model["labels"]:
        c=model["counts"][label]
        denom=model["totals"][label]+model["vocab_size"]
        scores[label]=math.log(model["docs"][label]/sum(model["docs"].values()))+sum(n*math.log((c.get(g,0)+1)/denom) for g,n in f.items())
    highest=max(scores,key=scores.get); baseline=scores[highest]
    probs={k:math.exp(v-baseline) for k,v in scores.items()}
    score=probs[highest]/sum(probs.values())
    return {"suggested_type":highest,"score":round(score,4),"model_version":model["version"],"synthetic_training":True}
def suggest(text):
    model=json.loads((ROOT/"data/synthetic/nlp_model.json").read_text(encoding="utf-8"))
    return classify(text,model)
