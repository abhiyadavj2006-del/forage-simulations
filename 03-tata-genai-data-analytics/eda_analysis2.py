"""Follow-up EDA pass: fixes scale/label issues found in pass 1.
- Month_1..6 are text labels ('On-time'/'Late'/'Missed'), not 0/1/2 codes.
- Credit_Utilization and Debt_to_Income_Ratio are 0-1 fractions, not 0-100.
"""
import pandas as pd

df = pd.read_excel("Delinquency_prediction_dataset.xlsx")
TARGET = "Delinquent_Account"
month_cols = [c for c in df.columns if c.startswith("Month_")]
MAP = {"On-time": 0, "Late": 1, "Missed": 2}
for c in month_cols:
    df[c + "_n"] = df[c].map(MAP)
num_months = [c + "_n" for c in month_cols]

print("--- MONTH CODES vs DELINQUENCY (Pearson) ---")
print(df[num_months + [TARGET]].corr(numeric_only=True)[TARGET].drop(TARGET).round(3).to_string())

df["n_missed_months"] = (df[num_months] == 2).sum(axis=1)
df["n_late_months"] = (df[num_months] == 1).sum(axis=1)
df["n_ontime_months"] = (df[num_months] == 0).sum(axis=1)
print("\nMissed-month count distribution:")
print(df["n_missed_months"].value_counts().sort_index().to_string())
print("\nDelinquency rate by number of missed months:")
print(df.groupby("n_missed_months")[TARGET].agg(["mean", "count"]).assign(mean=lambda x: (x["mean"] * 100).round(1)).to_string())
print(f"\nCorr(Missed_Payments, n_missed_months): {df['Missed_Payments'].corr(df['n_missed_months']):.3f}")
print(f"Corr(n_missed_months, Delinquent): {df['n_missed_months'].corr(df[TARGET]):.3f}")
print(f"Customers Missed_Payments=0 but >=1 missed month: {int(((df['Missed_Payments'] == 0) & (df['n_missed_months'] >= 1)).sum())}")
print(f"Customers Missed_Payments>0 but 0 missed months: {int(((df['Missed_Payments'] > 0) & (df['n_missed_months'] == 0)).sum())}")
print(f"Delinquent=1 but Missed_Payments=0 and 0 missed months: {int(((df[TARGET] == 1) & (df['Missed_Payments'] == 0) & (df['n_missed_months'] == 0)).sum())}")
print(f"Delinquent=0 but >=3 missed months: {int(((df[TARGET] == 0) & (df['n_missed_months'] >= 3)).sum())}")
print(f"Delinquent=1 and 0 missed months: {int(((df[TARGET] == 1) & (df['n_missed_months'] == 0)).sum())} of {int((df[TARGET] == 1).sum())} delinquent customers")

print("\n--- CREDIT_UTILIZATION (0-1 scale) ---")
print(f"min {df['Credit_Utilization'].min():.2f}  max {df['Credit_Utilization'].max():.2f}  >1.0: {int((df['Credit_Utilization'] > 1.0).sum())}")
print(df.groupby(pd.cut(df["Credit_Utilization"], bins=[-0.01, 0.3, 0.6, 0.8, 1.01], labels=["0-30%", "31-60%", "61-80%", "81-100%+"]), observed=True)[TARGET].agg(["mean", "count"]).assign(mean=lambda x: (x["mean"] * 100).round(1)).to_string())

print("\n--- DEBT_TO_INCOME_RATIO (0-1 scale) ---")
print(f"min {df['Debt_to_Income_Ratio'].min():.2f}  max {df['Debt_to_Income_Ratio'].max():.2f}  >1.0: {int((df['Debt_to_Income_Ratio'] > 1.0).sum())}")
print(df.groupby(pd.cut(df["Debt_to_Income_Ratio"], bins=[-0.01, 0.2, 0.35, 0.5, 1.01], labels=["0-20%", "21-35%", "36-50%", "51%+"]), observed=True)[TARGET].agg(["mean", "count"]).assign(mean=lambda x: (x["mean"] * 100).round(1)).to_string())

print("\n--- EMPLOYMENT_STATUS label variants ---")
print(df["Employment_Status"].value_counts().to_string())
emp = df["Employment_Status"].replace({"EMP": "Employed", "employed": "Employed"})
print("\nAfter normalising EMP/employed -> Employed:")
print(emp.value_counts().to_string())
print(df.groupby(emp)[TARGET].mean().mul(100).round(1).to_string() + "  (delinquency %)")

print("\n--- LOCATION vs DELINQUENCY ---")
print(df.groupby("Location")[TARGET].agg(["mean", "count"]).assign(mean=lambda x: (x["mean"] * 100).round(1)).to_string())

print("\n--- CREDIT_SCORE bands (FICO-style) ---")
print(df.groupby(pd.cut(df["Credit_Score"], bins=[0, 579, 669, 739, 799, 850], labels=["<580 Poor", "580-669 Fair", "670-739 Good", "740-799 Very Good", "800-850 Excellent"]), observed=True)[TARGET].agg(["mean", "count"]).assign(mean=lambda x: (x["mean"] * 100).round(1)).to_string())
print(f"Credit_Score mean delinquent: {df.loc[df[TARGET]==1, 'Credit_Score'].mean():.1f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Credit_Score'].mean():.1f}")
print(f"Missed_Payments mean delinquent: {df.loc[df[TARGET]==1, 'Missed_Payments'].mean():.2f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Missed_Payments'].mean():.2f}")
print(f"Income mean delinquent: {df.loc[df[TARGET]==1, 'Income'].mean():.0f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Income'].mean():.0f}")
print(f"Credit_Utilization mean delinquent: {df.loc[df[TARGET]==1, 'Credit_Utilization'].mean():.3f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Credit_Utilization'].mean():.3f}")
print(f"Loan_Balance mean delinquent: {df.loc[df[TARGET]==1, 'Loan_Balance'].mean():.0f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Loan_Balance'].mean():.0f}")
print(f"Account_Tenure mean delinquent: {df.loc[df[TARGET]==1, 'Account_Tenure'].mean():.2f} vs non-delinquent: {df.loc[df[TARGET]==0, 'Account_Tenure'].mean():.2f}")

print("\n--- MISSINGNESS OVERLAP ---")
print(f"Rows missing Income only: {int((df['Income'].isna() & df['Credit_Score'].notna() & df['Loan_Balance'].notna()).sum())}")
print(f"Rows missing Loan_Balance only: {int((df['Loan_Balance'].isna() & df['Income'].notna() & df['Credit_Score'].notna()).sum())}")
print(f"Rows missing 2+ columns: {int((df[['Income', 'Credit_Score', 'Loan_Balance']].isna().sum(axis=1) >= 2).sum())}")
print(f"Rows missing all 3: {int((df[['Income', 'Credit_Score', 'Loan_Balance']].isna().all(axis=1)).sum())}")
print(f"Delinquency rate, any missing: {df.loc[df[['Income', 'Credit_Score', 'Loan_Balance']].isna().any(axis=1), TARGET].mean()*100:.1f}% vs complete rows: {df.loc[~df[['Income', 'Credit_Score', 'Loan_Balance']].isna().any(axis=1), TARGET].mean()*100:.1f}%")
