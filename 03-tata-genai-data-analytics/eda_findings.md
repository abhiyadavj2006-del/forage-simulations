# EDA Findings — TATA GenAI Powered Data Analytics, Task 1 (Geldium Finance)
Dataset: `Delinquency_prediction_dataset.xlsx` — 500 rows x 19 columns. All figures from the actual file (scripts: `eda_analysis.py`, `eda_analysis2.py`).

## Shape & completeness
- 500 customers, 19 columns. 0 exact duplicate rows; 0 duplicate Customer_IDs.
- Missing: Income 39 (7.8%), Loan_Balance 29 (5.8%), Credit_Score 2 (0.4%). Total 70/9,500 cells (0.74%); 64 rows (12.8%) have >=1 missing value. Overlap: Income-only 34, Loan_Balance-only 24, 2+ cols 6, all 3: 0.
- Missingness looks near-random: delinquency rate 17.2% in rows with any missing vs 15.8% in complete rows.

## Target
- Delinquent_Account: 80 Yes (16.0%), 420 No (84.0%) — imbalanced 16/84.

## Descriptive stats (numeric)
- Age: mean 46.3, median 46.5, 18–74. Income: mean $108,380, median $107,658, $15,404–$199,943 (n=461).
- Credit_Score: mean 577.7, median 586, 301–847 (n=498). Credit_Utilization: mean 0.49, 0.05–1.03 (0–1 scale; 4 values >1.00).
- Missed_Payments: mean 2.97, 0–6. Loan_Balance: mean $48,654, $612–$99,620 (n=471).
- Debt_to_Income_Ratio: mean 0.30, 0.10–0.55 (0–1 scale). Account_Tenure: mean 9.7y, 0–19y.

## Payment history (Month_1..Month_6)
- Text labels, not 0/1/2 codes as the guide says. Each month ~1/3 On-time, ~1/3 Late, ~1/3 Missed (Month_6: 32.0% / 34.4% / 33.6%).
- Missed-month count per customer: 0:40, 1:124, 2:177, 3:116, 4:34, 5:8, 6:1.

## Categorical
- Employment_Status has 6 label variants for 4 groups: Employed 82, employed 77, EMP 81 (= 240 employed, 48%), Unemployed 93, retired 87, Self-employed 80.
- Credit_Card_Type: Gold 118, Student 112, Business 108, Standard 86, Platinum 76.
- Location: Los Angeles 107, Phoenix 103, Chicago 103, Houston 95, New York 92.

## Correlations with delinquency (Pearson) — all very weak
- Income +0.045, Account_Tenure -0.040, Credit_Score +0.035, DTI +0.034, Utilization +0.034, Missed_Payments -0.026, Age +0.023, Loan_Balance -0.004. Month codes -0.039..+0.060. n_missed_months -0.001. Corr(Missed_Payments, n_missed_months) = 0.007.

## Delinquency rate by group (headline)
- Missed_Payments: 0:18.2%, 1:18.5%, 2:16.5%, 3:11.5%, 4:14.5%, 5:22.1%, 6:11.5% (flat).
- Credit_Score bands: <580: 14.4%, 580–669: 16.7%, 670–739: 17.5%, 740–799: 13.0%, 800–850: 23.3% (highest — counterintuitive).
- Utilization: 0–30%: 12.0%, 31–60%: 16.4%, 61–80%: 18.1%, 81–100%+: 16.1%.
- DTI: 0–20%: 9.8%, 21–35%: 17.0%, 36–50%: 18.5%, 51%+: 0.0% (n=7).
- Employment (normalised): Unemployed 19.4% (highest), Employed 16.2%, Self-employed 16.2%, retired 11.5% (lowest).
- Card: Business 21.3% (highest), Student 17.9%, Gold 14.4%, Standard 12.8%, Platinum 11.8%.
- Location: Los Angeles 19.6%, Houston 16.8%, Phoenix 16.5%, Chicago 14.6%, New York 12.0%.
- Income: <=30k 11.1%, 30–60k 14.3%, 60–100k 13.7%, 100–200k 18.5%. Tenure: 0–2y 20.8%, 3–5y 12.9%, 6–10y 19.7%, >10y 13.6%.
- Missed months: 0:20.0%, 1:13.7%, 2:17.5%, 3:13.8%, 4:17.6%, 5:25.0% (n=8), 6:0.0% (n=1).

## Means: delinquent vs non-delinquent (barely differ)
- Credit_Score 591.1 vs 575.1 (delinquent HIGHER); Missed_Payments 2.85 vs 2.99 (delinquent LOWER); Income $113,902 vs $107,307; Utilization 0.507 vs 0.489; Loan_Balance $48,358 vs $48,709; Tenure 9.2 vs 9.8y.

## Anomalies / inconsistencies
1. Month_1..6 stored as text labels ('On-time'/'Late'/'Missed'), guide says numeric codes 0/1/2.
2. Credit_Utilization & Debt_to_Income_Ratio stored as 0–1 fractions, guide says 0–100%; 4 utilization values exceed 1.00 (max 1.03).
3. Employment_Status label variants: 'Employed'/'employed'/'EMP' are the same group; 'retired' lowercase.
4. Missed_Payments is essentially unrelated to the 6-month history (r=0.007): 68 customers have Missed_Payments=0 but >=1 missed month; 31 have Missed_Payments>0 but 0 missed months; 135 non-delinquent customers have >=3 missed months; 8 of 80 delinquent customers have 0 missed months.
5. Weakest-signal headline: no feature separates delinquent from non-delinquent customers — delinquency looks near-random against the recorded features; any model will need careful validation and feature engineering.

## Chosen missing-data handling (for the report)
- Income (7.8%): median imputation (grouped by Employment_Status) — too much to drop.
- Loan_Balance (5.8%): median imputation — too much to drop.
- Credit_Score (0.4%, 2 rows): remove the 2 rows — negligible loss.
