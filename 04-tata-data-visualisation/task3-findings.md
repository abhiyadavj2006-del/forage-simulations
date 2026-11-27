# Tata Data Visualisation — Task 3: Creating Effective Visuals — Findings

Source dataset: `Online Retail.xlsx` (UCI Online Retail, Chen et al. 2012), 541,909 rows × 8 columns,
1 Dec 2010 – 9 Dec 2011, currency GBP. Profiled in `dataset_findings.md`.
Guidance followed: `Visuals Hints.pdf` and `Resources - Tableau and Power BI.pdf` (Forage CDN).
All figures below come from the cleaned dataset — no invented numbers.

## 1. Data cleaning (mandatory, per the task)

| Step | Rows |
|---|---|
| Original dataset | 541,909 |
| Removed: Quantity < 1 (returns / cancellations) | −10,624 |
| Removed: UnitPrice < 0 (price adjustments) | −2 |
| **Cleaned dataset used for all visuals** | **531,283** |

- Revenue = Quantity × UnitPrice. **Cleaned total revenue: £10,666,684.54.**
- The quantity rule removed all 9,288 cancelled invoices (InvoiceNo starting with “C”) plus
  1,336 non-cancelled rows with negative quantity (returns). That is why the cleaned total
  (£10,666,684.54) is £22,124.12 higher than the profile's “excluding cancellations” total
  (£10,644,560.42): the profile still counted those 1,336 negative-quantity returns.
- Kept, per the task's stated rules: 1,179 rows with UnitPrice = 0 (they contribute £0 revenue).
- Kept: 5,231 exact-duplicate rows (£24,573.74 revenue) — removing duplicates was
  not part of the instructed cleanup, and identical lines can be genuine repeat order lines.
- Service charges are NOT products and are excluded from every “top products” list:
  DOTCOM POSTAGE £206,248.77, POSTAGE £78,101.88, Manual £78,112.82 (cleaned totals).
  Top genuine product overall: REGENCY CAKESTAND 3 TIER £174,484.74,
  then PAPER CRAFT, LITTLE BIRDIE £168,469.60.

## 2. Q1 — Monthly revenue, 2011 only (line chart)

| Month | Revenue (GBP) |
|---|---|
| 2011-01 | £691,364.56 |
| 2011-02 | £523,631.89 |
| 2011-03 | £717,639.36 |
| 2011-04 | £537,808.62 |
| 2011-05 | £770,536.02 |
| 2011-06 | £761,739.90 |
| 2011-07 | £719,221.19 |
| 2011-08 | £759,138.38 |
| 2011-09 | £1,058,590.17 |
| 2011-10 | £1,154,979.30 |
| 2011-11 | £1,509,496.33 |
| 2011-12 | £638,792.68 |
| **Total 2011** | **£9,842,938.40** |

- **Peak month: November 2011, £1,509,496.33** — 2.88× February 2011 (£523,631.89, the weakest full month).
- Weakest full months: February £523,631.89 and April £537,808.62.
- Pattern: revenue climbs steadily from September (£1,058,590.17) through October (£1,154,979.30)
  to the November peak — a pre-Christmas surge. This is the seasonal trend to use when
  forecasting next year: expect the same Sep–Nov climb and a Feb/Apr dip.
- **CRITICAL CAVEAT — December 2011 is NOT a full month.** The dataset ends 9 Dec 2011; only
  8 trading days are present (1, 2, 4, 5, 6, 7, 8, 9 Dec). Its £638,792.68 must not be read as
  a December collapse — annualised it would be far above November. The chart and tab flag this.

## 3. Q2 — Top 10 countries by revenue, excluding UK (side-by-side + stacked bar)

- UK excluded per the Visuals Hints: UK revenue is £9,025,222.08 — 84.61% of cleaned
  revenue — so including it would hide every other country.

| Country | Revenue (GBP) | Units sold |
|---|---|---|
| Netherlands | £285,446.34 | 200,937 |
| EIRE | £283,453.96 | 147,447 |
| Germany | £228,867.14 | 119,263 |
| France | £209,715.11 | 112,104 |
| Australia | £138,521.31 | 84,209 |
| Spain | £61,577.11 | 27,951 |
| Switzerland | £57,089.90 | 30,630 |
| Belgium | £41,196.34 | 23,237 |
| Sweden | £38,378.33 | 36,083 |
| Japan | £37,416.37 | 26,016 |
| **Top 10 total (excl. UK)** | **£1,381,661.91** | **807,877** |

- The top 10 non-UK countries are only 12.95% of cleaned revenue; the UK alone is 84.61%.
- Netherlands (£285,446.34) and EIRE (£283,453.96) are nearly tied at the top; then a clear gap
  to Germany (£228,867.14) and France (£209,715.11). Australia (£138,521.31) is the only other
  country above £100k; the remaining five are all below £62k.
- The two bars per country (revenue and units) track each other closely: the Netherlands also
  leads on units (200,937), so its lead is volume-driven, not price-driven.

Top 5 genuine products across these 10 countries (stacked chart segments):

| Product | Revenue in top-10 countries (GBP) |
|---|---|
| REGENCY CAKESTAND 3 TIER | £28,440.00 |
| RABBIT NIGHT LIGHT | £27,920.00 |
| ROUND SNACK BOXES SET OF4 WOODLAND | £17,166.85 |
| SPACEBOY LUNCH BOX | £13,956.00 |
| ROUND SNACK BOXES SET OF 4 FRUITS | £11,892.75 |

- “All other products” in the stacked chart also holds the service charges and rows with no
  description, so every stacked bar sums exactly to its country's total revenue.

Top 3 genuine products per country:

- **Netherlands:** RABBIT NIGHT LIGHT £9,568.48; ROUND SNACK BOXES SET OF4 WOODLAND £7,991.40; SPACEBOY LUNCH BOX £7,485.60
- **EIRE:** REGENCY CAKESTAND 3 TIER £7,844.25; CARRIAGE £5,240.00; 3 TIER CAKE TIN RED AND CREAM £4,265.55
- **Germany:** REGENCY CAKESTAND 3 TIER £9,061.95; ROUND SNACK BOXES SET OF4 WOODLAND £3,598.95; ROUND SNACK BOXES SET OF 4 FRUITS £1,982.40
- **France:** RABBIT NIGHT LIGHT £7,277.20; REGENCY CAKESTAND 3 TIER £2,816.85; RED TOADSTOOL LED NIGHT LIGHT £2,169.75
- **Australia:** RABBIT NIGHT LIGHT £3,375.84; SET OF 6 SPICE TINS PANTRY DESIGN £2,082.00; RED TOADSTOOL LED NIGHT LIGHT £1,987.20
- **Spain:** CHILDRENS CUTLERY POLKADOT PINK £2,737.35; CHILDRENS CUTLERY POLKADOT BLUE £2,450.75; REGENCY CAKESTAND 3 TIER £2,049.00
- **Switzerland:** ROUND SNACK BOXES SET OF4 WOODLAND £1,300.80; PLASTERS IN TIN WOODLAND ANIMALS £977.55; REGENCY CAKESTAND 3 TIER £924.15
- **Belgium:** ROUND SNACK BOXES SET OF4 WOODLAND £1,181.40; DOLLY GIRL LUNCH BOX £643.80; SPACEBOY LUNCH BOX £643.80
- **Sweden:** MINI PAINT SET VINTAGE £1,895.40; SET OF 3 CAKE TINS PANTRY DESIGN £1,767.15; SET 40 HEART SHAPE PETIT FOUR CASES £1,240.80
- **Japan:** RABBIT NIGHT LIGHT £6,100.32; ROUND SNACK BOXES SET OF 4 FRUITS £3,812.10; RED SPOTTY BISCUIT TIN £858.00

## 4. Q3 — Top 10 customers by revenue (column chart)

| Rank | CustomerID | Revenue (GBP) |
|---|---|---|
| 1 | 14646 | £280,206.02 |
| 2 | 18102 | £259,657.30 |
| 3 | 17450 | £194,550.79 |
| 4 | 16446 | £168,472.50 |
| 5 | 14911 | £143,825.06 |
| 6 | 12415 | £124,914.53 |
| 7 | 14156 | £117,379.63 |
| 8 | 17511 | £91,062.38 |
| 9 | 16029 | £81,024.84 |
| 10 | 12346 | £77,183.60 |

- Top customer: **14646, £280,206.02**. Top 10 customers together: £1,538,276.65
  (14.42% of cleaned revenue) — revenue is concentrated in a small set of buyers.
- Customers with no CustomerID are excluded: 133,359 cleaned rows (25.11%) cannot be linked to
  a customer, so the chart understates true concentration.

## 5. Q4 — Product demand by country (bar chart + top products per country)

- A map chart is not possible in a spreadsheet, so demand is shown as units sold by country
  (bar chart) plus the top-3 products per country (table). UK excluded per the Visuals Hints
  (UK = 4,733,817 units).

| Country | Units sold | Revenue (GBP) |
|---|---|---|
| Netherlands | 200,937 | £285,446.34 |
| EIRE | 147,447 | £283,453.96 |
| Germany | 119,263 | £228,867.14 |
| France | 112,104 | £209,715.11 |
| Australia | 84,209 | £138,521.31 |
| Sweden | 36,083 | £38,378.33 |
| Switzerland | 30,630 | £57,089.90 |
| Spain | 27,951 | £61,577.11 |
| Japan | 26,016 | £37,416.37 |
| Belgium | 23,237 | £41,196.34 |

- Demand order by units matches the revenue order for the top 5 (Netherlands, EIRE, Germany,
  France, Australia). Sweden is 6th on units (36,083) but only 9th on revenue (£38,378.33) —
  it buys many low-priced items; Switzerland is the reverse (7th on units, 30,630, but 7th on
  revenue at £57,089.90, a higher average price per unit).
- Top products per country are the same table as Q2's per-country list (same 10 countries):
  RABBIT NIGHT LIGHT leads in the Netherlands, France, Australia and Japan;
  REGENCY CAKESTAND 3 TIER leads in EIRE and Germany.

## 6. Limitations — what the data cannot answer

- No age, gender, marketing-channel or ad-spend columns exist, so no question about them can
  be answered from this dataset.
- December 2011 is a 9-day partial month (see Q1 caveat).
- 25.11% of cleaned rows have no CustomerID, so all customer-level figures exclude a quarter
  of transactions.
- Exact duplicates (5,231 rows) were retained; removing them would lower revenue by £24,573.74,
  but the task's cleanup did not ask for it.

## 7. Files

- `data-visuals.xlsx` — workbook, tabs Q1–Q4, native charts (line, side-by-side bar, stacked bar, column, bar).
- `data-visuals.csv` — the upload file (CSV is allowed; XLSX/PDF are not). Same cleaned numbers,
  four labelled sections.
- `build_task3.py` — reproducible build script; `task3_aggregates.json` — the computed aggregates.
- Guidance read: `Visuals Hints.pdf`, `Resources - Tableau and Power BI.pdf`.
