#!/usr/bin/env python3
"""Render populate_database.py as a code-listing PDF (A4 portrait)."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import black, HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

SRC = "/home/hatch/workspace/forage-walmart/task-4/populate_database.py"
OUT = "/home/hatch/workspace/forage-walmart/data-munging-script.pdf"
PAGE_W, PAGE_H = A4
FONT = "Courier"
FS = 9
LH = 12
MARGIN = 40
CHAR_W = stringWidth("x", FONT, FS)
MAX_CHARS = int((PAGE_W - 2 * MARGIN) // CHAR_W)
GREY = HexColor("#555555")
LIGHT = HexColor("#999999")

with open(SRC, encoding="utf-8") as f:
    raw_lines = f.read().splitlines()

# Wrap any overlong line (continuation indented).
lines = []
for raw in raw_lines:
    if len(raw) <= MAX_CHARS:
        lines.append(raw)
    else:
        head, rest = raw[:MAX_CHARS], raw[MAX_CHARS:]
        lines.append(head)
        while rest:
            chunk, rest = rest[:MAX_CHARS - 4], rest[MAX_CHARS - 4:]
            lines.append("    " + chunk)

c = canvas.Canvas(OUT, pagesize=A4)
c.setTitle("Walmart Forage Task 4 - populate_database.py")
c.setFont("Helvetica-Bold", 14)
c.setFillColor(black)
c.drawString(MARGIN, PAGE_H - 40, "Walmart Forage \u2014 Task 4: Data Munging")
c.setFont("Helvetica", 10)
c.setFillColor(GREY)
c.drawString(MARGIN, PAGE_H - 56,
             "populate_database.py  \u00b7  Python script to populate shipment_database.db")
c.setStrokeColor(GREY)
c.setLineWidth(0.5)
c.line(MARGIN, PAGE_H - 64, PAGE_W - MARGIN, PAGE_H - 64)

y = PAGE_H - 84
c.setFont(FONT, FS)
for num, line in enumerate(lines, start=1):
    if y < 48:
        c.showPage()
        y = PAGE_H - 48
        c.setFont(FONT, FS)
    c.setFillColor(LIGHT)
    c.drawRightString(MARGIN - 8, y, str(num))
    c.setFillColor(black)
    c.drawString(MARGIN, y, line)
    y -= LH

c.setFont("Helvetica", 8)
c.setFillColor(GREY)
c.drawCentredString(PAGE_W / 2, 30,
                    "Walmart Advanced Software Engineering \u2014 Forage Task 4  \u00b7  "
                    "Verified: 45 products, 154 shipments inserted (110 from spreadsheet 0, "
                    "44 from spreadsheets 1 + 2)")
c.showPage()
c.save()
print("PDF written:", OUT, f"({len(lines)} code lines)")
