"""Versioned, deterministic preliminary screening, independent of legal award authority."""

POLICY_VERSION = "DEMO-2.0"
DOCUMENTS = {"registration": "ثبت شرکت", "guarantee": "تضمین", "technical": "مدارک فنی", "price": "پیشنهاد مالی"}
PROCEDURES = ("public_single", "public_two_stage", "restricted_single", "restricted_two_stage", "auction", "quotation", "direct_award")
def evaluate(case, offer):
    checks = []
    def add(code, label, status, evidence):
        checks.append({"code":code,"label":label,"status":status,"evidence":evidence})
    for kind in case["required_docs"]:
        matches = [d for d in offer["documents"] if d["kind"] == kind]
        if not matches:
            add("DOC_"+kind, DOCUMENTS[kind], "unknown", "مدرک ارائه نشده یا قابل مشاهده نیست")
        elif not any(d["verified"] for d in matches):
            add("DOC_"+kind, DOCUMENTS[kind], "unknown", "مدرک موجود است؛ اصالت آن احراز نشده")
        else:
            add("DOC_"+kind, DOCUMENTS[kind], "pass", "شناسه مدرک تأییدشده: " + next(d["id"] for d in matches if d["verified"]))
    if offer["submitted_at"] > case["deadline"]:
        add("DEADLINE","مهلت دریافت","fail",f'{offer["submitted_at"]} > {case["deadline"]}')
    else: add("DEADLINE","مهلت دریافت","pass",offer["submitted_at"])
    if offer["technical_score"] is None:
        add("TECH","حداقل امتیاز فنی","unknown","امتیاز معتبر در دسترس نیست")
    else:
        add("TECH","حداقل امتیاز فنی","pass" if offer["technical_score"] >= case["min_technical"] else "fail",f'{offer["technical_score"]} / {case["min_technical"]}')
    if offer["amount_irr"] is None:
        add("PRICE","قیمت پیشنهاد","unknown","قیمت موجود نیست")
    elif case["procedure"] == "auction" and offer["amount_irr"] < case["estimate_irr"]:
        add("RESERVE","حداقل قیمت پایه","fail",f'{offer["amount_irr"]} < {case["estimate_irr"]} IRR')
    else: add("PRICE","قیمت پیشنهاد","pass",f'{offer["amount_irr"]} IRR')
    if case.get("policy_profile")=="SETAD-DEMO-2":
        required=case.get("guarantee_required_irr",0)
        if required>0:
            amount=offer.get("guarantee_irr")
            expiry=offer.get("guarantee_expiry")
            add("GUARANTEE_AMOUNT","مبلغ تضمین نمونه","unknown" if amount is None else "pass" if amount>=required else "fail",f"{amount} / {required} IRR")
            # Only the configured demo deadline; do not infer legally applicable validity days.
            add("GUARANTEE_EXPIRY","اعتبار تضمین در مهلت نمونه","unknown" if not expiry else "pass" if expiry>=case["deadline"] else "fail",str(expiry))
        if case.get("opening_at") and case.get("document_deadline") and case.get("published_at"):
            chronological=case["published_at"]<=case["document_deadline"]<=case["deadline"]<=case["opening_at"]
            add("NOTICE_TIMELINE","توالی زمان‌های آگهی نمونه","pass" if chronological else "unknown","انتشار، دریافت اسناد، مهلت پیشنهاد، گشایش")
    statuses = {c["status"] for c in checks}
    outcome = "exception" if "unknown" in statuses else "criteria_not_met" if "fail" in statuses else "criteria_met"
    return {"offer_id":offer["id"],"policy_version":POLICY_VERSION,"outcome":outcome,"checks":checks,
            "legal_decision":False,"requires_review":outcome != "criteria_met"}

def screen_case(case, offers):
    rows = [evaluate(case,o) for o in offers]
    eligible = [(o,r) for o,r in zip(offers,rows) if r["outcome"] == "criteria_met" and case["procedure"] != "direct_award"]
    # Explicit example criterion: lowest price for purchase, highest for auction. Equal prices tie.
    reverse = case["procedure"] == "auction"
    distinct = sorted({o["amount_irr"] for o,r in eligible},reverse=reverse)
    for o,r in eligible:
        r["provisional_rank"] = distinct.index(o["amount_irr"])+1
    for r in rows: r.setdefault("provisional_rank", None)
    return {"policy_version":POLICY_VERSION, "ranking_method":"not_applicable" if case["procedure"] == "direct_award" else "highest_price" if reverse else "lowest_price",
            "results":rows,"legal_decision":False,
            "warning":"صرفاً نتیجه غربالگری مقدماتی تحت قواعد آزمایشی؛ تعیین برنده یا رد حقوقی نیست."}
