#!/usr/bin/env python3
"""Build Tata Data Visualisation Task 3 deliverables from the cleaned dataset.

Outputs (in ~/workspace/forage-tata-viz/):
  - data-visuals.xlsx  (4 tabs Q1-Q4, native openpyxl charts)
  - data-visuals.csv   (upload file: 4 labelled sections)
  - task3-findings.md  (numbers, sources, cleaning, caveats)

Cleaning (per the task): Quantity >= 1 AND UnitPrice >= 0 (GBP).
Service charges (DOTCOM POSTAGE, POSTAGE, Manual) are excluded from
"top products" lists. UK is excluded from Q2 and Q4 per the Visuals Hints PDF.
"""
import csv
import json
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE = "/home/hatch/workspace/forage-tata-viz"
SERVICE = {"DOTCOM POSTAGE", "POSTAGE", "Manual"}
GBP = '£#,##0.00'
INTF = '#,##0'

df = pd.read_excel(f"{BASE}/Online Retail.xlsx", sheet_name="Online Retail")
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
n0 = len(df)
removed_qty = int((df["Quantity"] < 1).sum())
removed_price = int((df["UnitPrice"] < 0).sum())
clean = df[(df["Quantity"] >= 1) & (df["UnitPrice"] >= 0)].copy()
n_clean = len(clean)
zero_price_rows = int((clean["UnitPrice"] == 0).sum())
dup_rows = int(clean.duplicated().sum())
dup_rev = round(float(clean[clean.duplicated(keep="first")]["Revenue"].sum()), 2)
clean_total = round(float(clean["Revenue"].sum()), 2)
print(f"rows {n0} -> clean {n_clean} (removed qty<1: {removed_qty}, price<0: {removed_price})")
print(f"clean total revenue £{clean_total:,.2f}; zero-price rows kept: {zero_price_rows}; exact-duplicate rows kept: {dup_rows} (£{dup_rev:,.2f})")

# ---------------- Q1: monthly revenue 2011 ----------------
d2011 = clean[clean["InvoiceDate"].dt.year == 2011].copy()
d2011["Month"] = d2011["InvoiceDate"].dt.to_period("M").astype(str)
q1 = d2011.groupby("Month")["Revenue"].sum().round(2)
months = [f"2011-{m:02d}" for m in range(1, 13)]
q1_vals = [round(float(q1.get(m, 0.0)), 2) for m in months]
rev_2011 = round(sum(q1_vals), 2)
peak_month = months[q1_vals.index(max(q1_vals))]
print(f"Q1 2011 total £{rev_2011:,.2f}; peak {peak_month} £{max(q1_vals):,.2f}")

# ---------------- Q2: top 10 countries excl UK ----------------
c = clean.groupby("Country").agg(Revenue=("Revenue", "sum"), Units=("Quantity", "sum"))
uk_rev = round(float(c.loc["United Kingdom", "Revenue"]), 2)
uk_units = int(c.loc["United Kingdom", "Units"])
top10 = c.drop(index="United Kingdom").sort_values("Revenue", ascending=False).head(10)
q2_countries = list(top10.index)
q2_rev = [round(float(v), 2) for v in top10["Revenue"]]
q2_units = [int(v) for v in top10["Units"]]

# stacked composition: top 5 genuine products across the top-10-excl-UK set
sub = clean[(clean["Country"].isin(q2_countries))
            & (~clean["Description"].isin(SERVICE))
            & (clean["Description"].notna())].copy()
sub["Description"] = sub["Description"].str.strip()
prod = sub.groupby("Description")["Revenue"].sum().sort_values(ascending=False)
top5_products = [p for p in prod.head(5).index]
# per-country split by top-5 products + Other.
# "Other" = country total minus the top-5 products, so it also holds service
# charges (DOTCOM POSTAGE / POSTAGE / Manual) and rows with no description —
# this makes each stacked bar sum exactly to the country's total revenue.
stack_rows = []
for country, ctotal in zip(q2_countries, q2_rev):
    s = sub[sub["Country"] == country]
    vals = [round(float(s[s["Description"] == p]["Revenue"].sum()), 2) for p in top5_products]
    other = round(ctotal - sum(vals), 2)
    stack_rows.append(vals + [other])
stack_totals = [round(sum(r), 2) for r in stack_rows]
assert stack_totals == q2_rev, f"stack totals {stack_totals} != q2 revenues {q2_rev}"

# per-country top 3 genuine products
per_country_top3 = {}
for country in q2_countries:
    s = clean[(clean["Country"] == country) & (~clean["Description"].isin(SERVICE))
              & (clean["Description"].notna())].copy()
    s["Description"] = s["Description"].str.strip()
    g = s.groupby("Description")["Revenue"].sum().sort_values(ascending=False).head(3)
    per_country_top3[country] = [(k, round(float(v), 2)) for k, v in g.items()]

# ---------------- Q3: top 10 customers ----------------
cust = (clean[clean["CustomerID"].notna()]
        .groupby("CustomerID")["Revenue"].sum()
        .sort_values(ascending=False).head(10).round(2))
q3_ids = [int(k) for k in cust.index]
q3_rev = [round(float(v), 2) for v in cust.values]

# ---------------- Q4: units by country excl UK ----------------
units = clean.groupby("Country")["Quantity"].sum().sort_values(ascending=False)
q4 = units.drop(index="United Kingdom").head(10)
q4_countries = list(q4.index)
q4_units = [int(v) for v in q4.values]
q4_rev = [round(float(c.loc[ct, "Revenue"]), 2) for ct in q4_countries]
# top-3 products per Q4 country (same country set as Q2, ordered by units)
q4_top3 = {ct: per_country_top3[ct] for ct in q4_countries}

# save aggregates for verification step
json.dump({
    "n0": n0, "n_clean": n_clean, "removed_qty": removed_qty, "removed_price": removed_price,
    "zero_price_rows": zero_price_rows, "dup_rows": dup_rows, "dup_rev": dup_rev,
    "clean_total": clean_total, "rev_2011": rev_2011, "peak_month": peak_month,
    "uk_rev": uk_rev, "uk_units": uk_units,
    "q1": dict(zip(months, q1_vals)),
    "q2": [{"country": ct, "revenue": r, "units": u} for ct, r, u in zip(q2_countries, q2_rev, q2_units)],
    "q2_top5": top5_products,
    "q2_stack": stack_rows,
    "q2_top3": per_country_top3,
    "q3": [{"customer_id": i, "revenue": r} for i, r in zip(q3_ids, q3_rev)],
    "q4": [{"country": ct, "units": u, "revenue": r} for ct, u, r in zip(q4_countries, q4_units, q4_rev)],
}, open(f"{BASE}/task3_aggregates.json", "w"), indent=2)

# ---------------- Workbook ----------------
TITLE_FONT = Font(bold=True, size=13)
NOTE_FONT = Font(italic=True, size=10)
HDR_FILL = PatternFill("solid", fgColor="1F4E79")
HDR_FONT = Font(bold=True, color="FFFFFF", size=11)
TOT_FONT = Font(bold=True, size=11)

def setup_sheet(ws, title, note, headers, widths):
    ws["A1"] = title
    ws["A1"].font = TITLE_FONT
    ws["A2"] = note
    ws["A2"].font = NOTE_FONT
    ws.merge_cells("A2:D2")
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 45
    for j, h in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=j, value=h)
        cell.fill = HDR_FILL
        cell.font = HDR_FONT
    for j, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(j)].width = w
    return 4  # header row

wb = Workbook()

# ---- Q1 ----
ws = wb.active
ws.title = "Q1"
r = setup_sheet(
    ws,
    "Q1 — Monthly revenue, 2011 only (GBP)",
    "Revenue = Quantity × UnitPrice, cleaned (Quantity ≥ 1, UnitPrice ≥ 0). "
    "December 2011 is only 1–9 Dec (8 trading days) — NOT a full month.",
    ["Month", "Revenue (GBP)"], [14, 20])
for i, (m, v) in enumerate(zip(months, q1_vals)):
    ws.cell(row=5 + i, column=1, value=m)
    c_ = ws.cell(row=5 + i, column=2, value=v)
    c_.number_format = GBP
tr = 5 + len(months)
ws.cell(row=tr, column=1, value="Total 2011").font = TOT_FONT
tot = ws.cell(row=tr, column=2, value=rev_2011)
tot.number_format = GBP
tot.font = TOT_FONT
line = LineChart()
line.title = "Monthly revenue, 2011 (GBP)"
line.style = 2
line.y_axis.title = "Revenue (GBP)"
line.x_axis.title = "Month"
line.y_axis.number_format = '£#,##0'
line.height = 8
line.width = 16
line.legend = None
line.add_data(Reference(ws, min_col=2, min_row=4, max_row=16), titles_from_data=True)
line.set_categories(Reference(ws, min_col=1, min_row=5, max_row=16))
line.shape = 4
ws.add_chart(line, "A19")

# ---- Q2 ----
ws2 = wb.create_sheet("Q2")
r = setup_sheet(
    ws2,
    "Q2 — Top 10 countries by revenue, excluding United Kingdom (GBP)",
    "Per the Visuals Hints: top 10 by revenue, UK excluded "
    f"(UK = £{uk_rev:,.2f}, {uk_rev / clean_total * 100:.2f}% of revenue). Cleaned data.",
    ["Country", "Revenue (GBP)", "Units sold"], [24, 18, 16])
for i, (ct, rv, un) in enumerate(zip(q2_countries, q2_rev, q2_units)):
    ws2.cell(row=5 + i, column=1, value=ct)
    c_ = ws2.cell(row=5 + i, column=2, value=rv); c_.number_format = GBP
    c_ = ws2.cell(row=5 + i, column=3, value=un); c_.number_format = INTF
tr2 = 5 + len(q2_countries)
ws2.cell(row=tr2, column=1, value="Total (top 10)").font = TOT_FONT
t_ = ws2.cell(row=tr2, column=2, value=round(sum(q2_rev), 2)); t_.number_format = GBP; t_.font = TOT_FONT
t_ = ws2.cell(row=tr2, column=3, value=sum(q2_units)); t_.number_format = INTF; t_.font = TOT_FONT

# Side-by-side bar (per Visuals Hints): one clustered chart, two bars per
# country — revenue and units sold. Both measures are the same order of
# magnitude (£37k–£285k vs 23k–201k units), so one shared axis reads clearly;
# the legend states which bar is which. (A dual-axis combo overlays the bars
# instead of placing them side by side, so it is not used.)
b_side = BarChart()
b_side.type = "col"
b_side.title = "Top 10 countries (excl. UK): revenue vs units"
b_side.y_axis.title = "Revenue (GBP) / Units sold"
b_side.x_axis.title = "Country"
b_side.y_axis.number_format = '#,##0'
b_side.height = 8
b_side.width = 16
b_side.legend.position = "b"
b_side.add_data(Reference(ws2, min_col=2, min_row=4, max_row=14), titles_from_data=True)
b_side.add_data(Reference(ws2, min_col=3, min_row=4, max_row=14), titles_from_data=True)
b_side.set_categories(Reference(ws2, min_col=1, min_row=5, max_row=14))
ws2.add_chart(b_side, "A17")

# stacked composition table (short display names; full names in the CSV + findings)
SHORT_NAMES = {
    "REGENCY CAKESTAND 3 TIER": "Regency Cakestand",
    "RABBIT NIGHT LIGHT": "Rabbit Night Light",
    "ROUND SNACK BOXES SET OF4 WOODLAND": "Snack Boxes Woodland",
    "SPACEBOY LUNCH BOX": "Spaceboy Lunch Box",
    "ROUND SNACK BOXES SET OF 4 FRUITS": "Snack Boxes Fruits",
}
short5 = [SHORT_NAMES.get(p, p.title()) for p in top5_products]
sr = 34
ws2.cell(row=sr, column=1, value="Revenue composition — top 5 products per country (GBP)").font = TITLE_FONT
ws2.merge_cells(start_row=sr, start_column=1, end_row=sr, end_column=8)
stack_headers = ["Country"] + short5 + ["All other products", "Total"]
for j, h in enumerate(stack_headers, start=1):
    cell = ws2.cell(row=sr + 1, column=j, value=h)
    cell.fill = HDR_FILL
    cell.font = HDR_FONT
    cell.alignment = Alignment(wrap_text=True, vertical="center")
ws2.row_dimensions[sr + 1].height = 30
for i, ct in enumerate(q2_countries):
    ws2.cell(row=sr + 2 + i, column=1, value=ct)
    for j, v in enumerate(stack_rows[i], start=2):
        c_ = ws2.cell(row=sr + 2 + i, column=j, value=v); c_.number_format = GBP
    t_ = ws2.cell(row=sr + 2 + i, column=8, value=stack_totals[i]); t_.number_format = GBP; t_.font = TOT_FONT
for col_letter in ["D", "E", "F", "G", "H"]:
    ws2.column_dimensions[col_letter].width = 20
stack = BarChart()
stack.type = "col"
stack.grouping = "stacked"
stack.overlap = 100
stack.title = "Top 10 countries (excl. UK): revenue by product"
stack.y_axis.title = "Revenue (GBP)"
stack.x_axis.title = "Country"
stack.y_axis.number_format = '£#,##0'
stack.height = 8
stack.width = 16
stack.legend.position = "b"
stack.add_data(Reference(ws2, min_col=2, min_row=sr + 1, max_row=sr + 11, max_col=7), titles_from_data=True)
stack.set_categories(Reference(ws2, min_col=1, min_row=sr + 2, max_row=sr + 11))
ws2.add_chart(stack, "A47")

# per-country top 3 products table
tr3 = 64
ws2.cell(row=tr3, column=1, value="Top 3 genuine products per country (GBP)").font = TITLE_FONT
ws2.merge_cells(start_row=tr3, start_column=1, end_row=tr3, end_column=7)
for j, h in enumerate(["Country", "#1 product", "Revenue (GBP)", "#2 product", "Revenue (GBP)", "#3 product", "Revenue (GBP)"], start=1):
    cell = ws2.cell(row=tr3 + 1, column=j, value=h)
    cell.fill = HDR_FILL
    cell.font = HDR_FONT
for i, ct in enumerate(q2_countries):
    ws2.cell(row=tr3 + 2 + i, column=1, value=ct)
    for k, (pname, pval) in enumerate(per_country_top3[ct]):
        ws2.cell(row=tr3 + 2 + i, column=2 + 2 * k, value=pname)
        c_ = ws2.cell(row=tr3 + 2 + i, column=3 + 2 * k, value=pval); c_.number_format = GBP
for col_letter in ["B", "D", "F"]:
    ws2.column_dimensions[col_letter].width = 32
for col_letter in ["C", "E", "G"]:
    ws2.column_dimensions[col_letter].width = 14

# ---- Q3 ----
ws3 = wb.create_sheet("Q3")
r = setup_sheet(
    ws3,
    "Q3 — Top 10 customers by revenue (GBP)",
    "Customers with no CustomerID excluded (133,359 cleaned rows, 25.11%). Sorted greatest first.",
    ["Rank", "CustomerID", "Revenue (GBP)"], [8, 16, 20])
for i, (cid, rv) in enumerate(zip(q3_ids, q3_rev)):
    ws3.cell(row=5 + i, column=1, value=i + 1)
    ws3.cell(row=5 + i, column=2, value=cid)
    c_ = ws3.cell(row=5 + i, column=3, value=rv); c_.number_format = GBP
col = BarChart()
col.type = "col"
col.title = "Top 10 customers by revenue (GBP)"
col.y_axis.title = "Revenue (GBP)"
col.x_axis.title = "CustomerID"
col.y_axis.number_format = '£#,##0'
col.height = 8
col.width = 16
col.legend = None
col.add_data(Reference(ws3, min_col=3, min_row=4, max_row=14), titles_from_data=True)
col.set_categories(Reference(ws3, min_col=2, min_row=5, max_row=14))
ws3.add_chart(col, "A17")

# ---- Q4 ----
ws4 = wb.create_sheet("Q4")
r = setup_sheet(
    ws4,
    "Q4 — Product demand by country (units sold)",
    "Map chart not possible in a spreadsheet — units sold by country + top-3 products below. UK excluded.",
    ["Country", "Units sold", "Revenue (GBP)"], [24, 16, 18])
for i, (ct, un, rv) in enumerate(zip(q4_countries, q4_units, q4_rev)):
    ws4.cell(row=5 + i, column=1, value=ct)
    c_ = ws4.cell(row=5 + i, column=2, value=un); c_.number_format = INTF
    c_ = ws4.cell(row=5 + i, column=3, value=rv); c_.number_format = GBP
bar4 = BarChart()
bar4.type = "col"
bar4.title = "Units sold by country, excluding UK"
bar4.y_axis.title = "Units sold"
bar4.x_axis.title = "Country"
bar4.y_axis.number_format = '#,##0'
bar4.height = 8
bar4.width = 16
bar4.legend = None
bar4.add_data(Reference(ws4, min_col=2, min_row=4, max_row=14), titles_from_data=True)
bar4.set_categories(Reference(ws4, min_col=1, min_row=5, max_row=14))
ws4.add_chart(bar4, "A17")

tr4 = 34
ws4.cell(row=tr4, column=1, value="Top 3 genuine products per country (GBP)").font = TITLE_FONT
ws4.merge_cells(start_row=tr4, start_column=1, end_row=tr4, end_column=7)
for j, h in enumerate(["Country", "#1 product", "Revenue (GBP)", "#2 product", "Revenue (GBP)", "#3 product", "Revenue (GBP)"], start=1):
    cell = ws4.cell(row=tr4 + 1, column=j, value=h)
    cell.fill = HDR_FILL
    cell.font = HDR_FONT
for i, ct in enumerate(q4_countries):
    ws4.cell(row=tr4 + 2 + i, column=1, value=ct)
    for k, (pname, pval) in enumerate(q4_top3[ct]):
        ws4.cell(row=tr4 + 2 + i, column=2 + 2 * k, value=pname)
        c_ = ws4.cell(row=tr4 + 2 + i, column=3 + 2 * k, value=pval); c_.number_format = GBP
ws4.column_dimensions["B"].width = 34
ws4.column_dimensions["D"].width = 34
ws4.column_dimensions["F"].width = 34

wb.save(f"{BASE}/data-visuals.xlsx")
print("saved data-visuals.xlsx")

# ---------------- CSV (upload file) ----------------
with open(f"{BASE}/data-visuals.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Q1 — Monthly revenue 2011 (GBP)"])
    w.writerow(["Month", "Revenue (GBP)"])
    for m, v in zip(months, q1_vals):
        w.writerow([m, f"{v:.2f}"])
    w.writerow(["Total 2011", f"{rev_2011:.2f}"])
    w.writerow(["Note: December 2011 covers only 1-9 Dec 2011 (8 trading days) — not a full month."])
    w.writerow([])
    w.writerow(["Q2 — Top 10 countries by revenue, excluding United Kingdom (GBP)"])
    w.writerow(["Note: UK excluded per the Visuals Hints (UK revenue GBP 9025222.08)."])
    w.writerow(["Country", "Revenue (GBP)", "Units sold"])
    for ct, rv, un in zip(q2_countries, q2_rev, q2_units):
        w.writerow([ct, f"{rv:.2f}", un])
    w.writerow(["Total (top 10 excl. UK)", f"{round(sum(q2_rev), 2):.2f}", sum(q2_units)])
    w.writerow([])
    w.writerow(["Q2 — Revenue composition: top 5 products per country (GBP)"])
    w.writerow(["Country"] + top5_products + ["All other products", "Total"])
    for ct, row, tot in zip(q2_countries, stack_rows, stack_totals):
        w.writerow([ct] + [f"{v:.2f}" for v in row] + [f"{tot:.2f}"])
    w.writerow([])
    w.writerow(["Q2 — Top 3 genuine products per country (GBP)"])
    w.writerow(["Country", "Top 1 product", "Revenue (GBP)", "Top 2 product", "Revenue (GBP)", "Top 3 product", "Revenue (GBP)"])
    for ct in q2_countries:
        row = [ct]
        for pname, pval in per_country_top3[ct]:
            row += [pname, f"{pval:.2f}"]
        w.writerow(row)
    w.writerow([])
    w.writerow(["Q3 — Top 10 customers by revenue (GBP)"])
    w.writerow(["Note: customers with no CustomerID excluded (133359 cleaned rows)."])
    w.writerow(["Rank", "CustomerID", "Revenue (GBP)"])
    for i, (cid, rv) in enumerate(zip(q3_ids, q3_rev), start=1):
        w.writerow([i, cid, f"{rv:.2f}"])
    w.writerow([])
    w.writerow(["Q4 — Units sold by country, excluding United Kingdom"])
    w.writerow(["Country", "Units sold", "Revenue (GBP)"])
    for ct, un, rv in zip(q4_countries, q4_units, q4_rev):
        w.writerow([ct, un, f"{rv:.2f}"])
    w.writerow([])
    w.writerow(["Q4 — Top 3 genuine products per country (GBP)"])
    w.writerow(["Country", "Top 1 product", "Revenue (GBP)", "Top 2 product", "Revenue (GBP)", "Top 3 product", "Revenue (GBP)"])
    for ct in q4_countries:
        row = [ct]
        for pname, pval in q4_top3[ct]:
            row += [pname, f"{pval:.2f}"]
        w.writerow(row)
print("saved data-visuals.csv")
