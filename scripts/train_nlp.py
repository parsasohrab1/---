"""Reproducible disjoint template-group evaluation; no real accuracy claim."""
import json
from pathlib import Path
from collections import Counter
from app.nlp import train,classify
ROOT=Path(__file__).resolve().parents[1]
templates={
 "registration":[["گواهی ثبت شرکت نمونه شماره {n} در اداره ثبت","آگهی تأسیس شخص حقوقی فرضی با شماره ثبت {n}","شناسه ملی و ثبت شخصیت حقوقی آزمایشی {n}"],["روزنامه رسمی درباره تغییرات شرکت و شماره ثبت {n}","مدرک ثبتی شخصیت حقوقی و شناسه {n}"]],
 "guarantee":[["ضمانت نامه بانکی شرکت در مناقصه شماره {n}","تضمین معتبر شرکت در معامله آزمایشی به مبلغ {n}","وثیقه و ضمانت نامه پیشنهادی شماره {n}"],["گواهی تضمین حسن انجام تعهدات بانکی شماره {n}","تأییدیه صادرکننده ضمانت نامه برای پیشنهاد {n}"]],
 "technical":[["روش اجرایی و مشخصات فنی تجهیزات نمونه {n}","رزومه تیم فنی و برنامه زمان بندی خدمات {n}","شرح توانمندی فنی و نقشه اجرایی آزمایشی {n}"],["گزارش ارزیابی فنی و تخصصی با مشخصات دستگاه {n}","مدارک تجربه اجرایی و شرح روش انجام کار {n}"]],
 "price":[["پیشنهاد مالی و جدول قیمت پیشنهادی ریال {n}","فرم قیمت خرید و مبلغ پیشنهادی آزمایشی {n}","جدول بهای واحد اقلام و جمع کل قیمت {n}"],["پاکت مالی حاوی مبلغ کل ریالی پیشنهاد {n}","ریز قیمت و هزینه پیشنهادی خدمات {n}"]]
}
rows=[]
for label,(train_templates,test_templates) in templates.items():
 for split,ts in [("train",train_templates),("test",test_templates)]:
  for i,t in enumerate(ts):
   for n in (1234,6789,2468):
    rows.append({"label":label,"split":split,"template_group":label+"-"+split+"-"+str(i),"text":t.format(n=n),"synthetic":True})
training=[r for r in rows if r["split"]=="train"]
testing=[r for r in rows if r["split"]=="test"]
assert not {r["template_group"] for r in training}&{r["template_group"] for r in testing}
model=train(training)
confusion={l:{p:0 for p in model["labels"]} for l in model["labels"]}
for r in testing:confusion[r["label"]][classify(r["text"],model)["suggested_type"]]+=1
accuracy=sum(confusion[l][l] for l in model["labels"])/len(testing)
metrics={"model":model["version"],"training_rows":len(training),"test_rows":len(testing),"accuracy_synthetic_holdout":accuracy,"confusion":confusion,"real_world_validation":False,"caveat":"Fictional templates; uncalibrated scores; not evidence of field accuracy."}
for name,data in [("nlp_training.json",rows),("nlp_model.json",model),("nlp_metrics.json",metrics)]:
 (ROOT/"data/synthetic"/name).write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(json.dumps(metrics,ensure_ascii=False))
