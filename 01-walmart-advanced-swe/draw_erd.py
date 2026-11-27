#!/usr/bin/env python3
"""Draw the Walmart Forage Task 3 ERD as a vector PDF (A3 landscape).

Normalized relational schema (3NF) for the Walmart pet department:
- Product supertype with PetFood / PetToy / PetApparel subtype tables
  (class-table inheritance: no nulls, no redundancy).
- M:N relationships resolved via junction tables (ProductAnimal,
  TransactionProduct, ShipmentProduct); ShipmentProduct carries quantity.
- Shipment references Location twice (origin and destination).
"""
import math
from reportlab.lib.pagesizes import landscape, A3
from reportlab.lib.colors import black, HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

OUT = "/home/hatch/workspace/forage-walmart/pet-department-erd.pdf"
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


def draw_table(name, x, top, w, attrs):
    """Entity box: bold title, divider, attribute lines. Returns bottom y."""
    max_w = w - 2 * PAD
    title = wrap(name, max_w, BOLD, FS_TITLE)
    body = []
    for raw in attrs:
        body += wrap(raw, max_w)
    title_h = len(title) * LH + 8
    body_h = len(body) * LH + 6
    total = title_h + body_h
    bottom = top - total
    c.setStrokeColor(black)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setLineWidth(1)
    c.rect(x, bottom, w, total, stroke=1, fill=1)
    y = top - 4 - FS_TITLE
    c.setFont(BOLD, FS_TITLE)
    c.setFillColor(black)
    for line in title:
        c.drawCentredString(x + w / 2, y, line)
        y -= LH
    div_y = top - title_h
    c.line(x, div_y, x + w, div_y)
    y = div_y - 3 - FS_BODY
    c.setFont(FONT, FS_BODY)
    for line in body:
        c.drawString(x + PAD, y, line)
        y -= LH
    boxes[name] = (x, bottom, x + w, top)
    return bottom


def _arrowhead(tip, direction, kind):
    dx, dy = direction
    tx, ty = tip
    size = 11
    bx, by = tx - dx * size, ty - dy * size
    px, py = -dy, dx
    half = 5.5 if kind == "vee" else 6.5
    left = (bx + px * half, by + py * half)
    right = (bx - px * half, by - py * half)
    if kind == "vee":
        c.line(tx, ty, left[0], left[1])
        c.line(tx, ty, right[0], right[1])
    else:
        p = c.beginPath()
        p.moveTo(tx, ty)
        p.lineTo(left[0], left[1])
        p.lineTo(right[0], right[1])
        p.close()
        c.setFillColor(HexColor("#FFFFFF"))
        c.setStrokeColor(black)
        c.drawPath(p, stroke=1, fill=1)


def polyline(points, dashed=False, end=None):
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


def top(name):
    return boxes[name][3]


def bottom(name):
    return boxes[name][1]


def left(name):
    return boxes[name][0]


def right(name):
    return boxes[name][2]


def cx(name):
    x, b, r, t = boxes[name]
    return (x + r) / 2


def cy(name):
    x, b, r, t = boxes[name]
    return (b + t) / 2


# ---------------------------------------------------------------- title
c.setFont(BOLD, 16)
c.setFillColor(black)
c.drawCentredString(PAGE_W / 2, PAGE_H - 32,
                    "Walmart Pet Department \u2014 Entity Relationship Diagram")
c.setFont(FONT, 10)
c.setFillColor(GREY)
c.drawCentredString(PAGE_W / 2, PAGE_H - 48,
                    "Task 3: Relational Database Design  \u00b7  Forage  \u00b7  Normalized to 3NF")

# ---------------------------------------------------------------- tables
# Column 1: manufacturer + product subtypes
draw_table("Manufacturer", 40, 770, 200,
           ["manufacturer_id (PK)", "name"])
draw_table("PetFood", 40, 615, 200,
           ["product_id (PK, FK)", "weight", "flavor", "target_health_condition"])
draw_table("PetToy", 40, 480, 200,
           ["product_id (PK, FK)", "material", "durability"])
draw_table("PetApparel", 40, 345, 200,
           ["product_id (PK, FK)", "color", "size", "care_instructions"])

# Column 2: product supertype
draw_table("Product", 270, 770, 200,
           ["product_id (PK)", "name", "manufacturer_id (FK)"])

# Column 3: animals
draw_table("Animal", 500, 770, 200,
           ["animal_id (PK)", "species", "name"])
draw_table("ProductAnimal", 500, 600, 200,
           ["product_id (PK, FK)", "animal_id (PK, FK)"])

# Column 4: customers + transactions
draw_table("Customer", 730, 770, 200,
           ["customer_id (PK)", "name", "email"])
draw_table("Transaction", 730, 600, 200,
           ["transaction_id (PK)", "transaction_date", "customer_id (FK)"])
draw_table("TransactionProduct", 730, 430, 200,
           ["transaction_id (PK, FK)", "product_id (PK, FK)"])

# Column 5: locations + shipments
draw_table("Location", 960, 770, 200,
           ["location_id (PK)", "name", "zip_code"])
draw_table("Shipment", 960, 600, 200,
           ["shipment_id (PK)", "origin_location_id (FK)", "destination_location_id (FK)"])
draw_table("ShipmentProduct", 960, 430, 200,
           ["shipment_id (PK, FK)", "product_id (PK, FK)", "quantity"])

# Design note
draw_table("Design notes", 40, 230, 430,
           ["- 3NF: Product supertype + subtype tables, so no nullable",
            "  type-specific columns and no redundancy.",
            "- M:N relationships resolved via junction tables.",
            "- ShipmentProduct carries quantity; TransactionProduct",
            "  has none (not required).",
            "- Shipment references Location twice: origin + destination."])

# ---------------------------------------------------------------- edges
# Manufacturer -- Product (1:N)
polyline([(right("Manufacturer"), 760), (left("Product"), 760)])
label("1", 244, 764)
label("N", 262, 764)

# Subtypes -- Product (ISA, empty triangle into Product's left edge)
polyline([(right("PetFood"), cy("PetFood")), (255, cy("PetFood")), (255, 742),
          (left("Product"), 742)], end="triangle")
polyline([(right("PetToy"), cy("PetToy")), (262, cy("PetToy")), (262, 730),
          (left("Product"), 730)], end="triangle")
polyline([(right("PetApparel"), cy("PetApparel")), (269, cy("PetApparel")), (269, 718),
          (left("Product"), 718)], end="triangle")
label("is-a", 274, 748)

# Product -- ProductAnimal (1:N)
polyline([(right("Product"), 700), (485, 700), (485, cy("ProductAnimal")),
          (left("ProductAnimal"), cy("ProductAnimal"))])
label("1", 472, 706)
label("N", 488, 578)

# Animal -- ProductAnimal (1:N)
polyline([(cx("Animal"), bottom("Animal")), (cx("Animal"), top("ProductAnimal"))])
label("1", 604, 700)
label("N", 604, 612)

# Customer -- Transaction (1:N)
polyline([(cx("Customer"), bottom("Customer")), (cx("Customer"), top("Transaction"))])
label("1", 834, 700)
label("N", 834, 612)

# Transaction -- TransactionProduct (1:N)
polyline([(cx("Transaction"), bottom("Transaction")),
          (cx("Transaction"), top("TransactionProduct"))])
label("1", 834, 530)
label("N", 834, 442)

# TransactionProduct -- Product (N:1, long elbow under the middle)
polyline([(left("TransactionProduct"), cy("TransactionProduct")),
          (450, cy("TransactionProduct")), (450, bottom("Product"))])
label("N", 720, cy("TransactionProduct") + 4)
label("1", 454, 700)

# Shipment -- ShipmentProduct (1:N)
polyline([(1100, bottom("Shipment")), (1100, top("ShipmentProduct"))])
label("1", 1104, 530)
label("N", 1104, 442)

# ShipmentProduct -- Product (N:1, elbow below TransactionProduct)
polyline([(left("ShipmentProduct"), cy("ShipmentProduct")),
          (950, cy("ShipmentProduct")), (950, 340), (430, 340),
          (430, bottom("Product"))])
label("N", 940, cy("ShipmentProduct") + 4)
label("1", 434, 700)

# Location -- Shipment, twice: origin + destination (1:N each)
polyline([(1010, bottom("Location")), (1010, top("Shipment"))])
label("origin", 1014, 660)
label("1", 996, 700)
label("N", 996, 612)
polyline([(1050, bottom("Location")), (1050, top("Shipment"))])
label("destination", 1054, 660)
label("1", 1036, 700)
label("N", 1036, 612)

# ---------------------------------------------------------------- footer
c.setFont(FONT, 8)
c.setFillColor(GREY)
c.drawCentredString(
    PAGE_W / 2, 30,
    "Walmart Advanced Software Engineering \u2014 Forage Task 3  \u00b7  "
    "Pet department single source of truth: products, animals, customers, "
    "transactions, shipments")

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
