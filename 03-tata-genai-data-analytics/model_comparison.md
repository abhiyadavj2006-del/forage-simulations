# Model Comparison — TATA GenAI Powered Data Analytics, Task 2 (Geldium Finance)

Script: `model_comparison.py` (run 16 Nov 2026). Dataset: `Delinquency_prediction_dataset.xlsx`.

## Setup
- **Rows used:** 498 of 500 (2 rows dropped — missing Credit_Score, per Task 1 recommendation).
- **Target:** Delinquent_Account = 1 for 80 customers (**16.1%**), 0 for 418.
- **Features (24):** 10 numeric (Age, Income, Credit_Score, Credit_Utilization,
  Missed_Payments, Loan_Balance, Debt_to_Income_Ratio, Account_Tenure,
  n_missed_months, n_late_months — the last two derived from the Month_1..Month_6
  text labels) + one-hot Employment_Status (4 groups, label variants standardised),
  Credit_Card_Type (5), Location (5).
- **Missing data:** Income and Loan_Balance median-imputed within Employment_Status groups.
- **Validation:** stratified 5-fold cross-validation; all metrics computed on
  **out-of-fold** predictions (honest, not in-sample). Both models use
  `class_weight='balanced'` because only 16% of customers are delinquent.

## Results (out-of-fold)

| Model | Accuracy | Precision | Recall | F1 | AUC-ROC | Confusion matrix [[TN, FP],[FN, TP]] |
|---|---|---|---|---|---|---|
| Majority-class baseline (predict "not delinquent" for everyone) | 0.839 | 0.000 | 0.000 | 0.000 | 0.500 | [[418, 0],[80, 0]] |
| **Logistic regression** (standardised, balanced) | 0.522 | 0.144 | 0.400 | 0.212 | **0.446** | [[228, 190],[48, 32]] |
| **Decision tree** (max_depth=4, balanced) | 0.448 | 0.158 | 0.562 | 0.247 | **0.496** | [[178, 240],[35, 45]] |

## Robustness checks (same 5-fold CV)
- Logistic regression, unweighted: AUC **0.446**, F1 0.000 — class weighting is not the problem.
- Decision tree, unweighted: AUC 0.500, F1 0.040.
- Random forest, 300 trees (flexible "ceiling probe" — if any signal existed, this should find it): AUC **0.423**, F1 0.000; balanced version AUC 0.397.
- Conclusion: **no model, however flexible, beats a coin toss on this data.** The
  recorded features carry essentially no predictive signal for delinquency — exactly
  what Task 1's EDA predicted (max |r| = 0.045 between any feature and delinquency).

## What the models lean on (weak and unstable)
- Logistic regression coefficients (standardised, largest |coef|): Business card
  +0.164, New York −0.159, Income +0.148, Debt_to_Income_Ratio +0.141,
  Credit_Utilization +0.136, n_late_months −0.135. All coefficients are tiny
  (|coef| < 0.17) — no feature dominates.
- Decision tree importances: Credit_Utilization 0.494, Age 0.300, Loan_Balance 0.169 —
  but the tree still scores AUC 0.496, so these splits do not generalise out of fold.

## Recommendation
**Logistic regression** — not because it performs better (it does not: AUC 0.446 vs
tree 0.496, both ≈ chance), but because when discrimination is this weak, the only
defensible model is the most transparent one: auditable coefficients, monotonic and
explainable relationships, cheap to deploy and monitor, and straightforward to justify
to regulators and customers. Use it strictly as a **decision-support triage aid with
human review** — never as an automated decision-maker. The real fix is better data
(richer payment-behaviour history, verified income, external bureau data), not a
more complex model. Any deployment must be gated on the evaluation plan in the model
plan (threshold tuning, fairness checks, drift monitoring, retraining triggers).
