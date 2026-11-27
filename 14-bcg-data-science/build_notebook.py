"""Build BCG Data Science Task 3 EDA notebook (PowerCo churn) with nbformat.

All figures are computed by the notebook itself from the real downloaded
datasets (client_data.csv / price_data.csv) when it is executed.
Run:  python build_notebook.py   -> writes BCG_Data_Science_Task3_EDA.ipynb
Then: jupyter nbconvert --to notebook --execute --inplace BCG_Data_Science_Task3_EDA.ipynb
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12.0"},
}

cells = []

# ---------------------------------------------------------------- title
cells.append(nbf.v4.new_markdown_cell("""# BCG Data Science — Task 3: Exploratory Data Analysis

**Client: PowerCo (energy). Goal of this task (step 7, "Let's get familiar with the data"):**
understand the three datasets PowerCo gave us — historical customer data, historical
pricing data, and a churn indicator — before any modelling. Churn means a customer
leaving / switching to another provider. The churn column flags whether the client
churned over the next 3 months (no formal window or formula is given on the task page).

**Data sources (downloaded from the Forage task page, kept in the same folder as this notebook):**
- `client_data.csv` — 14,606 customers: usage, sign-up date, forecasted usage, margins, `churn`
- `price_data.csv` — 193,002 monthly price rows: variable and fixed prices (off-peak / peak / mid-peak)
- `Data Description.pdf` — column definitions (used below to check the data types)

**How this notebook is built:** it follows the `eda_starter.ipynb` template from the task
(imports → load → head → data types → descriptive statistics → visualisations), and extends it
with unique-value counts, missing-value / duplicate checks, churn analysis and a merge check.
Nothing is dropped or imputed in this notebook — data-quality issues are reported, not hidden."""))

# ---------------------------------------------------------------- imports
cells.append(nbf.v4.new_markdown_cell("""## Import packages"""))
cells.append(nbf.v4.new_code_cell("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Shows plots in the notebook
%matplotlib inline

plt.rcParams["figure.figsize"] = (10, 6)"""))

# ---------------------------------------------------------------- load
cells.append(nbf.v4.new_markdown_cell("""---

## 1. Loading data with Pandas

We load `client_data.csv` and `price_data.csv` into individual dataframes. It is assumed the
CSV files sit in the same folder as this notebook (as in the starter template); otherwise
adjust the path inside `read_csv`."""))
cells.append(nbf.v4.new_code_cell("""client_df = pd.read_csv("./client_data.csv")
price_df = pd.read_csv("./price_data.csv")

print("client_df shape:", client_df.shape)
print("price_df shape:", price_df.shape)"""))

cells.append(nbf.v4.new_markdown_cell(
    "First 3 rows of each dataframe (`head` — same as the starter template):"))
cells.append(nbf.v4.new_code_cell("client_df.head(3)"))
cells.append(nbf.v4.new_code_cell("price_df.head(3)"))

# ---------------------------------------------------------------- dtypes
cells.append(nbf.v4.new_markdown_cell("""---

## 2. Data types

First we check the data type of each column with `info()`. The data types dictate how we
transform and engineer features later."""))
cells.append(nbf.v4.new_code_cell("client_df.info()"))
cells.append(nbf.v4.new_code_cell("price_df.info()"))

cells.append(nbf.v4.new_markdown_cell("""### Notes on the data types (checked against `Data Description.pdf`)

- **Dates load as `object` (text), not dates.** `date_activ`, `date_end`, `date_modif_prod`,
  `date_renewal` and `price_date` are all strings like `2013-06-15` / `2015-01-01`. They need
  `pd.to_datetime()` before any time-based analysis.
- **`has_gas` is text (`t` / `f`), not a boolean.** It flags whether the client is also a gas client.
- **`id`, `channel_sales` and `origin_up` are hashed text strings** (the description PDF says
  some fields are hashed to preserve privacy). Their commercial meaning is retained, so they can
  still carry predictive power — but the values themselves are not readable.
- **Column-name mismatch vs the starter notebook's saved output.** The starter's saved `info()`
  output lists `forecast_price_energy_p1`, `forecast_price_energy_p2` and `forecast_price_pow_p1`,
  but the files actually downloaded for this task name them `forecast_price_energy_off_peak`,
  `forecast_price_energy_peak` and `forecast_price_pow_off_peak` — exactly as the description PDF
  defines them. The analysis below uses the real column names from the downloaded files.
- **`forecast_meter_rent_12m` — name vs description.** The description PDF says it is the
  "forecasted bill of meter rental for the next **2 months**", while the column name says 12m.
  Treat the values as given; flag the wording mismatch rather than assuming either is right."""))

# ---------------------------------------------------------------- describe
cells.append(nbf.v4.new_markdown_cell("""---

## 3. Descriptive statistics

`describe()` for the numeric columns of both datasets (transposed so each column is one row).
The consumption and margin columns are heavily right-skewed — the means are far above the
medians (e.g. `cons_12m`), so the median is the better "typical customer" number."""))
cells.append(nbf.v4.new_code_cell("client_df.describe().T"))
cells.append(nbf.v4.new_code_cell("price_df.describe().T"))

cells.append(nbf.v4.new_markdown_cell(
    "And the text/categorical columns of the client data:"))
cells.append(nbf.v4.new_code_cell("client_df.describe(include=\"object\")"))

# ---------------------------------------------------------------- uniques
cells.append(nbf.v4.new_markdown_cell("""---

## 4. Unique values per column

A column with (almost) as many unique values as rows is an identifier, not a feature
(`id`: 14,606 unique values for 14,606 rows). A column with very few unique values is
categorical. Note `forecast_discount_energy` has only 12 distinct values and
`forecast_price_pow_off_peak` only 41 — both behave like small categorical sets despite
being numeric."""))
cells.append(nbf.v4.new_code_cell("""client_unique = pd.DataFrame({
    "column": client_df.columns,
    "dtype": [str(dt) for dt in client_df.dtypes],
    "unique_values": [client_df[c].nunique() for c in client_df.columns],
    "rows": len(client_df),
})
client_unique["unique_share_%"] = (client_unique["unique_values"] / len(client_df) * 100).round(2)
client_unique"""))
cells.append(nbf.v4.new_code_cell("""price_unique = pd.DataFrame({
    "column": price_df.columns,
    "dtype": [str(dt) for dt in price_df.dtypes],
    "unique_values": [price_df[c].nunique() for c in price_df.columns],
    "rows": len(price_df),
})
price_unique["unique_share_%"] = (price_unique["unique_values"] / len(price_df) * 100).round(2)
price_unique"""))

# ---------------------------------------------------------------- missing/dups
cells.append(nbf.v4.new_markdown_cell("""---

## 5. Missing values and duplicates

Step 7 names no explicit cleaning steps, so **nothing is dropped or imputed here** — this
section only reports what is (and is not) missing, so the cleaning decisions in later tasks
are made on evidence."""))
cells.append(nbf.v4.new_code_cell("""print("Missing values (NaN) — client data:")
print(client_df.isna().sum()[client_df.isna().sum() > 0])
print("-> no column has any NaN" if client_df.isna().sum().sum() == 0 else "")
print()
print("Missing values (NaN) — price data:")
print(price_df.isna().sum()[price_df.isna().sum() > 0])
print("-> no column has any NaN" if price_df.isna().sum().sum() == 0 else "")
print()
print("Duplicated full rows — client:", client_df.duplicated().sum())
print("Duplicated client ids:", client_df["id"].duplicated().sum())
print("Duplicated full rows — price:", price_df.duplicated().sum())
print("Duplicated (id, price_date) pairs — price:",
      price_df.duplicated(subset=["id", "price_date"]).sum())"""))

cells.append(nbf.v4.new_markdown_cell("""### The "missing" values that are NOT NaN

There are no NaNs anywhere — but two things still behave like missing data and must be
reported, not silently fixed:

1. **`channel_sales` contains the literal string `"MISSING"`** — a missing-value marker stored
   as text. It is the 2nd most common value of that column.
2. **Zero is used where a value is absent.** `cons_gas_12m` is 0 for most customers (they have
   no gas — see `has_gas`), `cons_last_month` is 0 for about a third of customers, and
   `forecast_cons_year` is 0 for over 40%. A 0 here means "no consumption / no forecast", not a
   measured zero — keep that in mind before using these columns as model features."""))
cells.append(nbf.v4.new_code_cell("""n_missing_channel = (client_df["channel_sales"] == "MISSING").sum()
print(f'channel_sales == "MISSING": {n_missing_channel} rows '
      f'({n_missing_channel / len(client_df) * 100:.1f}% of clients)')
print()
zero_report = pd.DataFrame({
    "column": ["cons_12m", "cons_gas_12m", "cons_last_month",
               "forecast_cons_12m", "forecast_cons_year", "net_margin"],
    "zero_rows": [(client_df[c] == 0).sum() for c in
                  ["cons_12m", "cons_gas_12m", "cons_last_month",
                   "forecast_cons_12m", "forecast_cons_year", "net_margin"]],
})
zero_report["zero_share_%"] = (zero_report["zero_rows"] / len(client_df) * 100).round(1)
zero_report"""))

# ---------------------------------------------------------------- churn
cells.append(nbf.v4.new_markdown_cell("""---

## 6. The churn indicator

`churn` = 1 if the client churned over the next 3 months, 0 otherwise. This is the target
the later tasks will predict, so the first thing to know is how imbalanced it is."""))
cells.append(nbf.v4.new_code_cell("""churn_counts = client_df["churn"].value_counts().sort_index()
churn_rate = client_df["churn"].mean() * 100
print(churn_counts)
print(f"\\nChurn rate: {churn_rate:.2f}% "
      f"({churn_counts.get(1, 0)} churned out of {len(client_df)} clients)")"""))
cells.append(nbf.v4.new_code_cell("""fig, ax = plt.subplots()
bars = ax.bar(["Retained (0)", "Churned (1)"], churn_counts.values, color=["#2ca02c", "#d62728"])
ax.set_title("Churn counts — PowerCo clients")
ax.set_ylabel("Number of clients")
for bar, value in zip(bars, churn_counts.values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 250,
            f"{value} ({value / len(client_df) * 100:.1f}%)",
            ha="center", fontsize=11)
plt.tight_layout()
plt.show()"""))

cells.append(nbf.v4.new_markdown_cell(
    "Churn split by whether the client also has gas — a first look at what differs between "
    "churned and retained customers:"))
cells.append(nbf.v4.new_code_cell("""pd.crosstab(client_df["has_gas"], client_df["churn"], normalize="index").round(4) * 100"""))

# ---------------------------------------------------------------- distributions
cells.append(nbf.v4.new_markdown_cell("""---

## 7. Distributions of key numeric columns

Consumption and margin are extremely right-skewed (a few very large customers), so these
histograms use a **log x-axis** — on a linear axis almost every customer would pile into a
single bar. The 117 customers with `cons_12m == 0` are excluded from the log plot and
reported in section 5."""))
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(2, 2, figsize=(12, 8))

axes[0, 0].hist(client_df.loc[client_df["cons_12m"] > 0, "cons_12m"], bins=50)
axes[0, 0].set_xscale("log")
axes[0, 0].set_title("cons_12m (electricity, past 12 months) — log scale")
axes[0, 0].set_xlabel("kWh")

axes[0, 1].hist(client_df.loc[client_df["forecast_cons_12m"] > 0, "forecast_cons_12m"], bins=50)
axes[0, 1].set_xscale("log")
axes[0, 1].set_title("forecast_cons_12m — log scale")
axes[0, 1].set_xlabel("kWh")

axes[1, 0].hist(client_df.loc[client_df["net_margin"] > 0, "net_margin"], bins=50)
axes[1, 0].set_xscale("log")
axes[1, 0].set_title("net_margin — log scale")
axes[1, 0].set_xlabel("margin")

axes[1, 1].hist(client_df["pow_max"], bins=50)
axes[1, 1].set_title("pow_max (subscribed power)")
axes[1, 1].set_xlabel("kW")

plt.tight_layout()
plt.show()"""))

cells.append(nbf.v4.new_markdown_cell("""### Distributions split by churn

Same idea as the starter's `plot_distribution` helper: a stacked histogram of retained vs
churned customers, so we can see whether churned customers look different on a variable."""))
cells.append(nbf.v4.new_code_cell("""def plot_distribution(dataframe, column, ax, bins_=50, log_x=False):
    \"\"\"Stacked histogram of a column split by churn (adapted from the starter template).\"\"\"
    retained = dataframe.loc[(dataframe["churn"] == 0) & (dataframe[column] > 0), column] \\
        if log_x else dataframe.loc[dataframe["churn"] == 0, column]
    churned = dataframe.loc[(dataframe["churn"] == 1) & (dataframe[column] > 0), column] \\
        if log_x else dataframe.loc[dataframe["churn"] == 1, column]
    ax.hist([retained, churned], bins=bins_, stacked=True,
            label=["Retention", "Churn"], color=["#2ca02c", "#d62728"])
    ax.set_xlabel(column)
    if log_x:
        ax.set_xscale("log")
    else:
        ax.ticklabel_format(style="plain", axis="x")
    ax.legend()


fig, axes = plt.subplots(1, 2, figsize=(14, 5))
plot_distribution(client_df, "cons_12m", axes[0], log_x=True)
axes[0].set_title("cons_12m by churn (log scale, >0 only)")
plot_distribution(client_df, "net_margin", axes[1], log_x=True)
axes[1].set_title("net_margin by churn (log scale, >0 only)")
plt.tight_layout()
plt.show()"""))

# ---------------------------------------------------------------- categoricals
cells.append(nbf.v4.new_markdown_cell("""---

## 8. Categorical columns

Bar charts (not pie charts — a pie chart would be unreadable for the hashed high-cardinality
columns). `channel_sales` is dominated by one hashed channel plus the `"MISSING"` marker;
`origin_up` has only 6 distinct campaign codes; `has_gas` is ~82% "no gas"."""))
cells.append(nbf.v4.new_code_cell("""fig, axes = plt.subplots(1, 3, figsize=(16, 5))

client_df["channel_sales"].value_counts().plot(kind="bar", ax=axes[0])
axes[0].set_title("channel_sales (hashed codes)")
axes[0].set_ylabel("clients")
axes[0].tick_params(axis="x", rotation=45)

client_df["has_gas"].value_counts().plot(kind="bar", ax=axes[1], color=["#1f77b4", "#ff7f0e"])
axes[1].set_title("has_gas (f = no gas, t = has gas)")
axes[1].set_ylabel("clients")

client_df["origin_up"].value_counts().plot(kind="bar", ax=axes[2])
axes[2].set_title("origin_up (hashed campaign codes)")
axes[2].set_ylabel("clients")
axes[2].tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.show()"""))

# ---------------------------------------------------------------- price over time
cells.append(nbf.v4.new_markdown_cell("""---

## 9. Price data over time

The price file covers 12 months (January–December 2015), one row per client per month.
Variable prices are the per-kWh energy prices; fixed prices are the per-period power prices.
Below: the mean price across all clients for each month."""))
cells.append(nbf.v4.new_code_cell("""price_df["price_date"] = pd.to_datetime(price_df["price_date"])
monthly_mean_price = price_df.groupby("price_date")[
    ["price_off_peak_var", "price_peak_var", "price_mid_peak_var",
     "price_off_peak_fix", "price_peak_fix", "price_mid_peak_fix"]
].mean().round(4)
monthly_mean_price"""))
cells.append(nbf.v4.new_code_cell("""ax = monthly_mean_price[["price_off_peak_var", "price_peak_var",
                             "price_mid_peak_var"]].plot(marker="o", figsize=(11, 5))
ax.set_title("Mean variable (per-kWh) prices by month — 2015")
ax.set_ylabel("price")
ax.set_xlabel("month")
plt.tight_layout()
plt.show()"""))

# ---------------------------------------------------------------- merge
cells.append(nbf.v4.new_markdown_cell("""---

## 10. Can the two datasets be merged?

**Yes — on the shared key `id`.** Every one of the 14,606 client ids appears in the price data.
But the merge is **one-to-many**: the price file has up to 12 monthly rows per client, so a
plain join multiplies the client rows. Also, the price file contains **1,490 extra client ids
that are not in the client data at all** — those price rows have no customer record to join to,
and a left join from the client side drops them."""))
cells.append(nbf.v4.new_code_cell("""client_ids = set(client_df["id"])
price_ids = set(price_df["id"])
print("Unique client ids:", len(client_ids))
print("Unique price ids:", len(price_ids))
print("Client ids found in price data:", len(client_ids & price_ids),
      f"({len(client_ids & price_ids) / len(client_ids) * 100:.1f}% of clients)")
print("Price-only ids (not in client data):", len(price_ids - client_ids))
print("Price rows for price-only ids:",
      price_df[~price_df["id"].isin(client_ids)].shape[0])
print()
rows_per_id = price_df.groupby("id").size()
print("Monthly price rows per client id — min:", rows_per_id.min(),
      "| max:", rows_per_id.max(), "| mean:", round(rows_per_id.mean(), 2))"""))
cells.append(nbf.v4.new_code_cell("""merged_df = client_df.merge(price_df, on="id", how="left")
print("Left-merged shape (clients x monthly prices):", merged_df.shape)
print("Rows per client in the merged frame: min",
      merged_df.groupby("id").size().min(), "| max",
      merged_df.groupby("id").size().max())
merged_df.head(3)"""))

cells.append(nbf.v4.new_markdown_cell("""**Consequence for modelling:** do not model on the raw one-to-many join (it would count
each client up to 12 times). Aggregate the price data first — e.g. mean / latest price per
client — and then join one row per client. The price-only ids need a separate decision:
they cannot be scored with the client features, so they are out of scope for the churn
model unless their customer records turn up."""))

# ---------------------------------------------------------------- findings
cells.append(nbf.v4.new_markdown_cell("""---

## 11. Key findings and what happens next

**What the data looks like**
- Client data: **14,606 customers × 26 columns**; price data: **193,002 rows × 8 columns**
  (12 monthly rows per client, January–December 2015). Churn is the target: **9.72%** of
  clients churned (1,419 of 14,606) — an imbalanced target, so accuracy alone will mislead
  in later tasks.
- Consumption and margins are **extremely right-skewed** — a small number of very large
  customers dominate the means, so medians and log scales are the honest way to look at them.

**Data quality (nothing was dropped or imputed in this notebook)**
- **No NaN values and no duplicate rows** in either file.
- **`channel_sales` has 3,725 rows (25.5%) with the literal string `"MISSING"`** — a
  missing-value marker stored as text. It must be handled explicitly in cleaning, not
  treated as a real channel.
- **Zeros stand in for absent values**: `cons_gas_12m` is 0 for 82% of clients (they have no
  gas), `cons_last_month` is 0 for 34%, `forecast_cons_year` is 0 for 42%.
- **Type mismatches vs the description PDF**: all date columns load as text; `has_gas` is
  `t`/`f` text, not boolean; `id`/`channel_sales`/`origin_up` are hashed strings; and
  `forecast_meter_rent_12m` is described as a "next 2 months" bill despite the "12m" name.
  The starter notebook's saved output also used older column names (`_p1`/`_p2`) — the real
  files use `_off_peak`/`_peak`, as the description PDF defines them.

**Merge**
- The datasets join on **`id`**, but one-to-many (up to 12 price rows per client), and the
  price file holds **1,490 client ids with no customer record**. Aggregate prices per client
  before joining for modelling.

**Next steps (later tasks)**
1. Convert the date columns to datetimes and derive features (e.g. contract age, months to renewal).
2. Decide the cleaning rules explicitly: the `"MISSING"` channel marker, the zero-as-absent
   columns, and the hashed categoricals (keep as categories — they retain commercial meaning).
3. Build price features per client (mean / latest / trend) from the monthly price rows.
4. Only then model churn — with the 9.72% base rate in mind, judge models on recall / F1 /
   ROC-AUC, not accuracy."""))

nb["cells"] = cells
nbf.write(nb, "BCG_Data_Science_Task3_EDA.ipynb")
print("Wrote BCG_Data_Science_Task3_EDA.ipynb with", len(cells), "cells")
