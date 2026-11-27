"""BCG GenAI — Task 2: AI-powered financial chatbot (rule-based prototype).

Author: Abhi Yadav

A simple rule-based chatbot that answers predefined financial queries about
Microsoft, Tesla and Apple using 2023-2025 data extracted from their SEC
EDGAR 10-K filings. Standard library only — no machine learning, no live
data, no external APIs.

Run interactively:
    python financial_chatbot.py
Run the predefined-query demo / test mode:
    python financial_chatbot.py --test
"""

FINANCIAL_DATA = {
    "Microsoft": {
        # FY ending 30 June. All figures in $ millions.
        2023: {"revenue": 211915, "net_income": 72361,
               "total_assets": 411976, "total_liabilities": 205753,
               "operating_cash_flow": 87582},
        2024: {"revenue": 245122, "net_income": 88136,
               "total_assets": 512163, "total_liabilities": 243686,
               "operating_cash_flow": 118548},
        2025: {"revenue": 281724, "net_income": 101832,
               "total_assets": 619003, "total_liabilities": 275524,
               "operating_cash_flow": 136162},
    },
    "Tesla": {
        # Calendar year. All figures in $ millions.
        2023: {"revenue": 96773, "net_income": 14974,
               "total_assets": 106618, "total_liabilities": 43009,
               "operating_cash_flow": 13256},
        2024: {"revenue": 97690, "net_income": 7153,
               "total_assets": 122070, "total_liabilities": 48390,
               "operating_cash_flow": 14923},
        2025: {"revenue": 94827, "net_income": 3855,
               "total_assets": 137806, "total_liabilities": 54941,
               "operating_cash_flow": 14747},
    },
    "Apple": {
        # FY ending late September. All figures in $ millions.
        2023: {"revenue": 383285, "net_income": 96995,
               "total_assets": 352583, "total_liabilities": 290437,
               "operating_cash_flow": 110543},
        2024: {"revenue": 391035, "net_income": 93736,
               "total_assets": 364980, "total_liabilities": 308030,
               "operating_cash_flow": 118254},
        2025: {"revenue": 416161, "net_income": 112010,
               "total_assets": 359241, "total_liabilities": 285508,
               "operating_cash_flow": 111482},
    },
}

METRICS = {
    "revenue": ("revenue", "total revenue"),
    "net income": ("net_income", "net income"),
    "operating cash flow": ("operating_cash_flow", "operating cash flow"),
    "total assets": ("total_assets", "total assets"),
    "total liabilities": ("total_liabilities", "total liabilities"),
}

PREDEFINED_QUERIES = [
    "What is Microsoft's total revenue in 2025?",
    "What is Apple's total revenue in 2025?",
    "What is Tesla's total revenue in 2025?",
    "How has Microsoft's net income changed over the last year?",
    "How has Apple's net income changed over the last year?",
    "How has Tesla's net income changed over the last year?",
    "Which company had the highest revenue in 2025?",
    "What is Microsoft's operating cash flow in 2025?",
    "What is Apple's operating cash flow in 2025?",
    "What is Tesla's operating cash flow in 2025?",
]

UNKNOWN_REPLY = "Sorry, I can only provide information on predefined queries."


def fmt(value):
    """Format a $ millions figure, e.g. 281724 -> $281,724 million."""
    return "${:,} million".format(value)


def _find_company(text):
    for company in FINANCIAL_DATA:
        if company.lower() in text:
            return company
    return None


def _find_metric(text):
    for keyword, (key, label) in METRICS.items():
        if keyword in text:
            return key, label
    return None, None


def _find_year(text):
    for year in (2023, 2024, 2025):
        if str(year) in text:
            return year
    return None


def simple_chatbot(user_query):
    """Answer a predefined financial query using keyword matching.

    Matches company + metric + year, change-over-time questions, and the
    highest-revenue comparison. Anything else gets the standard reply.
    """
    text = user_query.lower()

    # Comparison: which company had the highest revenue in 2025?
    if "highest" in text and "revenue" in text:
        year = _find_year(text) or 2025
        ranked = sorted(
            FINANCIAL_DATA.items(),
            key=lambda item: item[1][year]["revenue"],
            reverse=True,
        )
        parts = ", ".join(
            "{} ({})".format(name, fmt(data[year]["revenue"]))
            for name, data in ranked[1:]
        )
        top_name, top_data = ranked[0]
        return "{} had the highest revenue in {} with {}, followed by {}.".format(
            top_name, year, fmt(top_data[year]["revenue"]), parts
        )

    company = _find_company(text)
    metric_key, metric_label = _find_metric(text)
    if company is None or metric_key is None:
        return UNKNOWN_REPLY

    # Change over the last year (2024 -> 2025) for a metric.
    if "changed" in text or "change" in text:
        latest, previous = 2025, 2024
        new = FINANCIAL_DATA[company][latest][metric_key]
        old = FINANCIAL_DATA[company][previous][metric_key]
        diff = new - old
        pct = diff / old * 100
        direction = "increased" if diff >= 0 else "decreased"
        return "{}'s {} {} by {} ({:+.1f}%), from {} in {} to {} in {}.".format(
            company, metric_label, direction, fmt(abs(diff)), pct,
            fmt(old), previous, fmt(new), latest,
        )

    year = _find_year(text)
    if year is None:
        return UNKNOWN_REPLY
    value = FINANCIAL_DATA[company][year][metric_key]
    return "{}'s {} in {} was {}.".format(company, metric_label, year, fmt(value))


def run_tests():
    """Demo / test mode: print the answer to every predefined query."""
    print("BCG GenAI Financial Chatbot — predefined query test run")
    print("=" * 60)
    for query in PREDEFINED_QUERIES:
        print("Q: " + query)
        print("A: " + simple_chatbot(query))
        print("-" * 60)


def main():
    print("Hello! I am a financial chatbot for Microsoft, Tesla and Apple.")
    print("I can answer predefined questions about 2023-2025 revenue, net")
    print("income, total assets, total liabilities and operating cash flow.")
    print("Type 'exit' to quit.\n")
    while True:
        try:
            user_query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye!")
            break
        if user_query.lower() in ("exit", "quit"):
            print("Chatbot: Goodbye!")
            break
        if not user_query:
            continue
        print("Chatbot: " + simple_chatbot(user_query))


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] in ("--test", "--demo"):
        run_tests()
    else:
        main()
