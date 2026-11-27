"""Build the Task 1 EDA Summary Report PDF for Forage TATA GenAI Data Analytics.
Structure follows EDA_SummaryReport_Template.docx (sections 1-6).
All figures come from eda_findings.md (real analysis of the actual dataset).
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, HRFlowable)

OUT = "eda-summary-report.pdf"

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=18, leading=22,
                            spaceAfter=4, textColor=colors.HexColor("#1a3a5c")),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=11, leading=15,
                               spaceAfter=2, textColor=colors.HexColor("#444444")),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=16,
                         spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1a3a5c")),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                         spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#2a5a8a")),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14,
                           spaceAfter=6, alignment=0),
    "bullet": ParagraphStyle("bullet", parent=ParagraphStyle("b", fontName="Helvetica",
                             fontSize=10, leading=14), leftIndent=14, bulletIndent=4,
                             spaceAfter=4),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=9, leading=12),
    "cellh": ParagraphStyle("cellh", fontName="Helvetica-Bold", fontSize=9, leading=12,
                            textColor=colors.white),
    "small": ParagraphStyle("small", fontName="Helvetica-Oblique", fontSize=9, leading=12,
                            spaceAfter=6, textColor=colors.HexColor("#555555")),
}

def P(text, style="body"):
    return Paragraph(text, styles[style])

def bullets(items):
    return [Paragraph(f"•  {t}", styles["bullet"]) for t in items]

def table(headers, rows, widths):
    data = [[Paragraph(h, styles["cellh"]) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), styles["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f8")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9db4cc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

story = []
story.append(P("Exploratory Data Analysis (EDA) Summary Report", "title"))
story.append(P("GenAI Powered Data Analytics — Task 1: Exploratory Data Analysis and Risk Profiling", "subtitle"))
story.append(P("Client: Geldium Finance (digital lending) — credit card delinquency prediction", "subtitle"))
story.append(P("Dataset: Delinquency_prediction_dataset.xlsx &nbsp;|&nbsp; Prepared by: Abhi Yadav &nbsp;|&nbsp; Date: 16 November 2026", "subtitle"))
story.append(Spacer(1, 4))
story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1a3a5c")))

# 1. Introduction
story.append(P("1. Introduction", "h1"))
story.append(P(
    "Geldium Finance, a digital-lending company, is seeing rising credit card delinquency — customers missing "
    "payments beyond the 30-day threshold. The goal of this report is to explore Geldium's customer dataset, assess "
    "its quality, and profile the early indicators of delinquency risk so that the predictive modelling in Task 2 "
    "starts from a verified, well-understood dataset. All figures in this report were computed directly from the "
    "supplied dataset (500 customer records) using Python (pandas); no values were estimated or invented."))

# 2. Dataset Overview
story.append(P("2. Dataset Overview", "h1"))
story.append(P(
    "The dataset contains financial and behavioural attributes of 500 Geldium Finance customers across 19 columns. "
    "The target variable is <b>Delinquent_Account</b> (binary: 1 = delinquent account, 0 = not delinquent). "
    "<b>80 customers (16.0%) are delinquent and 420 (84.0%) are not</b>, so the target is imbalanced roughly 16:84. "
    "There are <b>no exact duplicate rows and no duplicate Customer_ID values</b>."))
story.append(P("Key variables", "h2"))
story.append(table(
    ["Column", "Type", "Description"],
    [
        ["Customer_ID", "Categorical", "Unique identifier for each customer"],
        ["Age", "Numerical", "Age in years (18–74)"],
        ["Income", "Numerical", "Annual income in USD (may contain missing values)"],
        ["Credit_Score", "Numerical", "Credit score, 300–850"],
        ["Credit_Utilization", "Numerical", "Share of available credit in use (stored as 0–1 fraction)"],
        ["Missed_Payments", "Numerical", "Missed payments in the past 12 months (0–6)"],
        ["Delinquent_Account", "Binary (target)", "1 = delinquent account, 0 = not delinquent"],
        ["Loan_Balance", "Numerical", "Total outstanding loan balance in USD"],
        ["Debt_to_Income_Ratio", "Numerical", "Total debt to income (stored as 0–1 fraction)"],
        ["Employment_Status", "Categorical", "Employed / Unemployed / Self-Employed / retired"],
        ["Account_Tenure", "Numerical", "Years with an active account (0–19)"],
        ["Credit_Card_Type", "Categorical", "Standard / Gold / Platinum / Business / Student"],
        ["Location", "Categorical", "City of residence (5 cities)"],
        ["Month_1 to Month_6", "Categorical", "Payment history, past 6 months: On-time / Late / Missed"],
    ],
    [3.6*cm, 2.8*cm, 10.6*cm]))
story.append(P("Descriptive statistics (numeric columns)", "h2"))
story.append(table(
    ["Variable", "Count", "Mean", "Median", "Min", "Max"],
    [
        ["Age", "500", "46.3", "46.5", "18", "74"],
        ["Income (USD)", "461", "108,380", "107,658", "15,404", "199,943"],
        ["Credit_Score", "498", "577.7", "586", "301", "847"],
        ["Credit_Utilization", "500", "0.49", "0.49", "0.05", "1.03"],
        ["Missed_Payments", "500", "2.97", "3", "0", "6"],
        ["Loan_Balance (USD)", "471", "48,654", "45,776", "612", "99,620"],
        ["Debt_to_Income_Ratio", "500", "0.30", "0.30", "0.10", "0.55"],
        ["Account_Tenure (years)", "500", "9.7", "10", "0", "19"],
    ],
    [4.4*cm, 1.6*cm, 2.6*cm, 2.6*cm, 2.6*cm, 3.2*cm]))
story.append(P("Payment history is evenly split in every month: each of Month_1 to Month_6 is roughly "
               "one-third On-time, one-third Late and one-third Missed (e.g. Month_6: 32.0% On-time, 34.4% Late, "
               "33.6% Missed). Counting missed months per customer: 0 missed months — 40 customers; 1 — 124; "
               "2 — 177; 3 — 116; 4 — 34; 5 — 8; 6 — 1.", "body"))
story.append(P("Data-quality observations (initial review)", "h2"))
story.append(P(
    "Overall the dataset is small, clean of duplicates, and nearly complete — only 70 of 9,500 cells (0.74%) are "
    "missing. However, the initial review surfaced several inconsistencies that must be fixed before modelling: "
    "the Month_1–Month_6 columns store text labels ('On-time' / 'Late' / 'Missed') although the Dataset Description "
    "Guide describes numeric codes (0 / 1 / 2); Credit_Utilization and Debt_to_Income_Ratio are stored as 0–1 "
    "fractions although the guide describes 0–100% scales, and 4 utilization values exceed 1.00 (maximum 1.03); "
    "Employment_Status uses six label variants for four groups ('Employed', 'employed' and 'EMP' are the same "
    "group, totalling 240 customers, and 'retired' is lower-case while the other labels are capitalised); and, "
    "most importantly, Missed_Payments is essentially unrelated to the six-month payment history "
    "(correlation 0.007) — 68 customers record 0 missed payments yet have at least one missed month, while 31 "
    "record missed payments but show no missed month. These mismatches suggest the two payment-history sources "
    "were collected or coded independently and need reconciliation before they are used as model features."))

# 3. Missing Data Analysis
story.append(P("3. Missing Data Analysis", "h1"))
story.append(P(
    "Missing values are limited to three numeric columns. Missingness looks close to random: the delinquency rate "
    "is 17.2% in the 64 rows with any missing value versus 15.8% in complete rows, so missingness itself carries "
    "little signal about delinquency."))
story.append(table(
    ["Column", "Missing (count)", "Missing (%)", "Handling method", "Justification"],
    [
        ["Income", "39", "7.8%", "Median imputation (grouped by Employment_Status)",
         "7.8% is too large to delete (39 rows, incl. delinquency cases); income is right-skewed, so the median is robust."],
        ["Loan_Balance", "29", "5.8%", "Median imputation",
         "5.8% is too large to delete; the median preserves the distribution without being pulled by large balances."],
        ["Credit_Score", "2", "0.4%", "Remove the 2 rows",
         "Only 2 rows (0.4%) — deletion loses negligible information and avoids imputing a key risk variable."],
    ],
    [2.6*cm, 2.2*cm, 1.8*cm, 4.4*cm, 6.0*cm]))
story.append(P(
    "Missing-value overlap is small: 34 rows miss only Income, 24 miss only Loan_Balance, 6 rows miss two columns, "
    "and no row misses all three. After the treatment above, the modelling dataset keeps 498 of 500 customers.", "body"))

# 4. Key Findings and Risk Indicators
story.append(P("4. Key Findings and Risk Indicators", "h1"))
story.append(P(
    "The headline finding is that <b>no single variable separates delinquent from non-delinquent customers</b>. "
    "Every Pearson correlation with Delinquent_Account is near zero (|r| ≤ 0.045): Income +0.045, Account_Tenure "
    "−0.040, Credit_Score +0.035, Debt_to_Income_Ratio +0.034, Credit_Utilization +0.034, Missed_Payments −0.026, "
    "Age +0.023, Loan_Balance −0.004, and each month's payment code between −0.039 and +0.060. Delinquency rates "
    "are similarly flat across every grouping tested. This means delinquency in this dataset behaves almost "
    "randomly against the recorded features, and any model built on it must be validated carefully rather than "
    "trusted on a single strong predictor."))
story.append(P("Delinquency rate by group (selected)", "h2"))
story.append(table(
    ["Grouping", "Lowest delinquency", "Highest delinquency", "Reading"],
    [
        ["Missed_Payments (0–6)", "11.5% (3 or 6 missed)", "22.1% (5 missed)", "No rising trend with more missed payments."],
        ["Credit_Score bands", "13.0% (740–799)", "23.3% (800–850)", "Highest-score band has the highest rate — counterintuitive."],
        ["Credit_Utilization", "12.0% (0–30%)", "18.1% (61–80%)", "Mild rise, then flattens at 81%+ (16.1%)."],
        ["Debt_to_Income_Ratio", "9.8% (0–20%)", "18.5% (36–50%)", "Clearest gradient in the data; 51%+ has only 7 customers."],
        ["Employment_Status", "11.5% (retired)", "19.4% (Unemployed)", "Unemployed customers carry the most risk."],
        ["Credit_Card_Type", "11.8% (Platinum)", "21.3% (Business)", "Business cards show the highest rate."],
        ["Location", "12.0% (New York)", "19.6% (Los Angeles)", "Modest regional variation."],
        ["Missed months (0–6)", "13.7% (1 missed)", "25.0% (5 missed, n=8)", "No trend; even 0 missed months shows 20.0%."],
    ],
    [3.4*cm, 3.4*cm, 3.4*cm, 6.8*cm]))
story.append(P("High-risk indicators (weak signals — treat as hypotheses to test, not conclusions)", "h2"))
for b in bullets([
    "<b>Debt_to_Income_Ratio of 36–50%</b> — delinquency 18.5% versus 9.8% at 0–20%, the clearest gradient in the data; higher debt burden relative to income is a classic delinquency driver.",
    "<b>Credit_Utilization of 61–80%</b> — delinquency 18.1% versus 12.0% at 0–30%; heavy use of available credit suggests financial strain.",
    "<b>Unemployed status</b> — delinquency 19.4%, the highest of any employment group, versus 11.5% for retired customers; loss of income removes the ability to keep up payments.",
    "<b>Business credit cards</b> — delinquency 21.3%, the highest of any card type, versus 11.8% for Platinum; business spending may be less predictable than personal spending.",
    "<b>Short account tenure (0–2 years)</b> — delinquency 20.8% versus 13.6% for accounts over 10 years; newer customers have less history and less loyalty to protect.",
    "<b>Los Angeles customers</b> — delinquency 19.6% versus 12.0% in New York; a regional pattern worth checking against local economic data.",
    "<b>Income above $100,000</b> — delinquency 18.5% versus 11.1% at or below $30,000; higher income does not protect against delinquency here, which is counterintuitive and worth investigating (possibly larger loan balances).",
]):
    story.append(b)
story.append(P("Insights that could impact delinquency prediction", "h2"))
for b in bullets([
    "Because every single-variable signal is weak, the model will likely need <b>combined features</b> (for example, missed-month counts, utilization × debt-to-income interactions, and recent-month behaviour) rather than any one raw column.",
    "The <b>counterintuitive patterns</b> — delinquent customers have a higher average credit score (591 vs 575) and fewer average missed payments (2.85 vs 2.99) than non-delinquent customers — suggest the label may reflect a different delinquency definition (e.g. an account-level flag) than the payment-history columns, so the target definition should be confirmed with the business before modelling.",
    "The <b>16:84 class imbalance</b> means accuracy alone will be misleading; precision, recall and AUC should be the evaluation metrics, and resampling or class weights should be considered.",
    "The <b>Month_1–Month_6 history is the richest behavioural signal available</b> (six time-ordered observations per customer), so trend features such as 'missed months in the last 3 months' or 'deteriorating payment pattern' are the most promising direction for Task 2.",
]):
    story.append(b)

# 5. AI & GenAI Usage
story.append(P("5. AI & GenAI Usage", "h1"))
story.append(P(
    "Generative AI was used to assist this analysis. An AI assistant executed the exploratory analysis in Python "
    "(pandas) on the supplied dataset, computed all statistics, correlations and group rates reported here, and "
    "drafted this report from those computed results. No data values were generated by AI — every number in this "
    "report comes from the dataset itself, and the analysis scripts are retained alongside the report for "
    "reproducibility. Example prompts used:"))
for b in bullets([
    "'Summarize key patterns in the dataset and identify anomalies.'",
    "'Suggest an imputation strategy for missing income values based on industry best practices.'",
    "'Compute correlations between each variable and the delinquency outcome, and group delinquency rates by risk bands.'",
]):
    story.append(b)
story.append(P(
    "Suggested imputation strategies from the AI (median imputation for Income and Loan_Balance, row removal for "
    "the 2 missing Credit_Score values) were adopted because they match standard practice for this level of "
    "missingness; the final choices and justifications are the author's, documented in Section 3.", "body"))

# 6. Conclusion & Next Steps
story.append(P("6. Conclusion & Next Steps", "h1"))
story.append(P(
    "<b>Summary.</b> The Geldium Finance dataset covers 500 customers and 19 variables, is free of duplicates, "
    "and is nearly complete (0.74% of cells missing). Delinquency affects 16.0% of customers. The data contains "
    "real quality issues to fix before modelling — inconsistent employment labels, text payment-history labels "
    "instead of the documented numeric codes, 0–1 fraction scales instead of the documented 0–100% scales, 4 "
    "utilization values above 1.00, and a Missed_Payments column that does not agree with the six-month payment "
    "history. The most important finding is the weakness of every individual risk signal: no variable correlates "
    "with delinquency above |r| = 0.045, and delinquency rates stay between roughly 10% and 23% across all groups. "
    "The relatively strongest (still weak) indicators are a debt-to-income ratio of 36–50%, credit utilization of "
    "61–80%, unemployed status, business credit cards, short account tenure, and Los Angeles residence — each with "
    "a one-sentence rationale in Section 4."))
story.append(P("Recommended next steps for Task 2 (predicting delinquency with AI)", "h2"))
for b in bullets([
    "Clean the data: normalise Employment_Status labels ('EMP' / 'employed' → 'Employed', 'retired' → 'Retired'), convert Month_1–Month_6 to numeric codes (On-time 0, Late 1, Missed 2), cap Credit_Utilization at 1.00, and apply the Section 3 missing-data treatment.",
    "Engineer features: number of missed/late months, missed months in the last 3 months, worsening payment trend, utilization × debt-to-income interaction, and credit-score bands.",
    "Reconcile Missed_Payments with the month-by-month history (and confirm the Delinquent_Account definition with the business) before using either as a feature.",
    "Handle the 16:84 class imbalance (class weights or resampling) and evaluate with precision, recall and AUC rather than accuracy; use cross-validation because the signal is weak and overfitting is a real risk.",
    "Benchmark simple models first (logistic regression, decision tree) before trying more complex approaches, so the added value of AI/GenAI methods can be measured honestly.",
]):
    story.append(b)
story.append(Spacer(1, 8))
story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#9db4cc")))
story.append(P("Sources: Delinquency_prediction_dataset.xlsx (500 rows × 19 columns), Updated_Dataset_Description_Guide.pdf, "
               "EDA_SummaryReport_Template.docx. Analysis: eda_analysis.py, eda_analysis2.py (Python/pandas).", "small"))

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=1.8*cm, bottomMargin=1.8*cm,
                        title="EDA Summary Report — Geldium Finance Delinquency",
                        author="Abhi Yadav")
doc.build(story)
print("Built", OUT)
