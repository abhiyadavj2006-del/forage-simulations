# Task 3 Business Report — Build Notes

**Deliverable:** `business-report.pdf` — exactly 2 pages, A4, built with reportlab
(`build_business_report.py`). For Geldium Finance's Head of Collections.
Verified with PyMuPDF (`pages: 2`) and `pdftotext` (all figures checked against
the grounding files; no textbook example figures used).

## Section 1 — Summary of Predictive Insights
- Dataset framing: 500 customers, 80 delinquent (16.0%) — `eda_findings.md`.
- Honest headline: no variable strongly predicts delinquency; strongest
  correlation 0.045 (max |r|) — `eda_findings.md`.
- Model results: logistic regression AUC 0.446, decision tree 0.496, random
  forest 0.423; coin toss = 0.50 — `model_comparison.md`.
- Table (delinquency by group): DTI 36–50% 18.5% vs 9.8% at 0–20%; utilisation
  61–80% 18.1% vs 12.0% at 0–30%; Unemployed 19.4% vs 11.5% retired; Business
  cards 21.3% — all `eda_findings.md`.
- Top 3 Risk Factors (3 bullets): DTI 36–50%, utilisation 61–80%,
  unemployment — same source.
- Caution note: credit-score 800–850 band highest delinquency (23.3%);
  missed payments barely relate to delinquency — `eda_findings.md`.
  (Flagged as data-quality warning, not an action item.)

## Section 2 — Recommendation Framework
- ONE SMART recommendation (boxed): six-week, human-reviewed pilot on the
  highest-risk segment (DTI 36–50% and/or utilisation 61–80%), risk score used
  only to order the contact list; success = change in 30+ day delinquency in
  the pilot group vs a matched control group. No promised reduction — the
  pilot measures whether early human contact changes outcomes.
- Explanation: rollout gated on AUC ≥ 0.65 and recall ≥ 0.60 on cleaned data
  — the gate from `model_comparison.md` / Task 2 plan.

## Section 3 — Ethical and Responsible AI Considerations
- Plain-language model explainer: the model only ranks customers by risk; it
  does not know why someone missed a payment; a person reviews every
  suggestion; no automatic consequences.
- Risk 1 — Treating circumstances as behaviour: employment status (Unemployed
  19.4%) and card type (Business 21.3%) proxy socioeconomic status.
  Mitigation: never trigger on these alone; monitor intervention rates across
  segments; human review on every case; exclude protected characteristics.
- Risk 2 — Decisions built on faulty labels: Month_1–6 stored as text labels
  not numeric codes; Missed_Payments vs 6-month history r = 0.007; 6 label
  variants for employment; Income missing 7.8% — all `eda_findings.md`.
  Mitigation: fix/verify labels and missing values before wider rollout;
  re-test on cleaned data, keep the AUC ≥ 0.65 / recall ≥ 0.60 gate; hand-audit
  a sample of predictions.
- "What happens next" (3 steps) and a sources footer citing both analyses.

## Numbers NOT used
- No textbook example figures: no "3.4 times more likely", no "3x more
  likely", no "reduce delinquency by 12%". Where an outcome is unknown
  (e.g. the pilot's effect), the report says what will be measured instead.
