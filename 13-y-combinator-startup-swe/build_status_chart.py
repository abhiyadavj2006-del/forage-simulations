"""Bar chart of status changes by card (top 20) from the computed counts.

Data source: /home/hatch/workspace/forage-yc/status_changes.json — computed by plain-text
parsing of the Shiptivity dump (see compute_status_changes.py). No database was loaded or run.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("/home/hatch/workspace/forage-yc/status_changes.json", encoding="utf-8") as f:
    data = json.load(f)

top = data["top20"]
names = [f"{t['name']} (#{t['card_id']})" for t in top]
counts = [t["changes"] for t in top]

fig, ax = plt.subplots(figsize=(12, 8))
bars = ax.barh(names[::-1], counts[::-1], color="#2f6fbd", height=0.62)
ax.set_xlabel("Number of status changes")
ax.set_title(
    "Number of Status Changes by Card — Top 20 of 200 cards\n"
    f"286 status changes across 162 cards "
    "(creation rows and priority-only moves excluded)",
    fontsize=13,
    pad=14,
)
ax.set_xlim(0, max(counts) + 1)
ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.set_axisbelow(True)
for bar, n in zip(bars, counts[::-1]):
    ax.text(bar.get_width() + 0.08, bar.get_y() + bar.get_height() / 2, str(n),
            va="center", fontsize=10)
plt.tight_layout()
out = "/home/hatch/workspace/forage-yc/status-changes-by-card.png"
plt.savefig(out, dpi=150)
print(f"wrote {out}")
