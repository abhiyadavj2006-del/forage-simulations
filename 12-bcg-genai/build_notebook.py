"""Build BCG GenAI Task 1 notebook: Data extraction and initial analysis.
Author: Abhi Yadav. All figures in $ millions, taken exactly as verified
from SEC EDGAR 10-K filings (see Sources cell). Nothing invented.
"""
import nbformat as nbf

nb = nbf.v4.new_notebook()
nb.metadata = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3"},
}
cells = []

cells.append(nbf.v4.new_markdown_cell("""# BCG GenAI — Task 1: Data Extraction and Initial Analysis

**Author:** Abhi Yadav

## Introduction
This notebook extracts 2023–2025 financial data for **Microsoft, Tesla and Apple** from their SEC EDGAR 10-K filings, analyses the trends, and draws out what an AI chatbot answering investor questions about these companies must handle.

## Method
- All figures are in **$ millions**, taken directly from the 10-K filings listed in the Sources section.
- **Fiscal years differ:** Microsoft's year ends 30 June, Apple's ends in late September, Tesla follows the calendar year. Year labels below are the fiscal year each filing reports.
- **Net income is total net income.** For Tesla the attributable-to-Tesla figures were 14,997 (2023), 7,091 (2024) and 3,794 (2025); the analysis uses total net income (14,974 / 7,153 / 3,855).
- No figure has been estimated, adjusted or rounded beyond the $ millions reported in the filings.
"""))

cells.append(nbf.v4.new_code_cell("""import pandas as pd

# Data extracted from SEC EDGAR 10-K filings, in $ millions.
# Microsoft FY ends 30 June; Apple FY ends late September; Tesla calendar year.
data = [
    # company, year, revenue, net_income, total_assets, total_liabilities, operating_cash_flow
    ("Microsoft", 2023, 211915,  72361, 411976, 205753,  87582),
    ("Microsoft", 2024, 245122,  88136, 512163, 243686, 118548),
    ("Microsoft", 2025, 281724, 101832, 619003, 275524, 136162),
    ("Tesla",     2023,  96773,  14974, 106618,  43009,  13256),
    ("Tesla",     2024,  97690,   7153, 122070,  48390,  14923),
    ("Tesla",     2025,  94827,   3855, 137806,  54941,  14747),
    ("Apple",     2023, 383285,  96995, 352583, 290437, 110543),
    ("Apple",     2024, 391035,  93736, 364980, 308030, 118254),
    ("Apple",     2025, 416161, 112010, 359241, 285508, 111482),
]
df = pd.DataFrame(
    data,
    columns=["company", "year", "revenue", "net_income",
             "total_assets", "total_liabilities", "ocf"],
)
df"""))

cells.append(nbf.v4.new_code_cell("""# Derived metrics — all computed from the extracted figures above.
df = df.sort_values(["company", "year"]).reset_index(drop=True)

df["revenue_growth_pct"] = df.groupby("company")["revenue"].pct_change() * 100
df["net_income_growth_pct"] = df.groupby("company")["net_income"].pct_change() * 100
df["net_margin_pct"] = df["net_income"] / df["revenue"] * 100
df["ocf_growth_pct"] = df.groupby("company")["ocf"].pct_change() * 100
df["total_assets_growth_pct"] = df.groupby("company")["total_assets"].pct_change() * 100
df["total_liabilities_growth_pct"] = df.groupby("company")["total_liabilities"].pct_change() * 100
df["equity"] = df["total_assets"] - df["total_liabilities"]  # shareholders' equity
df["liabilities_equity"] = df["total_liabilities"] / df["equity"]
df["roa_pct"] = df["net_income"] / df["total_assets"] * 100  # return on assets

df.round(2)"""))

cells.append(nbf.v4.new_code_cell("""import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pivot = df.pivot(index="year", columns="company")
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
charts = [
    ("revenue", "Revenue ($m)"),
    ("net_income", "Net income ($m)"),
    ("net_margin_pct", "Net profit margin (%)"),
    ("ocf", "Operating cash flow ($m)"),
]
for ax, (col, title) in zip(axes.flat, charts):
    for company in ["Microsoft", "Tesla", "Apple"]:
        ax.plot(pivot.index, pivot[(col, company)], marker="o", label=company)
    ax.set_title(title)
    ax.set_xlabel("Year")
    ax.legend()
    ax.grid(True, alpha=0.3)
fig.suptitle("Microsoft vs Tesla vs Apple, 2023–2025", fontsize=14)
fig.tight_layout()
# Embed the chart explicitly (Agg backend: plt.show() renders nothing here).
import io
from IPython.display import Image, display
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=100)
buf.seek(0)
display(Image(data=buf.read()))"""))

cells.append(nbf.v4.new_markdown_cell("""## Analysis — trends and comparison

### Microsoft: steady growth with expanding margins
- Revenue grew every year: **+15.7% in 2024** ($211,915m → $245,122m) and **+14.9% in 2025** ($281,724m).
- Net income grew with it (+21.8% then +15.5%), and the net margin widened from **34.1% → 36.0% → 36.1%**.
- Operating cash flow rose from **$87,582m to $118,548m to $136,162m** (+35.4% then +14.9%).
- Assets (+24.3%, +20.9%) grew faster than liabilities (+18.4%, +13.1%), so equity rose from $206,223m to $343,479m and liabilities/equity fell from 1.00 to 0.80. Return on assets stayed near 16–18%.

### Tesla: revenue flat, profits collapsing, cash flow holding up
- Revenue was broadly flat in 2024 (+0.9%, $96,773m → $97,690m) then **fell 2.9% in 2025** to $94,827m.
- Net income fell **52.2% in 2024** and **46.1% in 2025** ($14,974m → $7,153m → $3,855m); the net margin collapsed from **15.5% → 7.3% → 4.1%**, and return on assets from 14.0% to 2.8%.
- Operating cash flow, by contrast, stayed near **$14.7–14.9bn** ($13,256m → $14,923m → $14,747m): the business still generates cash, but far less of its revenue is turning into profit.
- Assets and liabilities both grew ~13% a year; equity rose to $82,865m and liabilities/equity stayed near 0.66 — the lowest leverage of the three.

### Apple: the largest, with a 2025 recovery
- Revenue grew **2.0% in 2024** and **6.4% in 2025** ($383,285m → $391,035m → $416,161m) — the biggest revenue base of the three.
- Net income dipped **3.4% in 2024** then rose **19.5% in 2025** to $112,010m; the net margin went **25.3% → 24.0% → 26.9%**, and return on assets reached 31.2% in 2025, the highest of the three.
- Operating cash flow stayed strong but dipped in 2025: $110,543m → $118,254m → $111,482m.
- Liabilities **fell 7.3% in 2025** while assets were roughly flat, so equity jumped to **$73,733m** and liabilities/equity fell from 5.41 to 3.87 — still the highest leverage of the three, but improving.

### Comparison
| | Microsoft | Tesla | Apple |
|---|---|---|---|
| Revenue trend | Strong growth both years | Flat, then falling | Slow, then faster growth |
| Net margin 2025 | 36.1% (highest) | 4.1% (lowest) | 26.9% |
| Cash flow 2025 | $136,162m (highest, still rising) | $14,747m (stable) | $111,482m (dipped) |
| Leverage (L/E) 2025 | 0.80 | 0.66 (lowest) | 3.87 (highest, improving) |

The three companies tell three different stories: Microsoft is growth with margin expansion, Apple is scale with a profit recovery and deleveraging, and Tesla is a margin collapse with cash flow resilience.
"""))

cells.append(nbf.v4.new_markdown_cell("""## Implications for the AI chatbot

An investor-facing chatbot built on this data must be able to answer:

1. **Trend questions** — "How has Microsoft's revenue grown?" or "Why did Tesla's profit fall while its cash flow stayed flat?" It needs the year-on-year figures above, not just the latest year.
2. **Margin questions** — "Which company is most profitable?" (Microsoft, 36.1% net margin in 2025) and "Why is Tesla's margin falling?" (revenue down, net income down much faster).
3. **Cash-flow questions** — "Which company generates the most cash?" (Microsoft, $136,162m in 2025) and "Is Apple's cash flow weakening?" (down 5.7% in 2025 after rising in 2024).
4. **Leverage questions** — "Which company carries the most debt relative to equity?" (Apple, 3.87x in 2025, though improving from 5.41x) versus Tesla (0.66x, the most conservative balance sheet).
5. **Comparison questions** — the bot must compare across companies on the same metric and year, and say plainly when the stories differ (e.g. Tesla's profit vs cash-flow divergence).
6. **Precision questions** — it must state units ($ millions), fiscal-year differences (Microsoft June, Apple September, Tesla December) and cite the exact 10-K filing for every figure, and it must flag that figures are as-reported, not adjusted.
"""))

cells.append(nbf.v4.new_markdown_cell("""## Sources — 10-K filings (SEC EDGAR)

- **Microsoft 10-K FY2025**, filed 2025-07-30 — accession 0000950170-25-100235
- **Microsoft 10-K FY2024**, filed 2024-07-30 — accession 0000950170-24-087843
- **Tesla 10-K 2025**, filed 2026-01-29 — accession 0001628280-26-003952
- **Tesla 10-K 2024**, filed 2025-01-30 — accession 0001628280-25-003063
- **Apple 10-K FY2025**, filed 2025-10-31 — accession 0000320193-25-000079
- **Apple 10-K FY2024**, filed 2024-10-31 — accession 0000320193-24-000123
"""))

nb.cells = cells
out = "/home/hatch/workspace/forage-bcg/BCG_GenAI_Task1_Data_Extraction_and_Initial_Analysis.ipynb"
import os
os.makedirs("/home/hatch/workspace/forage-bcg", exist_ok=True)
nbf.write(nb, out)
print("saved", out, "cells:", len(cells))
