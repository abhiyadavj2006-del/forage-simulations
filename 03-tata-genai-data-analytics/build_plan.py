"""Build Task 2 model plan PDF — TATA GenAI Powered Data Analytics (Geldium Finance).
Follows the Task 2 template sections: 1. Model Logic, 2. Justification,
3. Evaluation Strategy. All figures from Task 1 EDA (eda_findings.md) or
model_comparison.py — nothing invented.
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

OUT = "model-plan.pdf"

TITLE = "Predictive Model Plan — Predicting Delinquency with AI"
SUB = ("Geldium Finance  •  TATA GenAI Powered Data Analytics — Task 2  •  "
       "Abhi Yadav  •  16 November 2026")
INTRO = ("This plan builds directly on Task 1's exploratory analysis of Geldium's "
         "delinquency dataset (500 customers, 19 columns, 80 delinquent — 16.0%). "
         "A model comparison was run on the real data before writing this plan "
         "(script: model_comparison.py); its results are reported honestly in "
         "Section 1, including where the data does not support strong claims.")

S = {
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13, leading=16,
                         spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#1a3a5c")),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, leading=14,
                         spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1a3a5c")),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14,
                           spaceAfter=6),
    "bullet": ParagraphStyle("bullet", parent=ParagraphStyle("b", fontName="Helvetica",
                             fontSize=10, leading=14, spaceAfter=3),
                             leftIndent=14, bulletIndent=4),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=9, leading=12),
    "cellh": ParagraphStyle("cellh", fontName="Helvetica-Bold", fontSize=9, leading=12,
                            textColor=colors.white),
    "note": ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=9, leading=12.5,
                           spaceAfter=6, textColor=colors.HexColor("#444444")),
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17, leading=21,
                            textColor=colors.HexColor("#1a3a5c")),
    "sub": ParagraphStyle("sub", fontName="Helvetica", fontSize=9.5, leading=13,
                          textColor=colors.HexColor("#555555")),
}

def P(text, style="body"):
    return Paragraph(text, S[style])

def bullets(items):
    return [Paragraph(f"•&nbsp;&nbsp;{t}", S["bullet"]) for t in items]

def table(header, rows, widths):
    data = [[Paragraph(h, S["cellh"]) for h in header]]
    for r in rows:
        data.append([Paragraph(str(c), S["cell"]) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3a5c")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#9db2c7")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f8")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t

story = []
story.append(P(TITLE, "title"))
story.append(P(SUB, "sub"))
story.append(Spacer(1, 6))
story.append(P(INTRO))

# ---------------------------------------------------------------- section 1
story.append(P("1. Model Logic (Generated with GenAI)", "h1"))
story.append(P(
    "<b>Chosen model: logistic regression.</b> Logistic regression estimates the probability "
    "that a customer will become delinquent as a weighted sum of their risk factors, passed "
    "through a sigmoid function, so every prediction is a calibrated probability between 0 and 1 "
    "with a visible contribution from each input. It is trained on the 498 complete customer "
    "records (2 rows dropped for missing Credit_Score), with Income and Loan_Balance median-imputed "
    "within employment groups, categorical fields one-hot encoded, and class weights balanced "
    "because only 16.0% of customers are delinquent. A customer is flagged for early intervention "
    "when their predicted probability crosses a tuned threshold, rather than at a fixed 0.5."))
story.append(P("Top 5 input features", "h2"))
story.append(table(
    ["#", "Feature", "Why it matters (Task 1 evidence)"],
    [
        ["1", "Debt-to-Income Ratio", "Strongest affordability signal: delinquency 18.5% in the 36–50% band vs 9.8% at 0–20%; logistic coefficient +0.141."],
        ["2", "Credit Utilization", "Delinquency 18.1% at 61–80% utilisation vs 12.0% at 0–30%; the decision tree's top split (importance 0.494); coefficient +0.136."],
        ["3", "Employment Status — Unemployed", "Highest-risk group at 19.4% delinquency vs 11.5% for retired customers; coefficient +0.082."],
        ["4", "Credit Card Type — Business", "Highest-risk card at 21.3% delinquency vs 11.8% for Platinum; largest single logistic coefficient (+0.164)."],
        ["5", "Missed Payments (payment history)", "The canonical delinquency predictor; in this data it is flat (18.2% at 0 missed vs 22.1% at 5) and inconsistent with the 6-month history (r = 0.007) — kept for domain logic, flagged as a data-quality issue."],
    ],
    [0.7*cm, 4.3*cm, 12.0*cm]))
story.append(Spacer(1, 4))
story.append(P("Model logic — step by step (pseudo-code)", "h2"))
story.append(P(
    "1. Ingest the customer record and clean it (standardise employment labels; encode the six "
    "month labels as missed/late-month counts). &nbsp; 2. Impute missing Income / Loan_Balance with "
    "the median for the customer's employment group. &nbsp; 3. One-hot encode Employment_Status, "
    "Credit_Card_Type and Location. &nbsp; 4. Standardise numeric features and compute "
    "p(delinquent) = sigmoid(w·x + b) with the fitted logistic weights. &nbsp; 5. Compare the "
    "probability with the operating threshold (tuned on precision–recall, not fixed at 0.5) and "
    "assign an intervention tier. &nbsp; 6. Log the probability, the top contributing features and "
    "the decision for audit and monitoring."))
story.append(P("Honest performance — what the data actually supports", "h2"))
story.append(table(
    ["Model (stratified 5-fold CV, out-of-fold)", "Accuracy", "Precision", "Recall", "F1", "AUC-ROC"],
    [
        ["Majority-class baseline", "0.839", "0.000", "0.000", "0.000", "0.500"],
        ["Logistic regression (balanced)", "0.522", "0.144", "0.400", "0.212", "0.446"],
        ["Decision tree, max_depth=4 (balanced)", "0.448", "0.158", "0.562", "0.247", "0.496"],
    ],
    [6.6*cm, 2.0*cm, 2.0*cm, 2.0*cm, 2.0*cm, 2.4*cm]))
story.append(Spacer(1, 4))
story.append(P(
    "<b>Read this plainly: neither model beats a coin toss.</b> The baseline looks accurate "
    "(0.839) only because it predicts \u201cnot delinquent\u201d for everyone and catches nobody "
    "(recall 0.000). Logistic regression scores AUC 0.446 and the tree 0.496 — both at or below "
    "chance. A robustness check confirmed this is not a modelling failure: an unweighted logistic "
    "regression also gives AUC 0.446, and a 300-tree random forest — a flexible \u201cceiling probe\u201d "
    "that should find any signal present — scores AUC 0.423. This matches Task 1 exactly: no feature "
    "separates delinquent from non-delinquent customers (strongest correlation |r| = 0.045), "
    "delinquent customers even have a <i>higher</i> mean Credit_Score (591 vs 575), and the "
    "800–850 Credit_Score band has the highest delinquency rate (23.3%). The plan therefore treats "
    "the model as a <b>decision-support triage aid with human review — never an automated "
    "decision-maker</b> — and the real improvement path is better data, not a more complex model.",
    "note"))

# ---------------------------------------------------------------- section 2
story.append(P("2. Justification for Model Choice", "h1"))
story.append(P(
    "Logistic regression is chosen not because it outperforms the alternatives — on this data it does "
    "not (AUC 0.446 vs 0.496 for the decision tree, both ≈ chance) — but because when discrimination "
    "is this weak, transparency is the only defensible basis for choosing a model. Every prediction "
    "can be explained as a short list of signed feature contributions, which is what financial-services "
    "regulation and Geldium's own customers require: an adverse or cautionary action must be justifiable "
    "in plain language, auditable after the fact, and free of hidden interactions that a black-box model "
    "would bury. It is also the cheapest model to deploy, monitor and retrain — a single weight vector "
    "with no serving infrastructure beyond a scoring function — so Geldium can run it as a low-cost "
    "early-warning screen while the data gaps identified in Task 1 are closed, and can swap in a stronger "
    "model later without rebuilding the pipeline. That fits Geldium's goal precisely: reduce delinquency "
    "losses through earlier, fairer human intervention on the riskiest accounts, rather than chasing a "
    "high accuracy number the current data cannot support."))

# ---------------------------------------------------------------- section 3
story.append(P("3. Evaluation Strategy", "h1"))
story.append(P("Metrics — and how to interpret them", "h2"))
story.append(table(
    ["Metric", "What it measures", "How to read it for Geldium"],
    [
        ["Accuracy", "Share of all customers classified correctly", "Misleading here: 84% is achievable by predicting \u201cnever delinquent\u201d. Never use it alone."],
        ["Precision", "Of flagged customers, how many truly become delinquent", "Low precision (0.144 in testing) means most flags are false alarms — keep outreach low-cost and non-punitive."],
        ["Recall", "Of truly delinquent customers, how many were flagged", "The priority metric for loss prevention; 0.400 in testing means 60% of future delinquents are still missed."],
        ["F1 score", "Balance of precision and recall", "Use to compare thresholds; 0.212 in testing confirms the model is weak overall."],
        ["AUC-ROC", "Ranking quality across all thresholds", "0.446 in testing is below chance (0.500) — the model cannot rank customers better than random today."],
        ["Confusion matrix", "TP / FP / FN / TN counts", "Report every run; watch false negatives (48 missed delinquents out of 80 in testing) above all."],
    ],
    [2.6*cm, 5.2*cm, 9.2*cm]))
story.append(Spacer(1, 4))
story.append(P("Handling the class imbalance", "h2"))
for b in bullets([
    "Train with balanced class weights (as in testing) so the 16% delinquent minority is not ignored; do not resample the data in ways that leak across the validation folds.",
    "Tune the decision threshold on the precision–recall curve, not on accuracy — Geldium should pick the threshold that catches the most delinquents per outreach slot it can staff.",
    "Report precision–recall alongside ROC, because ROC flatters models on imbalanced data.",
    "Set a minimum-performance gate before any wider rollout: AUC-ROC ≥ 0.65 and recall ≥ 0.60 on a held-out test set, otherwise the model stays in shadow mode (scores recorded, no action taken).",
]):
    story.append(b)
story.append(P("Fairness, bias and ethics", "h2"))
for b in bullets([
    "Fairness checks on every evaluation run: compare flag rates, precision and recall across employment status (Unemployed vs Employed vs Self-employed vs Retired) and card type (Business vs others), and compute disparate-impact ratios — a group flagged at materially higher rates without matching delinquency rates must trigger a review, not an automated action.",
    "Use SHAP values to explain individual scores to case workers; never present a bare score as a reason for an adverse action.",
    "Human oversight is mandatory: the model only prioritises a review queue; a person decides the intervention, and every decision is logged with the score and reasons shown.",
    "Location is included only as a one-hot input and must be monitored for proxy discrimination; if location drives decisions, remove it and re-test.",
    "Customer communication must be supportive (payment plans, hardship options), never punitive, and customers must be able to ask how a flag was reached.",
    "Privacy: score and store only the fields already held for the account; no external data may be added without consent and a data-protection review.",
]):
    story.append(b)
story.append(P("Monitoring, retraining and improvement", "h2"))
for b in bullets([
    "Track live precision/recall monthly and AUC quarterly; alert if AUC falls below 0.55 or if the delinquency base rate drifts more than 3 points from 16%.",
    "Retrain quarterly, or sooner if the data gaps are closed — richer payment-behaviour history, verified income, external bureau scores and application data are the highest-value additions (Task 1 found the current history fields internally inconsistent, r = 0.007).",
    "Keep a champion–challenger setup: the logistic model stays champion until a challenger beats it on held-out AUC by at least 0.05 with equal or better fairness metrics.",
    "Version every model, dataset snapshot and threshold change so any past decision can be replayed.",
]):
    story.append(b)

# ---------------------------------------------------------------- section 4
story.append(P("4. End-to-End Pipeline", "h1"))
story.append(P(
    "Ingestion (nightly customer snapshot from Geldium's core system) → cleaning (standardise "
    "employment labels; encode month labels as missed/late counts; median-impute Income and "
    "Loan_Balance within employment groups; drop rows missing Credit_Score) → feature store "
    "(the 24 features listed in Section 1) → model scoring (logistic regression probability) → "
    "thresholding (tuned operating point) → intervention tiers: <b>low</b> (probability below "
    "threshold — no action, routine monitoring), <b>medium</b> (near threshold — soft nudge: payment "
    "reminder and self-serve plan options), <b>high</b> (well above threshold — human case-worker "
    "review within 2 working days, hardship assessment, tailored repayment plan). Every tier "
    "transition is logged for audit, and no tier triggers an automated adverse action."))
story.append(P("5. How GenAI Was Used — and What Was Validated by Hand", "h1"))
story.append(P(
    "GenAI tools were used as scaffolding for this plan: drafting the model-logic structure, "
    "suggesting candidate model types and evaluation metrics, and drafting code for the comparison. "
    "Everything substantive was validated by hand on the real dataset: the EDA figures in Task 1, "
    "the model comparison in model_comparison.py (both models run, cross-validated and reported "
    "with their actual — weak — scores), and the top-5 features, which are grounded in the observed "
    "delinquency rates rather than in generic textbook advice. Where GenAI-style assumptions "
    "conflicted with the data (for example, that Credit_Score or payment history would separate "
    "delinquents cleanly), the data won and the plan says so."))
story.append(P(
    "Sources: Task 1 EDA findings (eda_findings.md; scripts eda_analysis.py, eda_analysis2.py) and "
    "the Task 2 model comparison (model_comparison.py, model_comparison.md). Template: "
    "Task 2_ModelPlan_Template.docx (Predictive Model Plan – Student Template).", "note"))

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(2*cm, 1.3*cm,
                      "Geldium Finance — Predictive Model Plan (Task 2)  •  Abhi Yadav  •  16 November 2026")
    canvas.drawRightString(A4[0]-2*cm, 1.3*cm, f"Page {doc.page}")
    canvas.restoreState()

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                      topMargin=1.8*cm, bottomMargin=2*cm,
                      title="Predictive Model Plan — Geldium Finance (Task 2)",
                      author="Abhi Yadav")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=footer)])
doc.build(story)
print(f"Built {OUT}")
