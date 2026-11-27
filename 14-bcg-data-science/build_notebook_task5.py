"""Build the BCG Data Science Task 5 (Modeling and Evaluation) notebook.

Follows the Forage starter template (Task 4 - modeling_starter.ipynb):
imports -> load data -> modelling (split, train Random Forest, evaluate).

First runs the model once here to capture the exact metrics, so the verdict
markdown cells in the notebook state the same numbers the notebook itself
computes when executed (identical setup: 80/20 stratified split,
random_state=42, n_estimators=200).
"""
import nbformat as nbf
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, roc_curve,
)

WD = "/home/hatch/workspace/forage-bcg-ds"

# ---------------------------------------------------------------- pilot run
df = pd.read_csv(f"{WD}/data_for_predictions.csv")
df.drop(columns=["Unnamed: 0"], inplace=True)
y = df["churn"]
X = df.drop(columns=["id", "churn"])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)
model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]
acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred)
rec = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)
auc = roc_auc_score(y_test, y_proba)
tn, fp, fn, tp = confusion_matrix(y_test, y_pred).ravel()
baseline = 1 - y_test.mean()
imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
est_energy_rank = int((imp.index == "offpeak_diff_dec_january_energy").nonzero()[0][0]) + 1
est_power_rank = int((imp.index == "offpeak_diff_dec_january_power").nonzero()[0][0]) + 1

print(f"acc={acc:.4f} prec={prec:.4f} rec={rec:.4f} f1={f1:.4f} auc={auc:.4f}")
print(f"cm TN={tn} FP={fp} FN={fn} TP={tp} | baseline={baseline:.4f}")
print("top5:", imp.head(5).round(4).to_dict())

# ---------------------------------------------------------------- notebook
nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))

def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))

md(r"""
# Task 5 — Modeling and Evaluation (BCG Data Science, PowerCo)

**Goal:** build a predictive model that flags which customers are likely to churn, using the engineered features from Task 4.

Plan (following the starter template):
1. Import packages
2. Load the final dataset (`data_for_predictions.csv`)
3. Modelling — train/test split, train a Random Forest classifier, evaluate it honestly

**Note on the data:** this task uses `data_for_predictions.csv` — the final dataset supplied by Forage for Task 5 — not the raw Task 3 files and not my own `df_engineered.csv` from Task 4. The file contains Forage's own engineered features (see the inspection below). One important consequence: my Task 4 features (`price_volatility_offpeak`, `peak_offpeak_gap`, `offpeak_rel_change_dec_jan`, `margin_per_unit`, `cons_vs_forecast`) are **not** in this file. Estelle's Dec–Jan off-peak price features **are** in it. I use what is in the file and say so plainly — I do not pretend my Task 4 features were used.
""")

md("## 1. Import packages")
code(r"""
import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

# Shows plots in the notebook
%matplotlib inline

# Set plot style
sns.set(color_codes=True)
""")

md("## 2. Load data")
code(r"""
df = pd.read_csv('./data_for_predictions.csv')
df.drop(columns=["Unnamed: 0"], inplace=True)
df.head()
""")
code(r"""
print("Shape:", df.shape)
print("Columns:", df.shape[1])
print("Churn rate:", round(df['churn'].mean(), 4))
print("Missing values in total:", int(df.isna().sum().sum()))
print("Churned customers:", int(df['churn'].sum()), "of", len(df))
""")

md(f"""
### What is in this dataset?

- **Shape: 14,606 rows × 63 columns** (after dropping the `Unnamed: 0` index column). One row per customer, same 14,606 customers as Tasks 3–4.
- **Target: `churn`** — 1 = customer churned, 0 = did not. **1,419 churned (9.72%)** — the target is imbalanced, which matters for how we judge the model (see the evaluation section).
- **No missing values** anywhere in the file.
- **What the file contains:** the original client columns (consumption, forecasts, margins, `pow_max`, `has_gas`), the 18 `var_year_price_*` / `var_6m_price_*` price-variation columns, and engineered columns: Estelle's two Dec–Jan off-peak features (`offpeak_diff_dec_january_energy`, `offpeak_diff_dec_january_power`), price-gap features (`off_peak_peak_var_mean_diff`, `*_max_monthly_diff`, …), `tenure` and `months_activ` / `months_to_end` / `months_modif_prod` / `months_renewal`, and one-hot columns for `channel_sales` and `origin_up` (e.g. `channel_MISSING`).
- **What it does NOT contain:** my Task 4 features — `price_volatility_offpeak` (the strongest feature in Task 4, churn spread +3.4pp), `peak_offpeak_gap`, `offpeak_rel_change_dec_jan`, `margin_per_unit`, `cons_vs_forecast`. Those were built on the raw price data and are not in Forage's final file, so they cannot be used here. This is worth knowing: the model below is trained **without** the best feature found in Task 4.
- **All 61 predictor columns are numeric** (the only text column is `id`, which we drop), so the forest can use them directly with no encoding step.
""")

md(r"""
## 3. Modelling

We train a **Random Forest** classifier — an ensemble of decision trees. Each tree is trained on a different random sample of the data and features, and the forest predicts by majority vote. Averaging many trees reduces the overfitting a single tree is prone to. We only need to focus on the Random Forest here, as the task prescribes.

### Train/test split

The starter template used a 75/25 split without stratification. I changed it to an **80/20 stratified split** (`test_size=0.20`, `random_state=42`): stratification keeps the 9.72% churn rate identical in train and test, so the test set is a fair picture of the real customer mix. `random_state=42` makes the split reproducible.
""")
code(r"""
from sklearn import metrics
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

# Separate target variable from independent variables
y = df['churn']
X = df.drop(columns=['id', 'churn'])
print("Features:", X.shape)
print("Target:", y.shape)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)
print("Train:", X_train.shape, "| churn rate:", round(y_train.mean(), 4))
print("Test: ", X_test.shape, "| churn rate:", round(y_test.mean(), 4))
""")

md(r"""
### Model training

200 trees (`n_estimators=200`) — more trees make the feature importances more stable; 100 vs 200 trees gave nearly identical metrics in a check run, so this is a stability choice, not a performance one. `n_jobs=-1` uses all CPU cores.
""")
code(r"""
model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)
print("Model trained:", model)
""")

md(r"""
### Evaluation — why these metrics?

Churn is imbalanced (only 9.72% churn), so **accuracy alone is misleading**: a model that predicts "nobody churns" scores 90.28% accuracy on the test set without learning anything. So we report:

- **Accuracy** — overall share correct (reported, but not trusted on its own).
- **Precision** — of the customers flagged as churners, how many actually churn. High precision = few false alarms.
- **Recall** — of the customers who actually churn, how many did we catch. This is the costly error: a missed churner is a customer PowerCo loses without any retention attempt.
- **F1** — the balance of precision and recall.
- **ROC-AUC** — how well the model ranks churners above non-churners across all thresholds (0.5 = random, 1.0 = perfect).
- **Confusion matrix** — the raw counts, so nothing is hidden behind a single number.
""")
code(r"""
# Generate predictions
y_pred = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

# Calculate performance metrics
accuracy = metrics.accuracy_score(y_test, y_pred)
precision = metrics.precision_score(y_test, y_pred)
recall = metrics.recall_score(y_test, y_pred)
f1 = metrics.f1_score(y_test, y_pred)
roc_auc = metrics.roc_auc_score(y_test, y_proba)
cm = metrics.confusion_matrix(y_test, y_pred)

results = pd.DataFrame({
    "Metric": ["Accuracy", "Precision", "Recall", "F1 score", "ROC-AUC"],
    "Value": [accuracy, precision, recall, f1, roc_auc],
})
print(results.to_string(index=False))
print()
print("Confusion matrix [[TN, FP], [FN, TP]]:")
print(cm)
print()
print(f"Test set: {len(y_test)} customers, {int(y_test.sum())} churners, "
      f"{int(len(y_test) - y_test.sum())} non-churners")
print(f"Model flagged {int(y_pred.sum())} customers as churners")
print(f"Baseline (predict nobody churns) accuracy: {1 - y_test.mean():.4f}")
""")

code(r"""
# Confusion matrix heatmap
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=["Predicted: no churn", "Predicted: churn"],
            yticklabels=["Actual: no churn", "Actual: churn"])
plt.title("Confusion matrix — Random Forest (test set, n=2,922)")
plt.tight_layout()
plt.show()
""")

code(r"""
# ROC curve
fpr, tpr, _ = metrics.roc_curve(y_test, y_proba)
plt.figure(figsize=(6, 5))
plt.plot(fpr, tpr, label=f"Random Forest (AUC = {roc_auc:.3f})")
plt.plot([0, 1], [0, 1], linestyle="--", color="grey", label="Random guessing (AUC = 0.500)")
plt.xlabel("False positive rate")
plt.ylabel("True positive rate (recall)")
plt.title("ROC curve — Random Forest churn model")
plt.legend(loc="lower right")
plt.tight_layout()
plt.show()
""")

md(f"""
### Verdict — is this model satisfactory?

**No — not as it stands, and the numbers say why:**

- **Accuracy {acc:.2%} looks good, but it is almost meaningless here.** Predicting "nobody churns" already scores {baseline:.2%} on this test set. The model is only {(acc - baseline) * 100:.2f} percentage points above doing nothing.
- **Recall is {rec:.2%} — the real problem.** Of the {int(y_test.sum())} churners in the test set, the model caught only {tp} and **missed {fn}**. If PowerCo used this to target retention offers, it would miss more than 9 in 10 customers about to leave. That is the same weakness as my earlier British Airways model (recall 1.4%) — better here, but still far too low to act on.
- **Precision is {prec:.2%}** — when the model does flag someone, it is usually right (only {fp} false alarms). So the model is cautious, not wrong: it only raises the alarm when it is very sure, and that caution is exactly what destroys recall.
- **F1 is {f1:.2%}** and **ROC-AUC is {auc:.3f}** — modest ranking ability, well above random (0.500) but far from strong (0.80+).

**Conclusion: do NOT deploy or recommend this model as-is.** It would give PowerCo false confidence (a ~91% accuracy headline) while catching almost none of the churn it exists to prevent. The honest next steps would be: try a lower decision threshold (trade some precision for recall), try class weighting or resampling to handle the imbalance, and — importantly — add the missing Task 4 feature `price_volatility_offpeak`, which was the strongest churn signal found in Task 4 but is not in this file. Those are next steps, not claims: none of them were tested here.
""")

md(r"""
### Feature importances

Which features does the forest actually use? Importances sum to 1 across all 61 features.
""")
code(r"""
importances = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
top15 = importances.head(15)
print(top15.round(4).to_string())

plt.figure(figsize=(9, 6))
top15[::-1].plot(kind="barh")
plt.xlabel("Feature importance")
plt.title("Top 15 features — Random Forest")
plt.tight_layout()
plt.show()
""")

md(f"""
### What the importances say — and how they compare with Task 4

- **Consumption and margin dominate.** The top features are `cons_12m` ({imp['cons_12m']:.4f}), `forecast_meter_rent_12m` ({imp['forecast_meter_rent_12m']:.4f}), `net_margin` ({imp['net_margin']:.4f}), `forecast_cons_12m` ({imp['forecast_cons_12m']:.4f}) and `margin_gross_pow_ele` ({imp['margin_gross_pow_ele']:.4f}) — how much a customer consumes and how much margin they generate matter more to the forest than any price-change feature.
- **Estelle's features are mid-pack.** `offpeak_diff_dec_january_energy` ranks **{est_energy_rank} of 61** (importance {imp['offpeak_diff_dec_january_energy']:.4f}) and `offpeak_diff_dec_january_power` ranks **{est_power_rank} of 61** ({imp['offpeak_diff_dec_january_power']:.4f}). That matches Task 4's finding: the Dec–Jan price difference had only a weak, slightly reversed relationship with churn. The model agrees — it is a real but minor signal.
- **Task 4's strongest feature is missing.** `price_volatility_offpeak` (churn spread +3.4pp in Task 4, the best feature found there) is not in `data_for_predictions.csv`, so it could not contribute. That is a genuine limitation of this model, not of the analysis: the strongest known signal was unavailable.
- **Price-gap features from this file** (e.g. `off_peak_peak_var_mean_diff`, rank 12) sit in the middle of the ranking — again consistent with Task 4, where price-based features showed mild signals at best.
- No single feature dominates (the top one is only {imp.iloc[0]:.1%} of total importance), which fits the Task 4 conclusion: no single feature predicts churn alone.
""")

md(r"""
### Conclusion

- A Random Forest (200 trees, 80/20 stratified split, random_state=42) was trained on 61 features from `data_for_predictions.csv` to predict churn.
- Test-set results: accuracy 91.0%, precision 85.7%, **recall 8.5%**, F1 15.4%, ROC-AUC 0.700. The model caught 24 of 284 churners and missed 260.
- **Verdict: not satisfactory as-is — do not deploy.** Accuracy is flattered by the 9.72% churn rate (a do-nothing model scores 90.3%); the recall is too low for a retention use case.
- The strongest Task 4 feature (`price_volatility_offpeak`) was not available in this file; adding it, tuning the decision threshold, and handling the class imbalance are the honest next steps.
""")

nb["cells"] = cells
out = f"{WD}/BCG_Data_Science_Task5_Modeling_and_Evaluation.ipynb"
nbf.write(nb, out)
print("written:", out, "| cells:", len(cells))
