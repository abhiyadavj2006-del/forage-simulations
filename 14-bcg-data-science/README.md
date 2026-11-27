# BCG — Data Science

**Status: COMPLETE — 27 November 2026 (13th simulation)**

All six tasks are done. Certificate: [bcg-ds-certificate.pdf](../certificates/bcg-ds-certificate.pdf) ("Data Science Job Simulation, Certificate of Completion, November 27th, 2026"). The certificate names the first five tasks only — Task 6 (Insights and Recommendations) is complete on the platform but is not named on the certificate, the same pattern as the Y Combinator Task 4.

## What was done

- **Task 1 — Background Information** and **Task 2 — Understand the business and frame the problem:** PowerCo, an energy company losing customers (churn). Read-only.
- **Task 3 — Exploratory Data Analysis and Data Cleaning** (`BCG_Data_Science_Task3_EDA.ipynb`, 43 cells, 0 errors, 5 figures): 14,606 clients, 193,002 price rows (Jan–Dec 2015). Churn 9.72% (1,419/14,606). No NaNs or duplicates; `channel_sales` has 3,725 rows (25.5%) with the literal string "MISSING"; zeros stand in for absent values.
- **Task 4 — Feature Engineering** (`BCG_Data_Science_Task4_Feature_Engineering.ipynb`, 42 cells, 0 errors, 8 figures): built Estelle's Dec–Jan off-peak price-difference feature plus four more. Strongest signal: `price_volatility_offpeak` — churn 7.94% (steadiest) → 11.34% (most volatile), +3.4pp. Estelle's energy feature is weak and runs the opposite way; the power feature shows no pattern.
- **Task 5 — Modeling and Evaluation** (`BCG_Data_Science_Task5_Modeling_and_Evaluation.ipynb`, 20 cells, 0 errors, 3 figures): RandomForest (200 trees) on `data_for_predictions.csv`, 80/20 stratified split. Test metrics: accuracy 90.97% (do-nothing baseline 90.28%), precision 85.71%, **recall 8.45%** (24 of 284 churners caught), F1 15.38%, ROC-AUC 0.7004. **Verdict in the notebook: not satisfactory — do not deploy as-is.** Note: the file does not contain my Task 4 features (except Estelle's two Dec–Jan ones), so the model trained on what is in the file only.
- **Task 6 — Insights and Recommendations** (`BCG_Data_Science_Task6_Executive_Summary.pdf`, 1 page, 16:9): executive-summary slide — headline 9.72% churn; price volatility is the strongest signal; the model measures churn but is not ready to act on; next steps named (improve recall first, target retention at high-volatility, high-consumption customers). Built as HTML → PDF mirroring the provided template layout, because the .pptx template could not be edited here.

## Files

- `BCG_Data_Science_Task3_EDA.ipynb`, `BCG_Data_Science_Task4_Feature_Engineering.ipynb`, `BCG_Data_Science_Task5_Modeling_and_Evaluation.ipynb` — the three analysis notebooks (executed, 0 errors).
- `BCG_Data_Science_Task6_Executive_Summary.pdf` — the one-page executive summary slide.
- `build_notebook.py`, `build_notebook_task4.py`, `build_notebook_task5.py` — the scripts used to build the notebooks.

## Honest notes

- The completion quiz has not been taken (it is the participant's own — Forage does not allow AI tools on it).
- The Task 5 model is honest about its weakness: 8.45% recall means it misses most churners. The notebook says so plainly.
- The raw datasets (client/price CSVs) are not included; only the notebooks and the slide are here.
