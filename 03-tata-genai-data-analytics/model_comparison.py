"""Task 2 — Model comparison for Geldium Finance delinquency prediction.

Grounding: Task 1 EDA (eda_findings.md) on Delinquency_prediction_dataset.xlsx
(500 customers x 19 cols, 80 delinquent = 16.0%). No single variable separates
delinquent from non-delinquent customers (max |r| = 0.045), so this comparison
is expected to show weak discrimination — the point is to measure it honestly
and to justify the model choice on interpretability, not on inflated accuracy.

Preprocessing (per Task 1 recommendations):
- Drop the 2 rows missing Credit_Score (0.4%).
- Median-impute Income (7.8% missing) and Loan_Balance (5.8% missing),
  grouped by standardised Employment_Status.
- Standardise Employment_Status label variants: Employed/employed/EMP -> Employed;
  retired -> Retired.
- Month_1..Month_6 text labels ('On-time'/'Late'/'Missed') -> counts of missed
  and late months (0-6 each).
- One-hot encode Employment_Status, Credit_Card_Type, Location.

Models (stratified 5-fold CV, class_weight='balanced' for both because only
16% of customers are delinquent):
- Logistic regression (features standardised) — interpretable, regulated-industry friendly.
- Decision tree, max_depth=4 — interpretable, captures non-linear thresholds.
- Majority-class baseline for reference (predicts "not delinquent" for everyone).
"""
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, auc, confusion_matrix, f1_score,
                             precision_score, recall_score, roc_auc_score,
                             roc_curve)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

DATA = "Delinquency_prediction_dataset.xlsx"
RANDOM_STATE = 42

df = pd.read_excel(DATA)
print(f"Loaded {df.shape[0]} rows x {df.shape[1]} cols")

# --- target (already 0/1 in the file: 80 ones = 16.0% delinquent) --------------
y = df["Delinquent_Account"].astype(int)
print(f"Delinquent: {y.sum()} ({y.mean()*100:.1f}%), non-delinquent: {(1-y).sum()}")

# --- drop rows missing Credit_Score -----------------------------------------
before = len(df)
df = df[df["Credit_Score"].notna()].copy()
y = y.loc[df.index]
print(f"Dropped {before - len(df)} rows missing Credit_Score -> {len(df)} rows")

# --- standardise Employment_Status ------------------------------------------
emp_map = {"Employed": "Employed", "employed": "Employed", "EMP": "Employed",
           "Unemployed": "Unemployed", "retired": "Retired",
           "Self-employed": "Self-employed"}
df["Employment_Status"] = df["Employment_Status"].astype(str).str.strip().map(emp_map)
print("Employment_Status (standardised):", df["Employment_Status"].value_counts().to_dict())

# --- Month_1..Month_6 -> missed / late counts --------------------------------
month_cols = [f"Month_{i}" for i in range(1, 7)]
missed = sum((df[c].astype(str).str.strip().str.lower() == "missed").astype(int) for c in month_cols)
late = sum((df[c].astype(str).str.strip().str.lower() == "late").astype(int) for c in month_cols)
df["n_missed_months"] = missed
df["n_late_months"] = late
print("n_missed_months distribution:", df["n_missed_months"].value_counts().sort_index().to_dict())

# --- median imputation grouped by Employment_Status ---------------------------
for col in ["Income", "Loan_Balance"]:
    df[col] = df[col].fillna(df.groupby("Employment_Status")[col].transform("median"))
print(f"Missing after imputation: Income={df['Income'].isna().sum()}, "
      f"Loan_Balance={df['Loan_Balance'].isna().sum()}")

# --- feature matrix -----------------------------------------------------------
numeric = ["Age", "Income", "Credit_Score", "Credit_Utilization",
           "Missed_Payments", "Loan_Balance", "Debt_to_Income_Ratio",
           "Account_Tenure", "n_missed_months", "n_late_months"]
categorical = ["Employment_Status", "Credit_Card_Type", "Location"]
X = pd.concat([df[numeric], pd.get_dummies(df[categorical], drop_first=False, dtype=int)], axis=1)
print(f"Feature matrix: {X.shape[0]} rows x {X.shape[1]} features")
print("Features:", list(X.columns))

# --- evaluation ---------------------------------------------------------------
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

def evaluate(name, model):
    oof_pred = cross_val_predict(model, X, y, cv=cv)
    oof_proba = cross_val_predict(model, X, y, cv=cv, method="predict_proba")[:, 1]
    cm = confusion_matrix(y, oof_pred)
    metrics = {
        "accuracy": accuracy_score(y, oof_pred),
        "precision": precision_score(y, oof_pred, zero_division=0),
        "recall": recall_score(y, oof_pred, zero_division=0),
        "f1": f1_score(y, oof_pred, zero_division=0),
        "auc": roc_auc_score(y, oof_proba),
    }
    print(f"\n{name}:")
    for k, v in metrics.items():
        print(f"  {k:10s} {v:.3f}")
    print(f"  Confusion matrix (out-of-fold) [[TN, FP],[FN, TP]]:\n{cm}")
    return metrics, oof_proba

models = {
    "Majority-class baseline": DummyClassifier(strategy="most_frequent"),
    "Logistic regression (balanced)": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced",
                                            random_state=RANDOM_STATE)),
    "Decision tree (max_depth=4, balanced)": DecisionTreeClassifier(
        max_depth=4, class_weight="balanced", random_state=RANDOM_STATE),
}
results = {}
for name, model in models.items():
    results[name], _ = evaluate(name, model)

# --- what drives each model ----------------------------------------------------
lr = make_pipeline(StandardScaler(),
                   LogisticRegression(max_iter=1000, class_weight="balanced",
                                      random_state=RANDOM_STATE))
lr.fit(X, y)
coefs = pd.Series(lr[-1].coef_[0], index=X.columns).sort_values(key=abs, ascending=False)
print("\nLogistic regression coefficients (standardised features, |coef| desc):")
print(coefs.round(3).to_string())

tree = DecisionTreeClassifier(max_depth=4, class_weight="balanced", random_state=RANDOM_STATE)
tree.fit(X, y)
imps = pd.Series(tree.feature_importances_, index=X.columns).sort_values(ascending=False)
print("\nDecision tree feature importances (top 10):")
print(imps.head(10).round(3).to_string())

# --- ROC curve points for the report -------------------------------------------
for name in ["Logistic regression (balanced)", "Decision tree (max_depth=4, balanced)"]:
    model = models[name]
    proba = cross_val_predict(model, X, y, cv=cv, method="predict_proba")[:, 1]
    fpr, tpr, _ = roc_curve(y, proba)
    print(f"\n{name} ROC AUC (recomputed): {auc(fpr, tpr):.3f}")

print("\nDone. n =", len(df), "| delinquency rate =", round(y.mean(), 4))
