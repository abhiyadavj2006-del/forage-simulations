# BCG GenAI — Task 2: AI-Powered Financial Chatbot

**Author:** Abhi Yadav

## What it does
A simple rule-based chatbot (`financial_chatbot.py`) that answers predefined
financial questions about **Microsoft, Tesla and Apple** for 2023–2025:
revenue, net income, total assets, total liabilities and operating cash flow,
plus year-on-year change questions and a highest-revenue comparison.

## How it works
- **Rule-based predefined-query matching — no machine learning.** The
  `simple_chatbot()` function matches keywords in the user's question
  (company + metric + year), looks the figure up in the `FINANCIAL_DATA`
  dictionary, and computes changes and comparisons from the data.
- All figures come from the Task 1 extraction (see `financial_data.csv`).
- Anything outside the predefined queries gets the reply:
  *"Sorry, I can only provide information on predefined queries."*

## How to run
```bash
python financial_chatbot.py            # interactive chat (type 'exit' to quit)
python financial_chatbot.py --test     # demo / test mode: answers every predefined query
```
Requires only Python 3 — standard library only, no packages to install.

## Predefined queries
1. What is Microsoft's total revenue in 2025?
2. What is Apple's total revenue in 2025?
3. What is Tesla's total revenue in 2025?
4. How has Microsoft's net income changed over the last year?
5. How has Apple's net income changed over the last year?
6. How has Tesla's net income changed over the last year?
7. Which company had the highest revenue in 2025?
8. What is Microsoft's operating cash flow in 2025?
9. What is Apple's operating cash flow in 2025?
10. What is Tesla's operating cash flow in 2025?

## Files
- `financial_chatbot.py` — the chatbot (standard library only).
- `financial_data.csv` — the same 2023–2025 data in CSV form.
- `test_results.txt` — actual output of `python financial_chatbot.py --test`.
- `README.md` — this file.

## Data sources (SEC EDGAR 10-K filings)
- Microsoft 10-K FY2025, filed 2025-07-30 (accession 0000950170-25-100235)
- Microsoft 10-K FY2024, filed 2024-07-30 (accession 0000950170-24-087843)
- Tesla 10-K 2025, filed 2026-01-29 (accession 0001628280-26-003952)
- Tesla 10-K 2024, filed 2025-01-30 (accession 0001628280-25-003063)
- Apple 10-K FY2025, filed 2025-10-31 (accession 0000320193-25-000079)
- Apple 10-K FY2024, filed 2024-10-31 (accession 0000320193-24-000123)

All figures are in $ millions, as reported. Fiscal years differ: Microsoft's
year ends 30 June, Apple's ends in late September, Tesla follows the
calendar year. Tesla net income is total net income.

## Limitations
- Only the predefined queries above are answered; free-form questions are
  not understood.
- Only 2023–2025 data for Microsoft, Tesla and Apple is included.
- No live data — figures are fixed to the 10-K filings listed above.
- This is a prototype for learning, not investment advice.
