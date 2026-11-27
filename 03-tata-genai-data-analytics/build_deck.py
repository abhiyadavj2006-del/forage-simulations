#!/usr/bin/env python3
"""Build the TATA GenAI Task 4 deck: AI-Powered Collections Strategy — Geldium Finance.
6 slides (title + 5 content). All numbers from eda_findings.md / model_comparison.md.
No invented improvement percentages; KPIs framed as pilot measurements.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------- palette ----------
NAVY = RGBColor(0x0F, 0x2A, 0x44)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
TEAL_DARK = RGBColor(0x0A, 0x5E, 0x5D)
LIGHT = RGBColor(0xF4, 0xF6, 0xF8)
CARD = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1A, 0x1A, 0x1A)
MUTED = RGBColor(0x5A, 0x6B, 0x7C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_SOFT = RGBColor(0xE3, 0xF0, 0xEF)
NAVY_SOFT = RGBColor(0xE4, 0xEA, 0xF0)
GOLD = RGBColor(0xC8, 0x9A, 0x3C)

FONT = "Arial"
EMU_W, EMU_H = Inches(13.333), Inches(7.5)

prs = Presentation()
prs.slide_width = EMU_W
prs.slide_height = EMU_H
BLANK = prs.slide_layouts[6]


_slide_no = [0]


def slide():
    _slide_no[0] += 1
    return prs.slides.add_slide(BLANK)


def rect(s, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
    sp = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(1)
    sp.shadow.inherit = False
    return sp


def tb(s, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, wrap=True):
    """paras: list of dicts {runs:[(text,size,bold,color)], align, space_after, line}"""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = p.get("align", PP_ALIGN.LEFT)
        para.space_after = Pt(p.get("space_after", 4))
        if p.get("line"):
            para.line_spacing = p["line"]
        for text, size, bold, color in p["runs"]:
            r = para.add_run()
            r.text = text
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color
            r.font.name = FONT
    return box


def header(s, kicker, title, sub=None):
    rect(s, 0, 0, 13.333, 1.15, NAVY)
    rect(s, 0, 1.15, 13.333, 0.06, TEAL)
    tb(s, 0.6, 0.22, 12.1, 0.3, [{"runs": [(kicker, 12, True, TEAL)]}])
    tb(s, 0.6, 0.48, 12.1, 0.55, [{"runs": [(title, 26, True, WHITE)]}])
    if sub:
        tb(s, 0.6, 6.95, 12.1, 0.3,
           [{"runs": [(sub, 11, False, MUTED)]}])
    tb(s, 12.35, 7.02, 0.6, 0.3,
       [{"runs": [(str(_slide_no[0]), 11, False, MUTED)],
         "align": PP_ALIGN.RIGHT}])


def footer(s, text):
    tb(s, 0.6, 7.02, 11.5, 0.3, [{"runs": [(text, 11, False, MUTED)]}])


def bullet_card(s, x, y, w, h, head, body, head_color=TEAL_DARK):
    rect(s, x, y, w, h, CARD, line=RGBColor(0xD8, 0xDE, 0xE4),
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, y, 0.07, h, TEAL)
    tb(s, x + 0.25, y + 0.18, w - 0.45, 0.4,
       [{"runs": [(head, 15, True, head_color)]}])
    tb(s, x + 0.25, y + 0.62, w - 0.45, h - 0.8,
       [{"runs": [(body, 13, False, INK)], "line": 1.15}])


# ================= SLIDE 1 — TITLE =================
s = slide()
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 0, 0.18, 7.5, TEAL)
rect(s, 0.9, 2.02, 1.1, 0.07, TEAL)
tb(s, 0.9, 1.15, 11.5, 0.4,
   [{"runs": [("TATA iQ  •  GENAI POWERED DATA ANALYTICS", 14, True, TEAL)]}])
tb(s, 0.9, 2.25, 11.6, 1.9,
   [{"runs": [("AI-Powered Collections Strategy", 44, True, WHITE)], "line": 1.05}])
tb(s, 0.9, 3.55, 11.5, 0.6,
   [{"runs": [("Geldium Finance", 28, False, WHITE)]}])
tb(s, 0.9, 4.55, 11.0, 0.6,
   [{"runs": [("Reduce delinquency fairly and transparently — with humans in control.",
               17, False, RGBColor(0xC9, 0xD6, 0xE3))], "line": 1.2}])
tb(s, 0.9, 6.55, 11.5, 0.35,
   [{"runs": [("Executive briefing  •  Built on Tasks 1–3: EDA, model comparison and business report",
               12, False, RGBColor(0x8A, 0x9B, 0xAD))]}])

# ================= SLIDE 2 — HOW THE SYSTEM WORKS =================
s = slide()
header(s, "01  •  HOW THE SYSTEM WORKS",
       "A simple loop: data in, decision out, learning back")
steps = [
    ("1", "Customer data",
     "Risk scores from the Task 2 logistic-regression model, payment history, "
     "credit utilisation and debt-to-income ratio."),
    ("2", "Decision logic",
     "Risk bands plus business rules decide who is contacted, how, and when."),
    ("3", "Action",
     "Personalised SMS reminders, calls, hardship support and payment deferrals."),
    ("4", "Learning loop",
     "Repayment and engagement are tracked; the model and the rules are refined."),
]
x = 0.6
for num, head, body in steps:
    rect(s, x, 1.75, 2.85, 3.3, CARD, line=RGBColor(0xD8, 0xDE, 0xE4),
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    rect(s, x, 1.75, 2.85, 0.55, TEAL)
    tb(s, x, 1.82, 2.85, 0.4,
       [{"runs": [(num + "  •  " + head, 15, True, WHITE)], "align": PP_ALIGN.CENTER}])
    tb(s, x + 0.22, 2.55, 2.41, 2.3,
       [{"runs": [(body, 13, False, INK)], "line": 1.25}])
    if num != "4":
        tb(s, x + 2.85, 3.05, 0.32, 0.5,
           [{"runs": [("›", 28, True, TEAL)], "align": PP_ALIGN.CENTER}])
    x += 3.17
rect(s, 0.6, 5.45, 12.13, 1.05, TEAL_SOFT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
tb(s, 0.9, 5.62, 11.55, 0.75,
   [{"runs": [("Grounded in our data:  ", 13, True, TEAL_DARK),
              ("500 customers, 80 delinquent (16.0%). Highest-risk bands — "
               "DTI 36–50%: 18.5% delinquent; utilisation 61–80%: 18.1%; "
               "unemployed: 19.4%.", 13, False, INK)], "line": 1.25}])
footer(s, "Geldium Finance — AI-Powered Collections Strategy")

# ================= SLIDE 3 — ROLE OF AGENTIC AI =================
s = slide()
header(s, "02  •  ROLE OF AGENTIC AI",
       "Autonomous where it is safe, human where it matters")
rows = [
    ("Autonomous — the system does", "Human oversight — a person decides"),
    ("Send routine payment reminders (SMS)", "Approve or deny hardship support"),
    ("Adjust contact cadence by engagement", "Resolve disputes and complaints"),
    ("Re-score risk as new data arrives", "Handle edge cases and vulnerable customers"),
    ("Escalate to a human on distress signals", "Sign off compliance and policy changes"),
]
tbl_shape = s.shapes.add_table(5, 2, Inches(0.6), Inches(1.65),
                               Inches(12.13), Inches(4.6))
tbl = tbl_shape.table
tbl.columns[0].width = Inches(6.06)
tbl.columns[1].width = Inches(6.07)
for r, (a, b) in enumerate(rows):
    for c, text in enumerate((a, b)):
        cell = tbl.cell(r, c)
        cell.margin_left = Inches(0.25)
        cell.margin_right = Inches(0.25)
        cell.margin_top = Inches(0.08)
        cell.margin_bottom = Inches(0.08)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        para = tf.paragraphs[0]
        run = para.add_run()
        run.text = text
        run.font.name = FONT
        if r == 0:
            run.font.size = Pt(16)
            run.font.bold = True
            run.font.color.rgb = WHITE
            cell.fill.solid()
            cell.fill.fore_color.rgb = TEAL if c == 0 else NAVY
        else:
            run.font.size = Pt(14)
            run.font.bold = False
            run.font.color.rgb = INK
            cell.fill.solid()
            cell.fill.fore_color.rgb = CARD if r % 2 else LIGHT
for r in range(5):
    tbl.rows[r].height = Inches(0.92 if r else 0.7)
footer(s, "The agent acts within rules a human sets — it never decides alone on a customer.")

# ================= SLIDE 4 — RESPONSIBLE AI GUARDRAILS =================
s = slide()
header(s, "03  •  RESPONSIBLE AI GUARDRAILS",
       "Trust is a feature, not an afterthought")
cards = [
    ("Fairness",
     "Disparate-impact audits across employment and card segments. Proxy "
     "variables excluded; never trigger on employment status or card type alone."),
    ("Explainability",
     "Interpretable logistic regression, with SHAP for detail — plus a "
     "plain-language reason for every decision a customer is shown."),
    ("Compliance",
     "ECOA, GDPR right to explanation, FCA fair treatment and FCRA accuracy. "
     "Full audit trails on every action the system takes."),
    ("Customer rights",
     "Every customer can appeal or challenge a decision. No punitive or "
     "opaque automated actions — a person reviews contested cases."),
]
y = 1.6
for head, body in cards:
    bullet_card(s, 0.6, y, 12.13, 1.12, head, body)
    y += 1.28
footer(s, "Guardrails are enforced in the system, not just written in a policy document.")

# ================= SLIDE 5 — EXPECTED BUSINESS IMPACT =================
s = slide()
header(s, "04  •  EXPECTED BUSINESS IMPACT",
       "What the pilot will measure — nothing promised in advance")
# left column: KPIs
rect(s, 0.6, 1.6, 5.95, 4.9, CARD, line=RGBColor(0xD8, 0xDE, 0xE4),
     shape=MSO_SHAPE.ROUNDED_RECTANGLE)
rect(s, 0.6, 1.6, 5.95, 0.55, TEAL)
tb(s, 0.6, 1.68, 5.95, 0.4,
   [{"runs": [("Business KPIs — measured in the pilot", 15, True, WHITE)],
     "align": PP_ALIGN.CENTER}])
tb(s, 0.9, 2.35, 5.35, 3.9, [
    {"runs": [("•  ", 14, True, TEAL),
              ("30+ day delinquency rate", 14, True, INK),
              (" in the pilot segment vs a matched control group", 14, False, INK)],
     "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Contact-to-repayment rate", 14, True, INK),
              (" — how often contact leads to a payment", 14, False, INK)],
     "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Cost per resolved account", 14, True, INK),
              (" — automation cost vs human effort", 14, False, INK)],
     "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Time to first contact", 14, True, INK),
              (" after a missed payment", 14, False, INK)],
     "space_after": 10, "line": 1.2},
])
# right column: customer outcomes
rect(s, 6.78, 1.6, 5.95, 4.9, CARD, line=RGBColor(0xD8, 0xDE, 0xE4),
     shape=MSO_SHAPE.ROUNDED_RECTANGLE)
rect(s, 6.78, 1.6, 5.95, 0.55, NAVY)
tb(s, 6.78, 1.68, 5.95, 0.4,
   [{"runs": [("Customer outcomes", 15, True, WHITE)], "align": PP_ALIGN.CENTER}])
tb(s, 7.08, 2.35, 5.35, 3.9, [
    {"runs": [("•  ", 14, True, TEAL),
              ("Clearer communication", 14, True, INK),
              (" — customers know why they are contacted and what happens next",
               14, False, INK)], "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Hardship support reached earlier", 14, True, INK),
              (" — before arrears deepen", 14, False, INK)],
     "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Fairer treatment", 14, True, INK),
              (" — same rules, audited, for every segment", 14, False, INK)],
     "space_after": 10, "line": 1.2},
    {"runs": [("•  ", 14, True, TEAL),
              ("Trust", 14, True, INK),
              (" — explainable decisions customers can challenge",
               14, False, INK)], "space_after": 10, "line": 1.2},
])
rect(s, 0.6, 6.62, 12.13, 0.35, LIGHT)
tb(s, 0.6, 6.66, 12.13, 0.3,
   [{"runs": [("Baseline for comparison: 16.0% of customers delinquent (80 of 500). "
               "The pilot measures change against control — it does not promise a number.",
               12, False, MUTED)], "align": PP_ALIGN.CENTER}])

# ================= SLIDE 6 — NEXT STEPS =================
s = slide()
header(s, "05  •  NEXT STEPS",
       "Pilot first. Scale only on evidence.")
steps6 = [
    ("1", "Run the 6-week pilot",
     "Human-reviewed pilot on the highest-risk segment — DTI 36–50% and/or "
     "utilisation 61–80%. Risk scores order the contact list only; a person "
     "reviews every case. Success is judged on pilot-vs-control delinquency change."),
    ("2", "Scale only if the gate passes",
     "Wider rollout only if the model clears AUC ≥ 0.65 and recall ≥ 0.60 on "
     "cleaned data — and the fairness checks pass. Today it does not: "
     "logistic regression AUC 0.446, decision tree 0.496 — no model beats a coin toss."),
    ("3", "Monitor continuously",
     "Drift checks, disparate-impact audits and retraining triggers. "
     "Fix the data first — richer payment history, verified income, "
     "external bureau data — before trusting the model more."),
]
y = 1.6
for num, head, body in steps6:
    rect(s, 0.6, y, 12.13, 1.35, CARD, line=RGBColor(0xD8, 0xDE, 0xE4),
         shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    circ = rect(s, 0.85, y + 0.28, 0.62, 0.62, TEAL, shape=MSO_SHAPE.OVAL)
    tf = circ.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = num
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = FONT
    tb(s, 1.7, y + 0.16, 10.8, 0.4, [{"runs": [(head, 16, True, NAVY)]}])
    tb(s, 1.7, y + 0.58, 10.8, 0.7, [{"runs": [(body, 13, False, INK)], "line": 1.2}])
    y += 1.55
tb(s, 0.6, 6.42, 12.13, 0.4,
   [{"runs": [("AI supports the collector — the human makes the call.", 16, True, TEAL_DARK)],
     "align": PP_ALIGN.CENTER}])
footer(s, "Geldium Finance — AI-Powered Collections Strategy  •  Tata iQ GenAI Powered Data Analytics")

OUT = "/home/hatch/workspace/forage-tata/collections-strategy-deck.pptx"
prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides._sldIdLst))
