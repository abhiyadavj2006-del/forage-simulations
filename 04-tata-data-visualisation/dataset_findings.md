# Tata Data Visualisation — Task 1: Dataset Findings
## File: Online Retail.xlsx (UCI Online Retail, Chen, Liang Sain & Guo 2012)

Profile computed with pandas (`pd.read_excel`, sheet "Online Retail"). Currency is GBP (£) — the retailer is UK-based.

## 1. Shape and columns

- **541,909 rows × 8 columns**, one sheet ("Online Retail").
- Columns: `InvoiceNo` (transaction/invoice number; "C" prefix = cancellation), `StockCode` (product code), `Description` (product name), `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
- **No age, gender, marketing-channel or ad-spend columns exist** — questions must not ask about them.
- **Date range: 1 Dec 2010 – 9 Dec 2011** (13 calendar months; Dec 2011 is a partial month — only 9 days — so its revenue is not comparable to full months).
- **38 countries.** United Kingdom dominates: 495,478 rows = **91.43% of all rows**.

## 2. Missing values and anomalies

- **CustomerID missing on 135,080 rows (24.93%)** — a quarter of all transactions cannot be linked to a customer. Guest transactions: 134,697 rows, 3,528 invoices, **£1,733,152.52 = 16.28% of revenue** (non-cancelled).
- **Description missing on 1,454 rows.**
- **Cancelled transactions: 9,288 rows** with InvoiceNo starting with "C"; **10,624 rows have negative Quantity** (returns/cancellations); cancelled rows total **−£896,812.49**.
- **2,517 rows have zero or negative UnitPrice** (free items / price adjustments).
- **5,268 exact duplicate rows.**
- **Service charges, not products:** the top revenue line is "DOTCOM POSTAGE" (£206,248.77), followed by "POSTAGE" and "Manual" — service-charge StockCodes (DOT, POST, M, etc.) total **£369,676.92** and must be excluded from any "top products" analysis. Top genuine product: "REGENCY CAKESTAND 3 TIER" (£174,484.74), then "PAPER CRAFT, LITTLE BIRDIE" (£168,469.60).
- **4,070 unique StockCodes / 4,223 unique descriptions** (descriptions > codes: same code sometimes carries different text).
- **25,900 unique invoices; 4,372 unique customers** (4,339 with at least one non-cancelled invoice).
- **Median 133 items per invoice** — unusually high, suggesting many bulk/wholesale buyers; one customer placed **210 invoices** in the year.

## 3. Revenue (Quantity × UnitPrice)

- **Total revenue excluding cancellations: £10,644,560.42.**
- Total revenue including all rows (cancellations netted off): £9,747,747.93.
- **United Kingdom share of revenue: 84.58%; top 5 countries: 94.04%; non-UK revenue: 15.42%.**
- **Average order value (per invoice, excl. cancellations): £482.44.**

## 4. Customers — repeat behaviour

- **Customers with more than one invoice: 2,845 of 4,339 = 65.57%.**
- **One-time buyers: 1,494 of 4,339 = 34.43%.**
- **Revenue from repeat customers: 93.08%** of identified-customer revenue.
- **Average invoices per identified customer: 4.27** (median 2.0).
- **Top 10 customers = 17.26% of revenue; top 100 customers = 40.54%.** Top customer (ID 14646): £280,206.02.

## 5. Monthly pattern / seasonality

Monthly revenue (excl. cancellations, £):

| Month | Revenue |
|---|---|
| 2010-12 | 823,746 |
| 2011-01 | 691,365 |
| 2011-02 | 523,632 |
| 2011-03 | 717,639 |
| 2011-04 | 537,809 |
| 2011-05 | 770,536 |
| 2011-06 | 761,740 |
| 2011-07 | 719,221 |
| 2011-08 | 737,014 |
| 2011-09 | 1,058,590 |
| 2011-10 | 1,154,979 |
| 2011-11 | 1,509,496 |
| 2011-12 (9 days) | 638,793 |

- **Clear pre-Christmas peak:** November 2011 (£1,509,496) is **2.88× February 2011** (£523,632, the lowest full month); revenue climbs steadily from September.
- **February and April are the weakest full months** (£523,632 and £537,809).

## 6. What the questions in task1-questions.txt are grounded on

- CEO Q1 → UK 84.58% revenue share, 38 countries.
- CEO Q2 → monthly table above (Nov peak 2.88× Feb low).
- CEO Q3 → top genuine products (Regency Cakestand £174,485; Paper Craft Little Birdie £168,470), after excluding postage/manual charges.
- CEO Q4 → top 100 customers = 40.54% of revenue; top customer £280,206.
- CMO Q1 → 65.57% repeat customers, 93.08% of revenue from repeat customers, avg 4.27 invoices per customer.
- CMO Q2 → 34.43% one-time buyers (1,494 of 4,339).
- CMO Q3 → guest transactions = 16.28% of revenue, 3,528 invoices with no CustomerID.
- CMO Q4 → AOV by country (computable from InvoiceNo + Country + Revenue); non-UK revenue only 15.42% despite 37 non-UK countries.
