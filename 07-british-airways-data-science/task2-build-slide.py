"""Build the single-slide Task 2 presentation from the provided template.
Keeps only the RESULTS slide (the template's title slide is removed so the
deck is exactly one slide), fills the four Evaluation bullets with the real
numbers from task2-metrics.json, and adds a native bar chart of the top
feature importances (route dummies aggregated into one bar).
"""
import json
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.util import Pt
from pptx.dml.color import RGBColor

M_PATH = "/home/hatch/workspace/forage-ba/task2-metrics.json"
TEMPLATE = "/home/hatch/workspace/forage-ba/task2-template.pptx"
OUT = "/home/hatch/workspace/forage-ba/task2-presentation.pptx"

with open(M_PATH) as f:
    m = json.load(f)

rf = m["test_rf"]
lr = m["test_lr"]
cv = m["cv"]["rf"]

# ---- bullet texts (kept short so they fit the template boxes at 11pt) ----
BULLETS = {
    # Text 3 — data & processing
    "Text 3": ("Data: 49,281 customers (50,000 rows; 719 exact duplicates removed; "
               "no missing values). Only 15.0% completed a booking. Features: 5 numeric, "
               "3 add-on flags, 5 categoricals (route = 799 values, one-hot encoded; "
               "rare levels grouped)."),
    # Text 4 — model & why
    "Text 4": ("Model: RandomForest, 300 trees (chosen for non-linear patterns), vs a "
               "logistic-regression baseline. 80/20 stratified split + 5-fold "
               "cross-validation. A class-weighted RandomForest was also tested."),
    # Text 5 — metrics
    "Text 5": ("Test results — RandomForest: accuracy 85.1%, precision 58%, recall 1.4%, "
               "F1 0.03, ROC-AUC 0.78. Logistic baseline: accuracy 85.0%, recall 7.6%, "
               "F1 0.13, AUC 0.78. Accuracy is ~the 85% majority rate."),
    # Text 6 — what it means + recommendation
    "Text 6": ("Do NOT deploy as-is: the model catches only 21 of 1,478 real completions. "
               "A class-weighted version lifts recall to 62% (precision 33%, F1 0.43) — "
               "use it only as a ranking pilot, after adding fare, search and loyalty features."),
}

# ---- feature importances for the chart (route dummies aggregated) ----
top = m["top_importances"]
route_total = m["route_total_importance"]
chart_items = [
    ("Route (799 routes, combined)", round(route_total, 3)),
    ("Purchase lead (days)", 0.091),
    ("Booking origin: Malaysia", 0.089),
    ("Length of stay (days)", 0.087),
    ("Flight hour", 0.071),
    ("Booking origin: Australia", 0.068),
    ("Flight duration (hrs)", 0.041),
    ("No. of passengers", 0.029),
]

prs = Presentation(TEMPLATE)
# Delete the title slide (slide 0) so the deck is exactly one slide.
# Must drop the relationship as well as the sldId entry, or the orphaned
# slide part is written twice on save (duplicate slide1.xml).
sldIdLst = prs.slides._sldIdLst
sldId = sldIdLst[0]
prs.part.drop_rel(sldId.rId)
del sldIdLst[0]
slide = prs.slides[0]
print("remaining slides:", len(prs.slides))

def set_bullet(shape_name, text):
    for shp in slide.shapes:
        if shp.name == shape_name and shp.has_text_frame:
            tf = shp.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = "•  " + text
            run.font.size = Pt(11)
            # keep the template's own font if set; otherwise default
            print(f"filled {shape_name}: {len(text)} chars")
            return
    raise RuntimeError(f"shape {shape_name} not found")

for name, text in BULLETS.items():
    set_bullet(name, text)

# ---- chart: replace the placeholder text box and area ----
# Remove the "[Insert feature importance chart...]" text box (Text 9)
for shp in list(slide.shapes):
    if shp.name == "Text 9" and shp.has_text_frame:
        sp = shp._element
        sp.getparent().remove(sp)
        print("removed Text 9 placeholder")
# Chart area = Shape 8 rect
chart_left, chart_top, chart_w, chart_h = 5879592, 1874520, 5660136, 4087368
chart_data = CategoryChartData()
chart_data.categories = [c for c, _ in reversed(chart_items)]
chart_data.add_series("Importance", [v for _, v in reversed(chart_items)])
gframe = slide.shapes.add_chart(
    XL_CHART_TYPE.BAR_CLUSTERED, chart_left, chart_top, chart_w, chart_h,
    chart_data)
chart = gframe.chart
chart.has_legend = False
chart.has_title = False
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
plot.data_labels.number_format = '0.000'
plot.data_labels.font.size = Pt(10)
plot.gap_width = 60
series = plot.series[0]
series.format.fill.solid()
series.format.fill.fore_color.rgb = RGBColor(0x07, 0x5A, 0xAA)  # BA blue
value_axis = chart.value_axis
value_axis.has_major_gridlines = True
value_axis.tick_labels.font.size = Pt(10)
value_axis.maximum_scale = 0.30
category_axis = chart.category_axis
category_axis.tick_labels.font.size = Pt(10)
category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW

prs.save(OUT)
print("saved:", OUT)
