"""BA Data Science Task 2 — Predicting customer buying behaviour.
Exploration, modelling (RandomForest + logistic-regression baseline),
evaluation, and single-slide PPTX build from the provided template.
"""
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, confusion_matrix)
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RNG = 42
DF_PATH = "/home/hatch/workspace/forage-ba/customer_booking.csv"
OUT_JSON = "/home/hatch/workspace/forage-ba/task2-metrics.json"

# ---------------------------------------------------------------- load/explore
df = pd.read_csv(DF_PATH, encoding="latin-1")  # file contains non-UTF-8 bytes (e.g. accented city names)
print("shape (rows, cols):", df.shape)
print("columns:", list(df.columns))
print("\ndtypes:\n", df.dtypes)
print("\nmissing values per column:\n", df.isna().sum())
print("\nduplicated rows:", df.duplicated().sum())
print("\ntarget balance (booking_complete):")
print(df["booking_complete"].value_counts(normalize=True).round(4))
print(df["booking_complete"].value_counts())

num_cols = ["num_passengers", "purchase_lead", "length_of_stay",
            "flight_hour", "flight_duration"]
bin_cols = ["wants_extra_baggage", "wants_preferred_seat", "wants_in_flight_meals"]
cat_cols = ["sales_channel", "trip_type", "flight_day", "route", "booking_origin"]
target = "booking_complete"

for c in cat_cols:
    print(f"cardinality {c}: {df[c].nunique()} unique; top: {df[c].value_counts().head(3).to_dict()}")
print("\nnumeric describe:\n", df[num_cols].describe().round(2).to_string())
print("\nbinary value counts:")
for c in bin_cols:
    print(c, df[c].value_counts().to_dict())

# ---------------------------------------------------------------- cleaning
# No duplicated rows expected; drop exact duplicates if any.
n0 = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print(f"\ndropped {n0 - len(df)} duplicate rows")
# Target must be 0/1; drop rows with missing target (none expected).
df = df[df[target].isin([0, 1])].reset_index(drop=True)
print("rows after cleaning:", len(df))

X = df[num_cols + bin_cols + cat_cols]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=RNG)
print("train:", X_train.shape, "test:", X_test.shape)
print("train positive rate:", round(y_train.mean(), 4),
      "test positive rate:", round(y_test.mean(), 4))

# ---------------------------------------------------------------- preprocessing
pre = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")),
                      ("sc", StandardScaler())]), num_cols + bin_cols),
    ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                      ("oh", OneHotEncoder(handle_unknown="ignore",
                                           min_frequency=10))]), cat_cols),
])

def feat_names(pre_fitted):
    oh = pre_fitted.named_transformers_["cat"].named_steps["oh"]
    cat_names = oh.get_feature_names_out(cat_cols)
    return num_cols + bin_cols + list(cat_names)

# ---------------------------------------------------------------- models
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RNG)
scoring = {"acc": "accuracy", "prec": "precision", "rec": "recall",
           "f1": "f1", "auc": "roc_auc"}

lr = Pipeline([("pre", pre),
               ("clf", LogisticRegression(max_iter=2000, random_state=RNG))])
print("\n--- Logistic regression baseline (5-fold CV on train) ---")
lr_cv = cross_validate(lr, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)
for k in scoring:
    print(f"  CV {k}: {lr_cv['test_' + k].mean():.4f} (+/- {lr_cv['test_' + k].std():.4f})")

rf = Pipeline([("pre", pre),
               ("clf", RandomForestClassifier(
                   n_estimators=300, min_samples_leaf=2, n_jobs=-1,
                   random_state=RNG))])
print("\n--- RandomForest (5-fold CV on train) ---")
rf_cv = cross_validate(rf, X_train, y_train, cv=cv, scoring=scoring, n_jobs=-1)
for k in scoring:
    print(f"  CV {k}: {rf_cv['test_' + k].mean():.4f} (+/- {rf_cv['test_' + k].std():.4f})")

# Fit chosen model (RandomForest) on full train set, evaluate on held-out test
rf.fit(X_train, y_train)
y_pred = rf.predict(X_test)
y_proba = rf.predict_proba(X_test)[:, 1]
test_metrics = {
    "accuracy": accuracy_score(y_test, y_pred),
    "precision": precision_score(y_test, y_pred),
    "recall": recall_score(y_test, y_pred),
    "f1": f1_score(y_test, y_pred),
    "roc_auc": roc_auc_score(y_test, y_proba),
}
print("\n--- RandomForest held-out test metrics ---")
for k, v in test_metrics.items():
    print(f"  test {k}: {v:.4f}")
print("confusion matrix [[TN, FP],[FN, TP]]:\n", confusion_matrix(y_test, y_pred))

# Logistic baseline on test, for the comparison table
lr.fit(X_train, y_train)
lr_pred = lr.predict(X_test)
lr_proba = lr.predict_proba(X_test)[:, 1]
lr_test = {
    "accuracy": accuracy_score(y_test, lr_pred),
    "precision": precision_score(y_test, lr_pred),
    "recall": recall_score(y_test, lr_pred),
    "f1": f1_score(y_test, lr_pred),
    "roc_auc": roc_auc_score(y_test, lr_proba),
}
print("\n--- Logistic regression held-out test metrics ---")
for k, v in lr_test.items():
    print(f"  test {k}: {v:.4f}")

# ---------------------------------------------------------------- importances
names = feat_names(rf.named_steps["pre"])
imps = rf.named_steps["clf"].feature_importances_
order = np.argsort(imps)[::-1]
print("\n--- Top 15 feature importances (RandomForest) ---")
top = []
for i in order[:15]:
    top.append({"feature": names[i], "importance": float(imps[i])})
    print(f"  {names[i]:45s} {imps[i]:.4f}")
print("importance sum check:", round(float(imps.sum()), 4))

# Also: aggregate one-hot route importance for narrative
route_imp = sum(imps[i] for i, n in enumerate(names) if n.startswith("route_"))
print("total importance of all route dummies:", round(float(route_imp), 4))

results = {
    "rows_raw": int(n0),
    "rows_clean": int(len(df)),
    "n_features_model": int(len(names)),
    "train_size": int(len(X_train)),
    "test_size": int(len(X_test)),
    "target_positive_rate": float(y.mean()),
    "cv": {m: {k: float(rf_cv["test_" + k].mean()) for k in scoring} for m in ["rf"]},
    "cv_lr": {k: float(lr_cv["test_" + k].mean()) for k in scoring},
    "test_rf": {k: float(v) for k, v in test_metrics.items()},
    "test_lr": {k: float(v) for k, v in lr_test.items()},
    "top_importances": top,
    "route_total_importance": float(route_imp),
}
with open(OUT_JSON, "w") as f:
    json.dump(results, f, indent=2)
print("\nmetrics saved to", OUT_JSON)
