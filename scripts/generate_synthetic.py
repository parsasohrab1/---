"""Reproducible fictitious fixtures; not real tenders or labels."""
import json, random
from pathlib import Path
r=random.Random(42)
procedures=["public_single","public_two_stage","restricted_single","restricted_two_stage","auction","quotation","direct_award"]
titles=["خرید تجهیزات شبکه","تأمین تجهیزات آزمایشگاهی","خدمات نگهداری ساختمان","بهسازی زیرساخت","فروش تجهیزات مستعمل","استعلام خدمات فنی","خرید خدمات تخصصی"]
cases=[]
for i in range(21):
    index=i%7; cid=f"SYN-C-{i+1:03}"; estimate=r.randint(5,90)*10**9
    c={"id":cid,"title":titles[index]+" — نمونه "+str(i+1),"organization":"دستگاه فرضی "+str(i%5+1),"procedure":procedures[index],"deadline":"2027-01-20T12:00:00+00:00","estimate_irr":estimate,"min_technical":70,"required_docs":["registration","guarantee","technical","price"],"synthetic":True,"offers":[]}
    for j in range(4):
        oid=f"{cid}-B-{j+1}"
        o={"id":oid,"supplier":f"شرکت فرضی {i+1}-{j+1}","submitted_at":"2027-01-19T10:00:00+00:00" if j!=3 else "2027-01-21T10:00:00+00:00","amount_irr": int(estimate*(0.8+0.13*j)),"technical_score":85-j*8,"documents":[]}
        for k in c["required_docs"]:
            if j==2 and k=="guarantee": continue
            o["documents"].append({"id":oid+"-"+k,"kind":k,"name":k+".txt","verified":j!=1 or k!="registration","verification_basis":"synthetic_fixture","sha256":None,"excerpt":"مدرک ساختگی برای آزمایش"})
        c["offers"].append(o)
    cases.append(c)
p=Path(__file__).resolve().parents[1]/"data/synthetic/cases.json"
p.write_text(json.dumps(cases,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
