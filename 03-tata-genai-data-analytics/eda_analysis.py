"""Real EDA for Forage TATA GenAI Powered Data Analytics — Task 1.
Dataset: Delinquency_prediction_dataset.xlsx (Geldium Finance customers).
Every number printed here comes from the actual file; nothing is invented.
"""
import numpy as np
import pandas as pd

XLSX = "Delinquency_prediction_dataset.xlsx"
OUT = "eda_findings.md"

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 50)

df = pd.read_excel(XLSX)
print(f"SHAPE: {df.shape[0]} rows x {df.shape[1]} columns")
print("\nCOLUMNS + DTYPES:")
print(df.dtypes.to_string())

print("\n--- MISSING VALUES ---")
miss = df.isna().sum()
miss_pct = (df.isna().mean() * 100).round(2)
miss_df = pd.DataFrame({"missing": miss, "pct": miss_pct})
print(miss_df[miss_df["missing"] > 0].to_string())
print(f"Total cells missing: {int(miss.sum())} of {df.size} ({miss.sum()/df.size*100:.2f}%)")
print(f"Rows with at least one missing value: {int(df.isna().any(axis=1).sum())}")

print("\n--- DUPLICATES ---")
print(f"Exact duplicate rows: {int(df.duplicated().sum())}")
if "Customer_ID" in df.columns:
    print(f"Duplicate Customer_ID values: {int(df['Customer_ID'].duplicated().sum())}")

TARGET = "Delinquent_Account"
print(f"\n--- TARGET: {TARGET} ---")
print(df[TARGET].value_counts(dropna=False).to_string())
print(df[TARGET].value_counts(normalize=True).round(4).mul(100).to_string() + "  (%)")

num_cols = ["Age", "Income", "Credit_Score", "Credit_Utilization", "Missed_Payments",
            "Loan_Balance", "Debt_to_Income_Ratio", "Account_Tenure"]
num_cols = [c for c in num_cols if c in df.columns]
print("\n--- DESCRIPTIVE STATS (numeric) ---")
print(df[num_cols].describe().round(2).to_string())

print("\n--- PAYMENT HISTORY Month_1..Month_6 (0=On-time, 1=Late, 2=Missed) ---")
month_cols = [c for c in df.columns if c.startswith("Month_")]
for c in month_cols:
    vc = df[c].value_counts(dropna=False).sort_index()
    print(f"{c}: " + ", ".join(f"{k}={v} ({v/len(df)*100:.1f}%)" for k, v in vc.items()))

print("\n--- CATEGORICAL DISTRIBUTIONS ---")
for c in ["Employment_Status", "Credit_Card_Type", "Location"]:
    if c in df.columns:
        print(f"\n{c}:")
        print(df[c].value_counts(dropna=False).to_string())

print("\n--- RANGE / ANOMALY CHECKS ---")
checks = []
if "Credit_Score" in df.columns:
    checks.append(("Credit_Score < 300", int((df["Credit_Score"] < 300).sum())))
    checks.append(("Credit_Score > 850", int((df["Credit_Score"] > 850).sum())))
if "Credit_Utilization" in df.columns:
    checks.append(("Credit_Utilization < 0", int((df["Credit_Utilization"] < 0).sum())))
    checks.append(("Credit_Utilization > 100", int((df["Credit_Utilization"] > 100).sum())))
if "Debt_to_Income_Ratio" in df.columns:
    checks.append(("Debt_to_Income_Ratio < 0", int((df["Debt_to_Income_Ratio"] < 0).sum())))
    checks.append(("Debt_to_Income_Ratio > 100", int((df["Debt_to_Income_Ratio"] > 100).sum())))
if "Age" in df.columns:
    checks.append(("Age < 18", int((df["Age"] < 18).sum())))
    checks.append(("Age > 100", int((df["Age"] > 100).sum())))
if "Income" in df.columns:
    checks.append(("Income <= 0", int((df["Income"] <= 0).sum())))
if "Missed_Payments" in df.columns:
    checks.append(("Missed_Payments < 0", int((df["Missed_Payments"] < 0).sum())))
    checks.append(("Missed_Payments > 12", int((df["Missed_Payments"] > 12).sum())))
for name, n in checks:
    print(f"  {name}: {n}")

print("\n--- CORRELATION WITH DELINQUENCY (Pearson, numeric cols) ---")
corr = df[num_cols + [TARGET]].corr(numeric_only=True)[TARGET].drop(TARGET).sort_values(key=abs, ascending=False)
print(corr.round(3).to_string())

print("\n--- MONTH COLUMNS vs DELINQUENCY (Pearson) ---")
mcorr = df[month_cols + [TARGET]].corr(numeric_only=True)[TARGET].drop(TARGET)
print(mcorr.round(3).to_string())

print("\n--- DELINQUENCY RATE BY GROUP ---")
def rate_by(col, bins=None, labels=None):
    s = df[col]
    if bins is not None:
        s = pd.cut(s, bins=bins, labels=labels, include_lowest=True)
    g = df.groupby(s, observed=True)[TARGET].agg(["mean", "count"])
    g["mean"] = (g["mean"] * 100).round(1)
    print(f"\n{col} -> delinquency rate % (n):")
    print(g.to_string())

rate_by("Missed_Payments")
rate_by("Credit_Score", bins=[0, 579, 669, 739, 799, 850], labels=["<580 Poor", "580-669 Fair", "670-739 Good", "740-799 Very Good", "800-850 Excellent"])
rate_by("Credit_Utilization", bins=[-0.01, 30, 60, 80, 100], labels=["0-30%", "31-60%", "61-80%", "81-100%"])
rate_by("Debt_to_Income_Ratio", bins=[-0.01, 20, 35, 50, 100], labels=["0-20%", "21-35%", "36-50%", "51-100%"])
rate_by("Employment_Status")
rate_by("Credit_Card_Type")
rate_by("Month_6")
rate_by("Month_1")
rate_by("Income", bins=[0, 30000, 60000, 100000, 200000, 10**9], labels=["<=30k", "30-60k", "60-100k", "100-200k", ">200k"])
rate_by("Account_Tenure", bins=[-0.01, 2, 5, 10, 100], labels=["0-2y", "3-5y", "6-10y", ">10y"])

print("\n--- CONSISTENCY CHECKS ---")
if set(month_cols) <= set(df.columns) and "Missed_Payments" in df.columns:
    months_missed = (df[month_cols] == 2).sum(axis=1)
    months_late = (df[month_cols] == 1).sum(axis=1)
    print(f"Mean missed-months (Month_1..6 == 2) per customer: {months_missed.mean():.2f}")
    print(f"Corr(Missed_Payments, count of Month==2): {df['Missed_Payments'].corr(months_missed):.3f}")
    print(f"Customers with Missed_Payments=0 but >=1 missed month: {int(((df['Missed_Payments'] == 0) & (months_missed >= 1)).sum())}")
    print(f"Customers with Missed_Payments>0 but 0 missed months: {int(((df['Missed_Payments'] > 0) & (months_missed == 0)).sum())}")
    print(f"Customers Delinquent=1 but Missed_Payments=0 and 0 missed months: {int(((df[TARGET] == 1) & (df['Missed_Payments'] == 0) & (months_missed == 0)).sum())}")
    print(f"Customers Delinquent=0 but >=3 missed months: {int(((df[TARGET] == 0) & (months_missed >= 3)).sum())}")

print("\n--- INCOME vs MISSINGNESS ---")
if "Income" in df.columns:
    print(f"Income missing: {int(df['Income'].isna().sum())} ({df['Income'].isna().mean()*100:.2f}%)")
    print(f"Delinquency rate, Income missing: {df.loc[df['Income'].isna(), TARGET].mean()*100:.1f}% (n={int(df['Income'].isna().sum())})")
    print(f"Delinquency rate, Income present: {df.loc[df['Income'].notna(), TARGET].mean()*100:.1f}% (n={int(df['Income'].notna().sum())})")
