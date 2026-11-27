"""Build the 4-slide phishing awareness training deck for the Mastercard
Cybersecurity simulation (Task 2) — for HR & Marketing teams.
Data: phishing simulation results reported by the browser task.
HR: 100% opened, 85% clicked, 75% success
Marketing: 65% opened, 40% clicked, 38% success
Overall: 66% opened, 28% clicked, 18% success
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

NAVY = RGBColor(0x0B, 0x2A, 0x4A)
RED = RGBColor(0xC0, 0x39, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x55, 0x55, 0x55)
LIGHT = RGBColor(0xEE, 0xF2, 0xF7)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_shape(slide, left, top, width, height, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    return shape


def add_text(slide, left, top, width, height, text, size=20, bold=False,
             color=DARK, align=PP_ALIGN.LEFT, space_after=Pt(8)):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    para = tf.paragraphs[0]
    para.text = text
    para.font.size = Pt(size)
    para.font.bold = bold
    para.font.color.rgb = color
    para.alignment = align
    para.space_after = space_after
    return box


def add_bullets(slide, left, top, width, height, items, size=20):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    for i, (head, body) in enumerate(items):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.space_after = Pt(14)
        run = para.add_run()
        run.text = "•  " + head + " — " + body
        run.font.size = Pt(size)
        run.font.color.rgb = DARK
    return box


def footer(slide, text="Mastercard Cybersecurity Simulation  •  Task 2 — Interpret phishing simulation results"):
    add_text(slide, Inches(0.6), Inches(7.05), Inches(12.1), Inches(0.3),
             text, size=11, color=GREY)


def content_slide(title):
    slide = prs.slides.add_slide(BLANK)
    add_shape(slide, Inches(0), Inches(0), prs.slide_width, Inches(1.15), NAVY)
    add_text(slide, Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.6),
             title, size=28, bold=True, color=WHITE)
    return slide


# --- Slide 1: Title ---
s = prs.slides.add_slide(BLANK)
add_shape(s, Inches(0), Inches(0), prs.slide_width, prs.slide_height, NAVY)
add_text(s, Inches(0.8), Inches(2.2), Inches(11.7), Inches(1.0),
         "Phishing Awareness Training", size=44, bold=True, color=WHITE)
add_text(s, Inches(0.8), Inches(3.35), Inches(11.7), Inches(0.6),
         "For HR & Marketing teams", size=28, color=WHITE)
add_shape(s, Inches(0.8), Inches(4.35), Inches(2.2), Inches(0.06), RED)
add_text(s, Inches(0.8), Inches(4.7), Inches(11.7), Inches(0.6),
         "Our phishing simulation showed real risk — this short training shows how to spot it and stop it.",
         size=18, color=WHITE)
add_text(s, Inches(0.8), Inches(6.6), Inches(11.7), Inches(0.4),
         "Mastercard Cybersecurity Simulation  •  Task 2", size=13, color=WHITE)

# --- Slide 2: What is phishing ---
s = content_slide("What is phishing?")
add_bullets(s, Inches(0.6), Inches(1.6), Inches(12.1), Inches(5.0), [
    ("What it is", "a fake email, message or website that pretends to be from someone you trust, trying to get you to click, download, or share passwords and money."),
    ("Fake urgency", "“Act now”, “account locked”, “payment failed” — pressure to act before you think."),
    ("Lookalike senders", "the name looks right but the email address or link goes to a different domain — always check the real address."),
    ("Malicious links & attachments", "links to fake login pages and unexpected attachments are the two most common ways in."),
    ("Credential harvesting", "a fake login page that looks real steals your username and password the moment you type it in."),
], size=20)
footer(s)

# --- Slide 3: Our simulation results ---
s = content_slide("Our simulation results — who is most at risk?")
add_text(s, Inches(0.6), Inches(1.45), Inches(12.1), Inches(0.5),
         "Two teams took the test. HR is the most exposed team in the company.",
         size=20, color=GREY)
rows, cols = 4, 4
tbl_shape = s.shapes.add_table(rows, cols, Inches(0.6), Inches(2.2), Inches(12.1), Inches(2.6))
table = tbl_shape.table
widths = [Inches(4.0), Inches(2.7), Inches(2.7), Inches(2.7)]
for i, w in enumerate(widths):
    table.columns[i].width = w
headers = ["Team", "Opened the email", "Clicked the link", "Phishing success"]
data = [
    ["HR", "100%", "85%", "75%"],
    ["Marketing", "65%", "40%", "38%"],
    ["Overall (all teams)", "66%", "28%", "18%"],
]
for j, h in enumerate(headers):
    cell = table.cell(0, j)
    cell.text = h
    for p in cell.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(18)
            r.font.bold = True
            r.font.color.rgb = WHITE
    cell.fill.solid()
    cell.fill.fore_color.rgb = NAVY
for i, row in enumerate(data):
    for j, val in enumerate(row):
        cell = table.cell(i + 1, j)
        cell.text = val
        for p in cell.text_frame.paragraphs:
            for r in p.runs:
                r.font.size = Pt(18)
                r.font.bold = (j == 0)
                r.font.color.rgb = DARK
        cell.fill.solid()
        cell.fill.fore_color.rgb = LIGHT if i % 2 == 0 else WHITE
add_text(s, Inches(0.6), Inches(5.3), Inches(12.1), Inches(1.2),
         "Takeaway: 3 out of 4 HR colleagues who were tested fell for the phish. "
         "Opening the email is normal — clicking without checking is the risk.",
         size=20, bold=True, color=RED)
footer(s)

# --- Slide 4: What to do ---
s = content_slide("Before you click — the 3-second check")
add_bullets(s, Inches(0.6), Inches(1.6), Inches(12.1), Inches(5.0), [
    ("1. STOP", "if an email rushes you, asks for a password, or feels unexpected — do not click in a hurry."),
    ("2. CHECK", "hover over the link to see the real address, check the sender's full email, and look for spelling or domain tricks."),
    ("3. REPORT", "use the Report Phishing button or forward it to the security team — reporting protects everyone, including HR and Marketing."),
], size=22)
add_text(s, Inches(0.6), Inches(5.6), Inches(12.1), Inches(0.6),
         "When in doubt, ask — a 30-second check beats a breached account.",
         size=20, bold=True, color=NAVY)
footer(s)

import os
os.makedirs("/home/hatch/workspace/forage-mastercard", exist_ok=True)
out = "/home/hatch/workspace/forage-mastercard/phishing-awareness-training.pptx"
prs.save(out)
print("saved", out, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))
