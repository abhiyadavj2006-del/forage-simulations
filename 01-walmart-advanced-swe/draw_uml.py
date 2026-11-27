#!/usr/bin/env python3
"""Draw the Walmart Forage Task 2 UML class diagram as a vector PDF (A3 landscape).

Design: Strategy pattern for processing modes and database connections,
Factory pattern for creating them, processor depends on abstractions (SOLID).
"""
import math
from reportlab.lib.pagesizes import landscape, A3
from reportlab.lib.colors import black, HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

OUT = "/home/hatch/workspace/forage-walmart/data-processor-uml.pdf"
PAGE_W, PAGE_H = landscape(A3)  # 1190.55 x 841.89

FONT, BOLD = "Helvetica", "Helvetica-Bold"
FS_TITLE, FS_BODY, FS_SMALL = 10, 8, 8
LH = 11
PAD = 6
GREY = HexColor("#555555")

c = canvas.Canvas(OUT, pagesize=landscape(A3))
boxes = {}  # name -> (x, bottom, right, top)


def wrap(text, max_w, font=FONT, size=FS_BODY):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


def draw_class(name, x, top, w, title_lines, sections):
    """sections: list of lists of raw lines. Returns bottom y."""
    max_w = w - 2 * PAD
    title = []
    for t in title_lines:
        title += wrap(t, max_w, BOLD, FS_TITLE)
    body = []
    for sec in sections:
        sec_lines = []
        for raw in sec:
            sec_lines += wrap(raw, max_w)
        body.append(sec_lines)
    title_h = len(title) * LH + 8
    sec_h = [len(s) * LH + 6 for s in body]
    total = title_h + sum(sec_h)
    bottom = top - total
    # outer rect
    c.setStrokeColor(black)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setLineWidth(1)
    c.rect(x, bottom, w, total, stroke=1, fill=1)
    # title
    y = top - 4 - FS_TITLE
    c.setFont(BOLD, FS_TITLE)
    c.setFillColor(black)
    for line in title:
        c.drawCentredString(x + w / 2, y, line)
        y -= LH
    # divider under title
    div_y = top - title_h
    c.line(x, div_y, x + w, div_y)
    # sections
    y = div_y - 3 - FS_BODY
    for i, sec_lines in enumerate(body):
        c.setFont(FONT, FS_BODY)
        for line in sec_lines:
            c.drawString(x + PAD, y, line)
            y -= LH
        if i < len(body) - 1:
            div2 = y + LH - 3
            c.line(x, div2, x + w, div2)
            y -= 3
    boxes[name] = (x, bottom, x + w, top)
    return bottom


def _arrowhead(tip, direction, kind):
    """direction: unit (dx, dy) of travel. kind: 'vee' (open) or 'triangle' (empty)."""
    dx, dy = direction
    tx, ty = tip
    size = 11
    # base centre behind the tip
    bx, by = tx - dx * size, ty - dy * size
    # perpendicular
    px, py = -dy, dx
    half = 5.5 if kind == "vee" else 6.5
    left = (bx + px * half, by + py * half)
    right = (bx - px * half, by - py * half)
    if kind == "vee":
        c.line(tx, ty, left[0], left[1])
        c.line(tx, ty, right[0], right[1])
    else:  # empty triangle
        p = c.beginPath()
        p.moveTo(tx, ty)
        p.lineTo(left[0], left[1])
        p.lineTo(right[0], right[1])
        p.close()
        c.setFillColor(HexColor("#FFFFFF"))
        c.setStrokeColor(black)
        c.drawPath(p, stroke=1, fill=1)


def polyline(points, dashed=False, end=None):
    """points: list of (x, y). end: None | 'vee' | 'triangle' (arrow at last point)."""
    c.setStrokeColor(black)
    c.setLineWidth(1)
    c.setDash(3, 3) if dashed else c.setDash()
    p = c.beginPath()
    p.moveTo(points[0][0], points[0][1])
    for pt in points[1:]:
        p.lineTo(pt[0], pt[1])
    c.drawPath(p, stroke=1, fill=0)
    c.setDash()
    if end:
        (x1, y1), (x2, y2) = points[-2], points[-1]
        d = math.hypot(x2 - x1, y2 - y1)
        _arrowhead((x2, y2), ((x2 - x1) / d, (y2 - y1) / d), end)


def label(text, x, y):
    c.setFont(FONT, FS_SMALL)
    c.setFillColor(black)
    c.drawString(x, y, text)


def cx(name):
    x, b, r, t = boxes[name]
    return (x + r) / 2


# ---------------------------------------------------------------- title
c.setFont(BOLD, 16)
c.setFillColor(black)
c.drawCentredString(PAGE_W / 2, PAGE_H - 32, "Walmart Data Processor \u2014 UML Class Diagram")
c.setFont(FONT, 10)
c.setFillColor(GREY)
c.drawCentredString(PAGE_W / 2, PAGE_H - 48, "Task 2: Software Architecture  \u00b7  Forage")

# ---------------------------------------------------------------- row 1
ROW1_TOP = PAGE_H - 66
draw_class("Datapoint", 40, ROW1_TOP, 190,
           ["Datapoint"],
           [["- rawData : String", "- processedData : String"],
            ["+ getRawData() : String", "+ getProcessedData() : String",
             "+ setProcessedData(data : String)"]])
draw_class("ModeIdentifier", 300, ROW1_TOP, 170,
           ["<<enumeration>>", "ModeIdentifier"],
           [["DUMP", "PASSTHROUGH", "VALIDATE"]])
draw_class("DatabaseIdentifier", 540, ROW1_TOP, 190,
           ["<<enumeration>>", "DatabaseIdentifier"],
           [["POSTGRES", "REDIS", "ELASTIC"]])
draw_class("Note", 950, ROW1_TOP, 200,
           ["Design notes"],
           [["- Strategy pattern: modes and databases are interchangeable strategies.",
             "- Factory pattern: new modes / databases are added via factories (Open-Closed).",
             "- Processor depends on abstractions (Dependency Inversion, SOLID)."]])

# ---------------------------------------------------------------- row 2
ROW2_TOP = 660
draw_class("ModeFactory", 40, ROW2_TOP, 200,
           ["ModeFactory"],
           [["+ createMode(id : ModeIdentifier) : ProcessingMode"]])
draw_class("DataProcessor", 475, ROW2_TOP, 240,
           ["DataProcessor"],
           [["- currentMode : ProcessingMode",
             "- currentDatabase : DatabaseConnection",
             "- modeFactory : ModeFactory",
             "- databaseFactory : DatabaseFactory"],
            ["+ configure(mode : ModeIdentifier, database : DatabaseIdentifier)",
             "+ process(data : Datapoint)"]])
draw_class("DatabaseFactory", 950, ROW2_TOP, 200,
           ["DatabaseFactory"],
           [["+ createDatabase(id : DatabaseIdentifier) : DatabaseConnection"]])

# ---------------------------------------------------------------- row 3
ROW3_TOP = 520
draw_class("ProcessingMode", 214, ROW3_TOP, 200,
           ["<<interface>>", "ProcessingMode"],
           [["+ process(data : Datapoint, database : DatabaseConnection)"]])
draw_class("DatabaseConnection", 775, ROW3_TOP, 200,
           ["<<interface>>", "DatabaseConnection"],
           [["+ connect()", "+ insert(data : Datapoint)",
             "+ validate(data : Datapoint) : boolean"]])

# ---------------------------------------------------------------- row 4
ROW4_TOP = 400
mode_x = [40, 227, 414]
for name, x in zip(["DumpMode", "PassthroughMode", "ValidateMode"], mode_x):
    draw_class(name, x, ROW4_TOP, 175,
               [name],
               [["+ process(data : Datapoint, database : DatabaseConnection)"]])
db_x = [601, 788, 975]
db_attrs = {"PostgresConnection": ["- connectionString : String"],
            "RedisConnection": ["- host : String", "- port : int"],
            "ElasticConnection": ["- clusterUrl : String"]}
for name, x in zip(["PostgresConnection", "RedisConnection", "ElasticConnection"], db_x):
    draw_class(name, x, ROW4_TOP, 175,
               [name],
               [db_attrs[name],
                ["+ connect()", "+ insert(data : Datapoint)",
                 "+ validate(data : Datapoint) : boolean"]])

# ---------------------------------------------------------------- edges
# Processor -> interfaces (elbow associations)
proc_bottom = boxes["DataProcessor"][1]
pm_top = boxes["ProcessingMode"][3]
db_top = boxes["DatabaseConnection"][3]
polyline([(540, proc_bottom), (540, 540), (cx("ProcessingMode"), 540),
          (cx("ProcessingMode"), pm_top)], end="vee")
label("currentMode  1", cx("ProcessingMode") + 8, 543)
polyline([(650, proc_bottom), (650, 532), (cx("DatabaseConnection"), 532),
          (cx("DatabaseConnection"), db_top)], end="vee")
label("currentDatabase  1", cx("DatabaseConnection") + 8, 535)

# Processor -> factories (horizontal associations)
mf_right = boxes["ModeFactory"][2]
mf_cy = (boxes["ModeFactory"][1] + boxes["ModeFactory"][3]) / 2
df_left = boxes["DatabaseFactory"][0]
df_cy = (boxes["DatabaseFactory"][1] + boxes["DatabaseFactory"][3]) / 2
proc_left = boxes["DataProcessor"][0]
proc_right = boxes["DataProcessor"][2]
proc_cy = (boxes["DataProcessor"][1] + boxes["DataProcessor"][3]) / 2
polyline([(proc_left, proc_cy), (mf_right, mf_cy)], end="vee")
label("modeFactory  1", 300, proc_cy + 6)
polyline([(proc_right, proc_cy), (df_left, df_cy)], end="vee")
label("databaseFactory  1", 780, proc_cy + 6)

# Realizations: implementations -> interfaces (dashed, empty triangle)
mid_y = (boxes["ProcessingMode"][1] + ROW4_TOP) / 2  # between row 3 bottom and row 4 top
pm_bottom = boxes["ProcessingMode"][1]
db_bottom = boxes["DatabaseConnection"][1]
for name, tx in [("DumpMode", 280), ("PassthroughMode", cx("ProcessingMode")),
                 ("ValidateMode", 350)]:
    top = boxes[name][3]
    polyline([(cx(name), top), (cx(name), mid_y), (tx, mid_y), (tx, pm_bottom)],
             dashed=True, end="triangle")
for name, tx in [("PostgresConnection", 830), ("RedisConnection", cx("DatabaseConnection")),
                 ("ElasticConnection", 920)]:
    top = boxes[name][3]
    polyline([(cx(name), top), (cx(name), mid_y), (tx, mid_y), (tx, db_bottom)],
             dashed=True, end="triangle")

# Factories create (dashed dependencies)
mf_bottom = boxes["ModeFactory"][1]
df_bottom = boxes["DatabaseFactory"][1]
polyline([(140, mf_bottom), (140, 580), (250, 580), (250, pm_top)],
         dashed=True, end="vee")
label("creates", 145, 583)
polyline([(1050, df_bottom), (1050, 580), (940, 580), (940, db_top)],
         dashed=True, end="vee")
label("creates", 945, 583)

# Processor uses enums (dashed dependencies)
proc_top = boxes["DataProcessor"][3]
mi_bottom = boxes["ModeIdentifier"][1]
di_bottom = boxes["DatabaseIdentifier"][1]
polyline([(550, proc_top), (cx("ModeIdentifier"), mi_bottom)], dashed=True, end="vee")
label("uses", 470, 690)
polyline([(640, proc_top), (cx("DatabaseIdentifier"), di_bottom)], dashed=True, end="vee")
label("uses", 648, 690)

# Note -> processor (dashed, no arrow)
note_bottom = boxes["Note"][1]
polyline([(960, note_bottom), (700, proc_top)], dashed=True)

# ---------------------------------------------------------------- footer
c.setFont(FONT, 8)
c.setFillColor(GREY)
c.drawCentredString(
    PAGE_W / 2, 30,
    "Walmart Advanced Software Engineering \u2014 Forage Task 2  \u00b7  "
    "Dynamically reconfigurable data processor: Strategy + Factory patterns, SOLID design")

# ---------------------------------------------------------------- checks
for name, (x, b, r, t) in boxes.items():
    assert 0 <= x and r <= PAGE_W and 0 <= b and t <= PAGE_H, f"{name} out of page"
names = list(boxes)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = boxes[names[i]], boxes[names[j]]
        overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
        assert not overlap, f"boxes overlap: {names[i]} vs {names[j]}"

c.showPage()
c.save()
print("PDF written:", OUT)
print("boxes:", {k: [round(v) for v in val] for k, val in boxes.items()})
print("ALL CHECKS PASSED")
