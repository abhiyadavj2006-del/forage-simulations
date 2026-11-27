# British Airways — Data Science

**Completed:** 19 Nov 2026
**Certificate:** [ba-certificate.pdf](../certificates/ba-certificate.pdf)

## What the simulation covered

Predicting whether a customer will complete a flight booking, from 50,000 raw booking records.

- **Task 1** — lounge-eligibility findings (`task1-findings.md`).
- **Task 2** — a RandomForest model, delivered as a single-slide presentation.

## Results (test set, 9,857 rows)

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|-------|----------|-----------|--------|----|---------|
| RandomForest | **85.1%** | 58.3% | **1.4%** | 0.03 | 0.78 |
| Logistic Regression | 85.0% | 50.7% | 7.6% | 0.13 | 0.78 |

49,281 cleaned rows, 532 features. Top features: purchase lead time, booking origin, length of stay, flight hour.

## Files

- `task2-presentation.pptx` — the single-slide Task 2 presentation.
- `task2-analysis.py`, `task2-metrics.json` — the analysis code and the full metrics.
- `task1-findings.md`, `task2-build-notes.md`, `task2-build-slide.py` — findings, build notes, and the slide builder.

The 3.1 MB customer-booking dataset itself is Forage-provided and is not included in this repo.

## Honest note — do not deploy as-is

The model looks accurate (85.1%) but its **recall is only 1.4%**: it misses almost every customer who actually completes a booking. High accuracy here mostly reflects the class imbalance, not a useful model. The presentation recommends **do not deploy as-is** — fix the recall problem (class weights, threshold tuning, better features) before this could be used.

The completion quiz for this simulation was not taken (it is mine to take; Forage prohibits AI tools on it).
