# گزارش اعتبارسنجی v0.3.0 (2027-01-01)

تمام نتایج زیر بر داده ساختگی است. اهداف: بازتولید، کنترل تقسیم، مقایسه baseline و بررسی مسیر نرم‌افزاری؛ نه اثبات عملکرد واقعی.

| داده | ستاد | ساتع | کل |
|---|---:|---:|---:|
| فراخوان | 1025 | 475 | 1500 |
| پیشنهاد | 4995 | 2371 | 7366 |
| پیشنهاد آزمون | 1003 | 475 | 1478 |
| داده واقعی | 0 | 0 | 0 |

Train 900 cases/4427 offers; validation 300/1461; test 300/1478. Group-disjoint organization and supplier IDs and years 2024/2025/2026. Ridge regression on log price/reference ratio; clean offers in train, baseline is published simulated estimate. Logistic regression uses deviations, peer median, tight clustering, count; validation threshold 0.5. Test contains injected abnormal price/cluster signals, **not evidence of misconduct**.

| معیار | ستاد | ساتع | کل |
|---|---:|---:|---:|
| MAPE baseline | 18.743% | 18.754% | 18.747% |
| MAPE model | 14.654% | 14.307% | 14.535% |
| F1 signal | 86.99% | 98.59% | 89.26% |
| Recall signal | 77.44% | 97.22% | 81.00% |
| F1 simple baseline (all) | — | — | 46.29% |

Test confusion: TP 162, FP 1, TN 1277, FN 38; precision 99.39%; accuracy 97.36%. Performance cannot be transferred to real prices or fraud; synthetic label mechanism is easier than real detection. False negatives remain. Price MAPE is on 1278 ordinary offers only. Anomaly flags never reject, disqualify or change rank.

All 7366 offers evaluated by deterministic illustrative rules. SETAD: 1887 criteria met, 1627 criteria not met, 1481 exceptions. SATE: 143 criteria met, 41 criteria not met, 2187 exceptions. High SATE exception rate reflects jointly simulated document, deadline, budget and duration uncertainty, not real workload; no legal decisions. Results: `data/simulation/workflow_metrics.json`.

## Document handling
Persian Tesseract OCR for synthetic PNG/JPEG and first 3 pages of fully scanned PDF, text extractor for TXT/PDF; mixed/long and unavailable OCR cases reported explicitly. Optional detached Ed25519 with a configured demo public key and fixed key ID verifies only byte integrity against test trust; not official identity, Iranian certificate chain, revocation, trusted timestamps or PDF embedded signatures. Metadata stays unverified. OCR smoke validation is not corpus-level accuracy evaluation. For untrusted production files use hardened isolated workers and security review.

## Remaining gates
Authorized source schemas/data; official policy legal verification; data protection and sealed opening; official identity/qualification/signature trust; true adjudicated independent screening and price datasets; evaluation including false negative/positive risk, audit and appeal; pilot in relevant operational environment. No TRL-5 certification.
