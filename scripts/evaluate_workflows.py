"""Evaluate every fictional case. Counts are mechanics, not operational acceptance rates."""
import json
from collections import Counter
from app.simulation import DATA,population
from app.simulation_screening import screen_simulation

def evaluate():
    results={}
    for case in population():
        m=results.setdefault(case["source_profile"],{"cases":0,"offers":0,"outcomes":Counter(),"legal_decisions":0})
        run=screen_simulation(case)
        m["cases"]+=1
        for r in run["results"]:
            m["offers"]+=1
            m["outcomes"][r["outcome"]]+=1
            m["legal_decisions"]+=int(r["legal_decision"])
    report={"synthetic_only":True,"profiles":results,"note":"Deterministic policy mechanics on fabricated inputs; not actual screening accuracy or labor savings."}
    (DATA.parent/"workflow_metrics.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":evaluate()
