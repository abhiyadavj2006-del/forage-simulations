#!/usr/bin/env python3
"""Build the Task 3 business report PDF (exactly 2 pages, A4) for the
Forage TATA GenAI Powered Data Analytics simulation (Geldium Finance).

Every figure comes from eda_findings.md (Task 1) or model_comparison.md
(Task 2). No textbook example figures are used.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    KeepTogether, HRFlowable,
)
from reportlab.lib import colors

OUT = "/home/hatch/workspace/forage-tata/business-report.pdf"

TEAL = HexColor("#0F4C5C")
TEAL_LIGHT = HexColor("#EAF2F4")
GREY = HexColor("#555555")
RULE = HexColor("#0F4C5C")
BOX_BG = HexColor("#F2F7F8")
BOX_BORDER = HexColor("#0F4C5C")

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=17,
                            leading=21, textColor=TEAL, spaceAfter=2),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=10,
                               leading=13.5, textColor=GREY, spaceAfter=6),
    "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=8.5,
                           leading=11, textColor=GREY, spaceAfter=2),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=12,
                         leading=15, textColor=TEAL, spaceBefore=10,
                         spaceAfter=5),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=10.5,
                         leading=13.5, textColor=HexColor("#1A1A1A"),
                         spaceBefore=8, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.5,
                           leading=13.2, spaceAfter=5, alignment=TA_LEFT),
    "bullet": ParagraphStyle("bullet", parent=ParagraphStyle(
        "b", fontName="Helvetica", fontSize=9.5, leading=13.2, spaceAfter=4,
        leftIndent=14, bulletIndent=4)),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9,
                           leading=11.5),
    "cell_b": ParagraphStyle("cell_b", fontName="Helvetica-Bold", fontSize=9,
                             leading=11.5),
    "cell_h": ParagraphStyle("cell_h", fontName="Helvetica-Bold", fontSize=9,
                             leading=11.5, textColor=colors.white),
    "smart": ParagraphStyle("smart", fontName="Helvetica-Bold", fontSize=10,
                            leading=14, textColor=HexColor("#0F4C5C")),
    "smart_label": ParagraphStyle("smart_label", fontName="Helvetica-Bold",
                                  fontSize=9, leading=11,
                                  textColor=HexColor("#0F4C5C"),
                                  spaceAfter=3),
    "note": ParagraphStyle("note", fontName="Helvetica-Oblique", fontSize=9,
                           leading=12.5, textColor=GREY, spaceAfter=5),
    "source": ParagraphStyle("source", fontName="Helvetica-Oblique",
                             fontSize=8, leading=10.5, textColor=GREY),
}


def P(text, style="body", **kw):
    return Paragraph(text, styles[style], **kw)


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(15 * mm, 287 * mm, "Geldium Finance  |  Business Report")
    canvas.drawRightString(195 * mm, 287 * mm, "November 2026")
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.6)
    canvas.line(15 * mm, 285 * mm, 195 * mm, 285 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(105 * mm, 10 * mm, f"Page {doc.page} of 2")
    canvas.restoreState()


def build():
    doc = SimpleDocTemplate(
        OUT, pagesize=A4,
        leftMargin=15 * mm, rightMargin=15 * mm,
        topMargin=18 * mm, bottomMargin=14 * mm,
        title="Business Report: Predictive Insights for Collections Strategy",
        author="Geldium Finance — TATA GenAI Powered Data Analytics",
    )
    s = []

    # ---- Title block ----
    s.append(P("Business Report: Predictive Insights for Collections Strategy", "title"))
    s.append(P("Credit-card delinquency at Geldium Finance \u2014 what the data shows, "
               "what we recommend, and what to watch out for", "subtitle"))
    s.append(P("Prepared for: Head of Collections &nbsp;|&nbsp; November 2026", "meta"))
    s.append(P("Analysis: TATA GenAI Powered Data Analytics \u2014 Task 1 (exploratory "
               "analysis) and Task 2 (model comparison), 500-customer delinquency dataset",
               "meta"))
    s.append(Spacer(1, 4))
    s.append(HRFlowable(width="100%", thickness=0.8, color=RULE, spaceAfter=2))

    # ---- Section 1 ----
    s.append(P("1 &nbsp; Summary of Predictive Insights", "h1"))
    s.append(P(
        "We analysed 500 credit-card customers, of whom 80 (16.0%) hold a delinquent "
        "account. The headline finding is an honest one: no single piece of information "
        "in the data strongly predicts who becomes delinquent. The strongest link between "
        "any one variable and delinquency is a correlation of 0.045, on a scale where 1.0 "
        "would mean a perfect link. Three different models were tested \u2014 logistic "
        "regression (AUC 0.446), a decision tree (0.496) and a random forest (0.423) "
        "\u2014 and none of them beats a coin toss (0.50). In plain terms, the model can "
        "roughly rank customers by risk, but it cannot reliably pick out future "
        "delinquents on its own. Any use of it must therefore be as a helper for human "
        "judgement, not as an automatic decision-maker.", "body"))

    table_data = [
        [P("Group", "cell_h"), P("Delinquency rate", "cell_h"),
         P("Comparison", "cell_h")],
        [P("All customers (500)", "cell"), P("16.0%", "cell"), P("\u2014", "cell")],
        [P("Debt-to-income ratio 36\u201350%", "cell"), P("18.5%", "cell_b"),
         P("vs 9.8% at 0\u201320%", "cell")],
        [P("Credit utilisation 61\u201380%", "cell"), P("18.1%", "cell_b"),
         P("vs 12.0% at 0\u201330%", "cell")],
        [P("Unemployed customers", "cell"), P("19.4%", "cell_b"),
         P("vs 11.5% retired", "cell")],
        [P("Business card holders", "cell"), P("21.3%", "cell_b"),
         P("highest of any card type", "cell")],
    ]
    t = Table(table_data, colWidths=[72 * mm, 38 * mm, 70 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, TEAL_LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#B9CBD0")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    s.append(Spacer(1, 2))
    s.append(t)
    s.append(Spacer(1, 4))

    s.append(P("Top 3 Risk Factors", "h2"))
    s.append(P(
        "<b>High debt-to-income ratio.</b> Customers in the 36\u201350% band are "
        "delinquent at 18.5%, almost double the 9.8% rate in the 0\u201320% band.",
        "bullet", bulletText="\u2022"))
    s.append(P(
        "<b>High credit utilisation.</b> Customers using 61\u201380% of their available "
        "credit are delinquent at 18.1%, against 12.0% for those at 0\u201330%.",
        "bullet", bulletText="\u2022"))
    s.append(P(
        "<b>Unemployment.</b> Unemployed customers are delinquent at 19.4%, the "
        "highest of any employment group; retired customers are lowest at 11.5%.",
        "bullet", bulletText="\u2022"))
    s.append(P(
        "Two results argue for caution rather than action. Customers with the highest "
        "credit scores (800\u2013850) show the highest delinquency rate in the data "
        "(23.3%), and the recorded number of missed payments barely relates to "
        "delinquency at all. Both point to problems in the data itself (Section 3), "
        "not to real customer behaviour.", "note"))

    # ---- Section 2 ----
    s.append(P("2 &nbsp; Recommendation Framework", "h1"))
    smart = Table(
        [[P("SMART RECOMMENDATION", "smart_label")],
         [P("Over the next six weeks, run a human-reviewed pilot in which collections "
            "staff proactively contact customers in the highest-risk segment \u2014 a "
            "debt-to-income ratio of 36\u201350% and/or credit utilisation of 61\u201380% "
            "\u2014 using the logistic-regression risk score only to order the contact "
            "list, and judge success by comparing the change in 30+ day delinquency in "
            "the pilot group with a matched control group that receives "
            "business-as-usual treatment.", "smart")]],
        colWidths=[180 * mm])
    smart.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BOX_BG),
        ("BOX", (0, 0), (-1, -1), 1, BOX_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    s.append(smart)
    s.append(Spacer(1, 5))
    s.append(P(
        "<b>Why this shape.</b> The recommendation is a test, not a promised saving: "
        "because the model is currently no better than chance, the pilot measures whether "
        "early, human contact actually changes outcomes before anything is rolled out "
        "more widely. Wider rollout stays gated on the model reaching an AUC of at least "
        "0.65 and recall of at least 0.60 on cleaned data \u2014 the thresholds set in "
        "Task 2.", "body"))

    # ---- Section 3 (heading kept with its opening paragraph) ----
    s.append(KeepTogether([
        P("3 &nbsp; Ethical and Responsible AI Considerations", "h1"),
        P(
            "<b>What the model actually does.</b> It looks at a customer\u2019s recorded "
            "details and produces a ranking, from highest to lowest risk. It does not know "
            "why someone missed a payment, and at present it ranks little better than "
            "chance. A person must therefore review every suggestion before any customer is "
            "contacted, and no customer should face automatic consequences from a score.",
            "body"),
    ]))

    s.append(P("Risk 1 \u2014 Treating circumstances as behaviour", "h2"))
    s.append(P(
        "Employment status and card type show the largest group differences in the data "
        "\u2014 unemployed customers at 19.4% delinquent and Business card holders at "
        "21.3% \u2014 but both describe a customer\u2019s circumstances, not how they "
        "handle payments. If the model steers contact or tougher treatment towards these "
        "groups, Geldium risks treating people worse because of their situation rather "
        "than their behaviour.", "body"))
    s.append(P(
        "<b>Mitigation:</b> never trigger action on employment status or card type "
        "alone. Monitor contact and intervention rates across employment and card-type "
        "groups, keep a human reviewer on every case, and exclude any protected "
        "characteristics from the model\u2019s inputs.", "body"))

    s.append(P("Risk 2 \u2014 Decisions built on faulty labels", "h2"))
    s.append(P(
        "The data has real quality problems. The six months of payment history are stored "
        "as text labels (\u201cOn-time\u201d / \u201cLate\u201d / \u201cMissed\u201d) rather "
        "than the numeric codes the guide describes, and the recorded missed-payments "
        "count barely matches that history (correlation 0.007). Employment status appears "
        "under six different labels for four groups, and income is missing for 7.8% of "
        "customers. A model trained on this data can learn the errors instead of real "
        "behaviour, and its scores would then misdirect collections effort.", "body"))
    s.append(P(
        "<b>Mitigation:</b> fix and verify the labels and missing values before any "
        "wider rollout. Re-test the model on the cleaned data and keep the AUC \u2265 "
        "0.65 and recall \u2265 0.60 gate. Hand-audit a sample of predictions against the "
        "cleaned records before the pilot expands.", "body"))

    s.append(P("What happens next", "h2"))
    s.append(P(
        "<b>1.</b> Clean and verify the payment-history labels and employment-status "
        "labels before the pilot expands. &nbsp; <b>2.</b> Run the six-week pilot with a "
        "matched control group; review results with Collections and Compliance. &nbsp; "
        "<b>3.</b> Re-validate the model on cleaned data; only scale up if the "
        "performance gate is met.", "body"))

    s.append(Spacer(1, 6))
    s.append(HRFlowable(width="100%", thickness=0.6, color=RULE, spaceAfter=4))
    s.append(P(
        "Sources: Task 1 exploratory analysis (500 customers \u00d7 19 fields; "
        "Delinquency_prediction_dataset.xlsx) and Task 2 model comparison (498 "
        "customers; logistic regression AUC 0.446; decision tree AUC 0.496; random "
        "forest AUC 0.423). Every figure in this report comes from those two analyses.",
        "source"))

    doc.build(s, onFirstPage=header_footer, onLaterPages=header_footer)
    print("built", OUT)


if __name__ == "__main__":
    build()
