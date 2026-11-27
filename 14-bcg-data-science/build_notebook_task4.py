"""Build BCG Data Science Task 4 (Feature Engineering) notebook with nbformat.
Then: jupyter nbconvert --to notebook --execute --inplace BCG_Data_Science_Task4_Feature_Engineering.ipynb
Run from ~/workspace/forage-bcg-ds/ with the Task 3 venv.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12.0"},
}
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


md("""
# Feature Engineering — BCG Data Science (Task 4)

**Goal:** create new columns (features) from the PowerCo data that help predict whether a
customer will churn, and test whether each new feature actually relates to churn.

**Estelle's hypothesis (from the task):** *"the difference between off-peak prices in
December and January the preceding year could be a significant feature when predicting
churn"* — a customer's price change over time may push them to leave.

**Data used:** `clean_data_after_eda.csv` — Estelle's further-cleaned data (the file the
task says to use, **not** the raw Task 3 files), plus `price_data.csv` for the monthly
prices. Churn means a customer leaving / switching providers over the next 3 months.

**Baseline to beat:** overall churn is **9.72%** (1,419 of 14,606 customers). A useful
feature should separate customers into groups whose churn rates differ clearly from 9.72%.

**Plan:**
1. Load the clean data and check it
2. Build Estelle's suggested feature (December − January off-peak price)
3. Build my own additional features and test each one against churn
4. Summarise which features are worth carrying into Task 5 (modelling)
""")

md("""
---
## 1. Import packages
""")

code("""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
%matplotlib inline
""")

md("""
---
## 2. Load data

The task says to use `clean_data_after_eda.csv`. I also load `price_data.csv` because
Estelle's feature (and my price-based features) need the monthly prices per customer.
""")

code("""
df = pd.read_csv('./clean_data_after_eda.csv')
df["date_activ"] = pd.to_datetime(df["date_activ"], format='%Y-%m-%d')
df["date_end"] = pd.to_datetime(df["date_end"], format='%Y-%m-%d')
df["date_modif_prod"] = pd.to_datetime(df["date_modif_prod"], format='%Y-%m-%d')
df["date_renewal"] = pd.to_datetime(df["date_renewal"], format='%Y-%m-%d')
print("Clean data shape:", df.shape)
print("Churn rate: %.2f%% (%d of %d customers)" % (100 * df["churn"].mean(), df["churn"].sum(), len(df)))
print("Missing values in the clean data:", int(df.isna().sum().sum()))
df.head(3)
""")

md("""
**What the clean data looks like (checked against the Data Description PDF):**
- 14,606 rows × 44 columns, no missing values, churn is a 0/1 column (9.72% churned).
- The PDF defines the original client and price columns (dates, consumption, forecasts,
  margins, prices). Two things it does **not** define: the `var_year_price_*` and
  `var_6m_price_*` columns that already exist in this clean file, so I do not assume
  what they mean — my new features below are computed fresh from `price_data.csv`
  instead of re-using unexplained columns.
- From Task 3 I already know: `channel_sales` holds the literal string `"MISSING"` for
  25.5% of rows (a missing-value marker stored as text), and the date columns load as
  text, so I parse them above.
""")

code("""
price_df = pd.read_csv('price_data.csv')
price_df["price_date"] = pd.to_datetime(price_df["price_date"], format='%Y-%m-%d')
# The file is NOT sorted by customer and date, so sort first: the starter code below
# takes the first/last row per customer, which only means January/December if sorted.
price_df = price_df.sort_values(["id", "price_date"]).reset_index(drop=True)
print("Price data shape:", price_df.shape)
print("Date range:", price_df["price_date"].min().date(), "->", price_df["price_date"].max().date())
print("Customers in price data:", price_df["id"].nunique())
print("Months per customer: min", price_df.groupby("id").size().min(),
      "| max", price_df.groupby("id").size().max(),
      "| customers with all 12 months:", (price_df.groupby("id").size() == 12).sum())
price_df.head()
""")

code("""
# Context: how did the average off-peak price move during 2015?
monthly_mean = price_df.groupby(price_df["price_date"].dt.to_period("M"))["price_off_peak_var"].mean()
monthly_mean.index = monthly_mean.index.to_timestamp()
print(monthly_mean.round(4))
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(monthly_mean.index, monthly_mean.values, marker="o")
ax.set_title("Average off-peak variable price by month, 2015")
ax.set_ylabel("Price (off-peak, variable)")
ax.set_xlabel("Month")
plt.tight_layout()
plt.show()
""")

md("""
The average off-peak price is almost flat across 2015 (about 0.138–0.144), with a small
step down in August. So at the **average** level the December − January change is tiny —
but individual customers may still have moved a lot, which is exactly what Estelle's
feature is meant to capture.
""")

md("""
---
## 3. Feature engineering — Estelle's hypothesis

**Hypothesis:** the difference between a customer's off-peak price in December and in
January the preceding year could predict churn. If a customer's price went up a lot over
the year, they may be more likely to leave; if it fell, they may stay.

Below is the code from the starter notebook (with one fix: the data is sorted by
customer and date first, so "first" really is January and "last" really is December).
""")

code("""
# Group off-peak prices by companies and month
monthly_price_by_id = price_df.groupby(['id', 'price_date']).agg({'price_off_peak_var': 'mean', 'price_off_peak_fix': 'mean'}).reset_index()

# Get january and december prices
jan_prices = monthly_price_by_id.groupby('id').first().reset_index()
dec_prices = monthly_price_by_id.groupby('id').last().reset_index()
print("First month in the grouped data:", jan_prices["price_date"].min().date())
print("Last month in the grouped data:", dec_prices["price_date"].max().date())
print("Customers with a January row:", jan_prices["price_date"].eq("2015-01-01").sum(),
      "| with a December row:", dec_prices["price_date"].eq("2015-12-01").sum())

# Calculate the difference
diff = pd.merge(dec_prices.rename(columns={'price_off_peak_var': 'dec_1', 'price_off_peak_fix': 'dec_2'}), jan_prices.drop(columns='price_date'), on='id')
diff['offpeak_diff_dec_january_energy'] = diff['dec_1'] - diff['price_off_peak_var']
diff['offpeak_diff_dec_january_power'] = diff['dec_2'] - diff['price_off_peak_fix']
diff = diff[['id', 'offpeak_diff_dec_january_energy','offpeak_diff_dec_january_power']]
diff.head()
""")

code("""
# Merge Estelle's features into the client data
df = df.merge(diff, on="id", how="left")
print("Rows after merge:", len(df), "| missing Estelle features:", df["offpeak_diff_dec_january_energy"].isna().sum())
print(df[["offpeak_diff_dec_january_energy", "offpeak_diff_dec_january_power"]].describe().round(4))
""")

md("""
**Reading the two new columns:** the energy (variable) price difference averages −0.0045
— most customers' off-peak energy price fell slightly from January to December. The
power (fixed) difference averages +0.28 but is mostly 0.00–0.18, with a few very large
values in both directions (min −44.27, max +40.73) — a handful of customers had big
fixed-price changes.
""")

code("""
# Helper: churn rate by quartile of a feature, with a bar chart
def churn_by_quartile(data, col, title):
    d = data.dropna(subset=[col]).copy()
    d["_bin"] = pd.qcut(d[col], 4, duplicates="drop")
    t = d.groupby("_bin", observed=True)["churn"].agg(["mean", "count"])
    t.columns = ["churn_rate", "n"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([str(i) for i in t.index], t["churn_rate"].values, color="#2a7f62")
    ax.axhline(data["churn"].mean(), color="red", linestyle="--",
               label="Overall churn %.1f%%" % (100 * data["churn"].mean()))
    ax.set_ylabel("Churn rate")
    ax.set_title(title)
    ax.legend()
    for i, v in enumerate(t["churn_rate"].values):
        ax.text(i, v + 0.003, "%.1f%%" % (100 * v), ha="center")
    plt.tight_layout()
    plt.show()
    return t.round(4)
""")

code("""
print("Estelle energy diff — churn by quartile (Q1 = biggest price fall, Q4 = price rise):")
t1 = churn_by_quartile(df, "offpeak_diff_dec_january_energy",
                       "Churn rate by quartile of Dec-Jan off-peak ENERGY price change")
print(t1)
print("Correlation with churn:", round(df["offpeak_diff_dec_january_energy"].corr(df["churn"]), 4))
""")

code("""
print("Estelle power diff — churn by quartile:")
t2 = churn_by_quartile(df, "offpeak_diff_dec_january_power",
                       "Churn rate by quartile of Dec-Jan off-peak POWER price change")
print(t2)
print("Correlation with churn:", round(df["offpeak_diff_dec_january_power"].corr(df["churn"]), 4))
""")

md("""
**Verdict on Estelle's hypothesis — mixed:**
- **Energy price change:** a weak but steady pattern. Customers whose energy price fell
  the most churned at 10.8%, customers whose price rose churned at 8.7% — a 2.1 point
  spread. The direction is the opposite of the simple story (a price *fall* goes with
  *more* churn, not less), and the linear correlation is essentially zero (−0.001), so
  this feature alone is weak. It still separates the groups a little, so it is worth
  keeping for the model.
- **Power price change:** no pattern at all (10.3%, 10.6%, 8.3%, 11.2% across
  quartiles, no trend). This half of the hypothesis does not hold — reported honestly,
  not hidden.
""")

md("""
---
## 4. My own features

Estelle's idea is about a price **change over time**. I tested four more ideas in the
same spirit, each with its own hypothesis, plus one more that turned out to have no
signal (reported at the end — the task says there is no right or wrong answer).
""")

md("""
### Feature 1 — Price volatility: how jumpy was a customer's off-peak price?

**Hypothesis:** a customer whose price kept changing month to month (even if it ended
near where it started) faces an unpredictable bill and may be more likely to leave.
Measured as the **standard deviation of the customer's 12 monthly off-peak variable
prices**.
""")

code("""
# Standard deviation of each customer's monthly off-peak variable price
vol = price_df.groupby("id")["price_off_peak_var"].std().rename("price_volatility_offpeak")
df = df.merge(vol, on="id", how="left")
print(df["price_volatility_offpeak"].describe().round(4))
print("Missing volatility values:", df["price_volatility_offpeak"].isna().sum())
""")

code("""
print("Price volatility — churn by quartile (Q1 = steadiest price, Q4 = jumpiest price):")
t3 = churn_by_quartile(df, "price_volatility_offpeak",
                       "Churn rate by quartile of off-peak price volatility")
print(t3)
print("Correlation with churn:", round(df["price_volatility_offpeak"].corr(df["churn"]), 4))
""")

md("""
**Verdict — the strongest new feature so far.** Churn rises steadily with volatility:
7.9% (steadiest prices) → 8.7% → 10.9% → 11.3% (jumpiest prices), a 3.4 point spread
and the highest correlation with churn of any price feature tested (0.037). Unpredictable
prices really do go with leaving. **Keep for the model.**
""")

md("""
### Feature 2 — Peak vs off-peak gap: how much more does peak energy cost?

**Hypothesis:** a customer whose peak price is far above their off-peak price has a
stronger reason to look for a better tariff elsewhere. Measured as the customer's
**average peak variable price minus average off-peak variable price** across the year.
""")

code("""
gap = (price_df.groupby("id")["price_peak_var"].mean()
       - price_df.groupby("id")["price_off_peak_var"].mean()).rename("peak_offpeak_gap")
df = df.merge(gap, on="id", how="left")
print(df["peak_offpeak_gap"].describe().round(4))
""")

code("""
print("Peak vs off-peak gap — churn by quartile (Q1 = smallest gap, Q4 = largest gap):")
t4 = churn_by_quartile(df, "peak_offpeak_gap",
                       "Churn rate by quartile of peak minus off-peak price gap")
print(t4)
print("Correlation with churn:", round(df["peak_offpeak_gap"].corr(df["churn"]), 4))
""")

md("""
**Verdict — weak but steady.** Churn rises from 9.6% (smallest gap) to 10.8% (largest
gap), correlation 0.027. A small signal, in the expected direction. **Keep — it costs
nothing and may help the model a little.**
""")

md("""
### Feature 3 — Relative price change: the same Dec−Jan move, in percent

**Hypothesis:** Estelle's absolute difference treats a 0.01 rise the same for a customer
paying 0.05 and a customer paying 0.15. The **percentage** change (Dec − Jan) / Jan
may matter more, because it is the change relative to what the customer was paying.
""")

code("""
# Relative change needs the January price; 28 customers have a January price of 0,
# so their percentage change is undefined — left as missing and reported, not filled.
# (jan_prices still holds the January off-peak price per customer from the merge above.)
jan_var = jan_prices.set_index("id")["price_off_peak_var"]
rel = diff.set_index("id").copy()
jan_aligned = jan_var.reindex(rel.index)
rel["offpeak_rel_change_dec_jan"] = np.where(
    jan_aligned > 0,
    rel["offpeak_diff_dec_january_energy"] / jan_aligned, np.nan)
rel = rel[["offpeak_rel_change_dec_jan"]].reset_index()
print("Customers with January price 0 (relative change undefined):",
      int(rel["offpeak_rel_change_dec_jan"].isna().sum()))
df = df.merge(rel, on="id", how="left")
print(df["offpeak_rel_change_dec_jan"].describe().round(4))
""")

code("""
print("Relative Dec-Jan change — churn by quartile (Q1 = biggest % fall, Q4 = biggest % rise):")
t5 = churn_by_quartile(df, "offpeak_rel_change_dec_jan",
                       "Churn rate by quartile of relative Dec-Jan off-peak price change")
print(t5)
print("Correlation with churn:", round(df["offpeak_rel_change_dec_jan"].corr(df["churn"]), 4))
""")

md("""
**Verdict — same story as Estelle's absolute difference, slightly clearer.** Churn
falls from 11.4% (biggest percentage fall) to 8.7% (biggest percentage rise). It carries
almost the same information as the absolute difference, so the model probably only
needs one of the two — but the relative version is the cleaner of the pair.
""")

md("""
### Feature 4 — Margin per unit: how much profit does PowerCo make per unit this customer uses?

**Hypothesis:** a customer PowerCo earns a lot from per unit of electricity may be
paying a high effective price, and high-margin customers may be more price-sensitive.
Measured as **net_margin / (cons_12m + 1)**.
""")

code("""
df["margin_per_unit"] = df["net_margin"] / (df["cons_12m"] + 1)
print(df["margin_per_unit"].describe().round(4))
print("Note: the maximum is extreme (a customer with almost zero consumption), so the")
print("quartile chart below is used instead of a plain average — quartiles are robust")
print("to a few extreme values.")
""")

code("""
print("Margin per unit — churn by quartile (Q1 = lowest margin per unit, Q4 = highest):")
t6 = churn_by_quartile(df, "margin_per_unit",
                       "Churn rate by quartile of net margin per unit consumed")
print(t6)
print("Correlation with churn:", round(df["margin_per_unit"].corr(df["churn"]), 4))
""")

md("""
**Verdict — mild signal.** Churn rises steadily from 8.6% (lowest margin per unit) to
11.1% (highest), correlation 0.024. Worth keeping, with a note for Task 5 that the
column has extreme outliers (a few near-zero-consumption customers) and may need
clipping before modelling.
""")

md("""
### Also tested — and it did NOT work: actual vs forecast consumption

**Hypothesis:** a customer whose actual 12-month consumption is far above the forecast
may get a surprise bill and leave. Measured as **cons_12m / (forecast_cons_12m + 1)**.
""")

code("""
df["cons_vs_forecast"] = df["cons_12m"] / (df["forecast_cons_12m"] + 1)
print("cons_vs_forecast — churn by quartile:")
t7 = churn_by_quartile(df, "cons_vs_forecast",
                       "Churn rate by quartile of actual vs forecast consumption")
print(t7)
print("Correlation with churn:", round(df["cons_vs_forecast"].corr(df["churn"]), 4))
print(df["cons_vs_forecast"].describe().round(2))
""")

md("""
**Verdict — no signal, and the feature itself is flawed.** Churn by quartile is
9.0% → 10.5% → 10.7% → 8.6%: no trend, just noise. Worse, the ratio explodes whenever
the forecast is near zero (mean 2,620, maximum 3.5 million), so it is unstable. I am
**dropping this feature** — reporting a dead end is part of the work, and the model
will not use it.
""")

md("""
---
## 5. Summary — which features earn a place in the model?
""")

code("""
new_features = ["offpeak_diff_dec_january_energy", "offpeak_diff_dec_january_power",
                "price_volatility_offpeak", "peak_offpeak_gap",
                "offpeak_rel_change_dec_jan", "margin_per_unit"]
rows = []
for col in new_features:
    d = df.dropna(subset=[col])
    q = pd.qcut(d[col], 4, duplicates="drop")
    rates = d.groupby(q, observed=True)["churn"].mean()
    rows.append({
        "feature": col,
        "correlation_with_churn": round(d[col].corr(d["churn"]), 4),
        "churn_Q1_lowest": round(rates.iloc[0], 4),
        "churn_Q4_highest": round(rates.iloc[-1], 4),
        "spread_Q4_minus_Q1_pp": round(100 * (rates.iloc[-1] - rates.iloc[0]), 2),
    })
summary = pd.DataFrame(rows).sort_values("spread_Q4_minus_Q1_pp", ascending=False)
print(summary.to_string(index=False))
print()
print("Overall churn rate: %.2f%%" % (100 * df["churn"].mean()))
""")

md("""
**What to carry into Task 5 (modelling):**
1. **`price_volatility_offpeak`** — the best new feature (7.9% → 11.3% churn, +3.4 points).
2. **`offpeak_rel_change_dec_jan`** — the cleanest version of Estelle's idea (11.4% → 8.7%).
3. **`offpeak_diff_dec_january_energy`** — Estelle's original feature; keep it, but the
   relative version above says almost the same thing, so the model may only need one.
4. **`margin_per_unit`** — mild signal (8.6% → 11.1%); clip the extreme outliers first.
5. **`peak_offpeak_gap`** — mild signal (9.6% → 10.8%); cheap to keep.
6. **`offpeak_diff_dec_january_power`** — no pattern; keep only if the model wants it,
   expect it to add nothing.
7. **`cons_vs_forecast`** — dropped: no signal and numerically unstable.

No single feature predicts churn on its own — the strongest spread is only 3.4 points
against a 9.72% base rate — but that is normal for churn: the model in Task 5 will
combine these features (and the original columns) to do better than any one of them.
""")

md("""
---
## 6. Step-6 checklist (from the task)

- ✅ Used `clean_data_after_eda.csv` (Estelle's further-cleaned data), not the raw Task 3 files
- ✅ Created Estelle's suggested feature: `offpeak_diff_dec_january_energy` and
  `offpeak_diff_dec_january_power` (December − January off-peak prices)
- ✅ Created additional features: `price_volatility_offpeak`, `peak_offpeak_gap`,
  `offpeak_rel_change_dec_jan`, `margin_per_unit` (plus `cons_vs_forecast`, tested
  and dropped for having no signal)
- ✅ Clear, detailed explanations in the notebook for every feature (hypothesis,
  definition, result, verdict)
- ✅ A variety of visualisations: monthly price trend (line), churn-by-quartile bars
  for every feature (6 charts)
- ✅ Used the Data Description PDF to understand the columns (and noted where it does
  **not** define columns — the `var_year_price_*` / `var_6m_price_*` columns already
  in the clean file, which I did not assume a meaning for)
""")

code("""
# Save the engineered data for Task 5 (modelling)
df.to_csv("df_engineered.csv", index=False)
print("Saved df_engineered.csv — shape:", df.shape)
print("New columns added in this task:",
      ["offpeak_diff_dec_january_energy", "offpeak_diff_dec_january_power",
       "price_volatility_offpeak", "peak_offpeak_gap",
       "offpeak_rel_change_dec_jan", "margin_per_unit", "cons_vs_forecast"])
""")

nb["cells"] = cells
nbf.write(nb, "BCG_Data_Science_Task4_Feature_Engineering.ipynb")
print("Notebook written:", len(cells), "cells")
