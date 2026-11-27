#!/usr/bin/env python3
"""Build the 7 slides for the Tata Data Visualisation Task 4 narrated video.
All fig.text / patch coordinates are FIGURE FRACTIONS (0-1)."""
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

BASE = os.path.expanduser("~/workspace/forage-tata-viz")
OUT = os.path.join(BASE, "task4-slides")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(BASE, "task3_aggregates.json")) as f:
    A = json.load(f)

NAVY = "#1F3864"
TEAL = "#0F766E"
LIGHT = "#E8EEF4"
GREY = "#5A6B7C"
GOLD = "#C9A227"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": GREY,
    "axes.labelcolor": NAVY,
    "xtick.color": NAVY,
    "ytick.color": NAVY,
    "text.color": NAVY,
})


def new_fig():
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor("white")
    return fig


def header(fig, kicker, title, sub=""):
    fig.text(0.043, 0.93, kicker, fontsize=15, color=TEAL, weight="bold",
             ha="left", va="center")
    fig.text(0.043, 0.865, title, fontsize=26, color=NAVY, weight="bold",
             ha="left", va="center")
    if sub:
        fig.text(0.043, 0.805, sub, fontsize=14, color=GREY, ha="left", va="center")
    fig.add_artist(plt.Line2D([0.043, 0.957], [0.775, 0.775], color=TEAL, lw=2.5,
                               transform=fig.transFigure, clip_on=False))


def footer(fig, n):
    fig.text(0.957, 0.035, f"{n} / 7", fontsize=12, color=GREY, ha="right", va="center")
    fig.text(0.043, 0.035, "Tata iQ  |  Data Visualisation: Empowering Business with Effective Insights",
             fontsize=12, color=GREY, ha="left", va="center")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=100)
    plt.close(fig)
    print("saved", name)


# ---------------------------------------------------------------- slide 0: title
fig = new_fig()
fig.add_artist(Rectangle((0, 0), 1, 1, facecolor=NAVY, edgecolor="none",
                         transform=fig.transFigure, zorder=0))
fig.text(0.5, 0.78, "Data Visualisation", fontsize=46, color="white",
         weight="bold", ha="center", va="center")
fig.text(0.5, 0.675, "Empowering Business with Effective Insights",
         fontsize=25, color="#BFD9D6", ha="center", va="center")
fig.add_artist(plt.Line2D([0.34, 0.66], [0.60, 0.60], color=GOLD, lw=3,
                          transform=fig.transFigure, clip_on=False))
fig.text(0.5, 0.52, "Findings for the CEO and CMO", fontsize=22, color="white",
         ha="center", va="center")
fig.text(0.5, 0.44, "Online retail store  |  December 2010 – December 2011",
         fontsize=17, color="#BFD9D6", ha="center", va="center")
fig.text(0.5, 0.33, "Tata iQ  •  Presented by the Data Analytics team",
         fontsize=15, color="#8FB3B0", ha="center", va="center")
fig.text(0.5, 0.10, "All figures from the cleaned transaction dataset (531,283 rows)",
         fontsize=13, color="#8FB3B0", ha="center", va="center")
save(fig, "slide0-title.png")

# ------------------------------------------------------- slide 1: intro / data at a glance
fig = new_fig()
header(fig, "INTRODUCTION", "The data, cleaned before analysis",
       "Every figure in this presentation comes from the cleaned dataset.")
stats = [
    ("541,909", "transactions\nin the raw file"),
    ("531,283", "clean transactions\nafter removing returns\nand bad prices"),
    ("£10.67m", "cleaned total revenue\n(Quantity × UnitPrice)"),
    ("38", "countries served\nUK = 84.6% of revenue"),
]
for i, (big, small) in enumerate(stats):
    x = 0.043 + i * 0.238
    fig.add_artist(FancyBboxPatch((x, 0.36), 0.215, 0.36,
                                  boxstyle="round,pad=0.008,rounding_size=0.02",
                                  facecolor=LIGHT, edgecolor=TEAL, lw=1.5,
                                  transform=fig.transFigure))
    fig.text(x + 0.1075, 0.63, big, fontsize=28, color=NAVY, weight="bold",
             ha="center", va="center")
    fig.text(x + 0.1075, 0.47, small, fontsize=12.5, color=GREY,
             ha="center", va="center")
fig.text(0.043, 0.28, "Why cleaning mattered: returns alone were hiding almost £900,000 of cancelled sales.",
         fontsize=15, color=NAVY, ha="left", va="center")
fig.text(0.043, 0.22, "Cancelled invoices and negative quantities were removed; zero-price rows were kept (they add £0).",
         fontsize=13, color=GREY, ha="left", va="center")
footer(fig, 2)
save(fig, "slide1-intro.png")

# ---------------------------------------------------------------- slide 2: Q1 line chart
q1 = A["q1"]
months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
vals = [q1[f"2011-{m:02d}"] / 1e6 for m in range(1, 13)]
fig = new_fig()
header(fig, "QUESTION 1  •  CEO", "Monthly revenue, 2011 — the pre-Christmas surge",
       "Total 2011 revenue: £9.84 million  •  Line chart")
ax = fig.add_axes([0.07, 0.16, 0.88, 0.58])
ax.plot(months, vals, color=TEAL, lw=3, marker="o", ms=7, markerfacecolor="white",
        markeredgewidth=2)
ax.fill_between(months, vals, color=TEAL, alpha=0.08)
ax.set_ylabel("Revenue (£ million)", fontsize=14)
ax.set_ylim(0, 1.7)
ax.grid(axis="y", color="#D5DDE6", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=13)
ax.annotate("Peak: November\n£1.51m", xy=(10, 1.509), xytext=(7.6, 1.45),
            fontsize=14, color=NAVY, weight="bold",
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.5))
ax.annotate("December: only 1–9 Dec\n(8 trading days) — not a full month",
            xy=(11, 0.639), xytext=(6.2, 0.18), fontsize=12.5, color="#9A6B00",
            arrowprops=dict(arrowstyle="->", color="#9A6B00", lw=1.2))
footer(fig, 3)
save(fig, "slide2-q1.png")

# ------------------------------------------------------- slide 3: Q2 stacked bar
q2 = A["q2"]
countries = [c["country"] for c in q2]
stack = A["q2_stack"]
labels = ["Regency\nCakestand", "Rabbit\nNight Light", "Snack Boxes\nWoodland",
          "Spaceboy\nLunch Box", "Snack Boxes\nFruits", "All other\nproducts"]
colors = ["#1F3864", "#0F766E", "#2E9E8F", "#7FB069", "#E9C46A", "#CBD5E1"]
fig = new_fig()
header(fig, "QUESTION 2  •  CMO", "Top 10 countries by revenue (excluding the UK)",
       "UK = £9.03m (84.6%) — shown separately so other markets stay visible")
ax = fig.add_axes([0.06, 0.20, 0.90, 0.53])
bottom = [0.0] * len(countries)
for j in range(6):
    seg = [row[j] / 1000.0 for row in stack]
    ax.bar(countries, seg, bottom=bottom, color=colors[j], label=labels[j],
           edgecolor="white", lw=0.6, width=0.72)
    bottom = [b + s for b, s in zip(bottom, seg)]
totals = [c["revenue"] / 1000.0 for c in q2]
for i, t in enumerate(totals):
    ax.text(i, t + 8, f"£{t:,.0f}k", ha="center", va="bottom", fontsize=11.5,
            color=NAVY, weight="bold")
ax.set_ylabel("Revenue (£ thousands)", fontsize=14)
ax.set_ylim(0, 330)
ax.grid(axis="y", color="#D5DDE6", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=12)
plt.setp(ax.get_xticklabels(), rotation=28, ha="right")
ax.legend(loc="upper right", fontsize=10.5, ncol=3, frameon=False)
footer(fig, 4)
save(fig, "slide3-q2.png")

# ------------------------------------------------------- slide 4: Q3 column chart
q3 = A["q3"]
cust = [str(c["customer_id"]) for c in q3]
rev = [c["revenue"] / 1000.0 for c in q3]
fig = new_fig()
header(fig, "QUESTION 3  •  CMO", "Top 10 customers by revenue",
       "Top 10 together: £1.54 million — 14.4% of all revenue")
ax = fig.add_axes([0.06, 0.20, 0.90, 0.53])
bars = ax.bar(cust, rev, color=TEAL, edgecolor=NAVY, lw=0.6, width=0.68)
bars[0].set_color(NAVY)
for i, v in enumerate(rev):
    ax.text(i, v + 6, f"£{v:,.0f}k", ha="center", va="bottom", fontsize=11.5,
            color=NAVY, weight="bold")
ax.set_ylabel("Revenue (£ thousands)", fontsize=14)
ax.set_xlabel("Customer ID", fontsize=14)
ax.set_ylim(0, 315)
ax.grid(axis="y", color="#D5DDE6", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=12.5)
footer(fig, 5)
save(fig, "slide4-q3.png")

# ------------------------------------------------------- slide 5: Q4 bar chart (units)
q4 = A["q4"]
c4 = [c["country"] for c in q4]
u4 = [c["units"] / 1000.0 for c in q4]
fig = new_fig()
header(fig, "QUESTION 4  •  CEO", "Product demand by country — units sold",
       "Excluding the UK (4.73m units)  •  Demand order matches the revenue order")
ax = fig.add_axes([0.16, 0.16, 0.78, 0.57])
ypos = list(range(len(c4)))[::-1]
bars = ax.barh(ypos, u4, color=TEAL, edgecolor=NAVY, lw=0.6, height=0.62)
bars[0].set_color(NAVY)
for i, v in enumerate(u4):
    ax.text(v + 4, len(c4) - 1 - i, f"{v:,.0f}k", va="center", ha="left",
            fontsize=12, color=NAVY, weight="bold")
ax.set_yticks(ypos)
ax.set_yticklabels(c4, fontsize=13)
ax.set_xlabel("Units sold (thousands)", fontsize=14)
ax.set_xlim(0, 235)
ax.grid(axis="x", color="#D5DDE6", lw=0.8)
ax.set_axisbelow(True)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=12)
footer(fig, 6)
save(fig, "slide5-q4.png")

# ------------------------------------------------------- slide 6: conclusion
fig = new_fig()
header(fig, "CONCLUSION", "What we recommend",
       "Four actions, all grounded in the cleaned data.")
items = [
    ("Plan around the peak", "Marketing, stock and staffing build to the September–November surge; expect the February and April dips."),
    ("Expand abroad, led by heroes", "Netherlands, Ireland, Germany and France first — led by the Regency Cakestand and Rabbit Night Light."),
    ("Protect the top 10 customers", "They bring in £1.54m — over 14% of revenue. Personal attention and early access to new lines."),
    ("Fix customer identification", "A quarter of sales has no customer ID. Identifying guest buyers sharpens every customer insight."),
]
y = 0.68
for title, body in items:
    fig.text(0.06, y, "▸", fontsize=20, color=TEAL, ha="left", va="center")
    fig.text(0.10, y + 0.035, title, fontsize=18, color=NAVY, weight="bold",
             ha="left", va="center")
    fig.text(0.10, y - 0.035, body, fontsize=14, color=GREY, ha="left", va="center")
    y -= 0.135
fig.text(0.5, 0.10, "Thank you — happy to take your questions.",
         fontsize=17, color=TEAL, weight="bold", ha="center", va="center")
footer(fig, 7)
save(fig, "slide6-conclusion.png")

print("ALL SLIDES DONE")
