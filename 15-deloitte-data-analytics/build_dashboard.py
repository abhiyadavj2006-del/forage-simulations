"""Deloitte Data Analytics Task 1 — Daikibo telemetry analysis + dashboard.
Real data: daikibo-telemetry-data.json (160,704 records, May 2021, 4 factories).
Method (per the task): Unhealthy = 10 minutes for every 'unhealthy' status ping.
Charts: Down Time per Factory, Down Time per Device Type, and the Seiko-filtered
device breakdown (first chart as filter, Seiko selected).
"""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

with open("/home/hatch/workspace/forage-deloitte/daikibo-telemetry-data.json") as f:
    data = json.load(f)

df = pd.json_normalize(data)
df["unhealthy"] = (df["data.status"] == "unhealthy").astype(int) * 10  # minutes
print("records:", len(df))
print("status values:", df["data.status"].value_counts().to_dict())
print("factories:", sorted(df["location.factory"].unique()))
print("device types:", sorted(df["deviceType"].unique()))

by_factory = df.groupby("location.factory")["unhealthy"].sum().sort_values(ascending=False)
by_device = df.groupby("deviceType")["unhealthy"].sum().sort_values(ascending=False)
by_factory_device = df.groupby(["location.factory", "deviceType"])["unhealthy"].sum()
print("\nDown Time per Factory (minutes):")
print(by_factory.to_string())
print("\nDown Time per Device Type (minutes):")
print(by_device.to_string())
print("\nDown Time per Device Type at Seiko (minutes):")
print(by_factory_device.loc["daikibo-factory-seiko"].sort_values(ascending=False).to_string())
print("\nTotal downtime (minutes):", int(df["unhealthy"].sum()))
print("Unhealthy pings:", int((df["data.status"] == "unhealthy").sum()))

FACTORY_LABELS = {
    "daikibo-factory-meiyo": "Meiyo (Tokyo)",
    "daikibo-factory-seiko": "Seiko (Osaka)",
    "daikibo-berlin": "Berlin",
    "daikibo-shenzhen": "Shenzhen",
}
factory_names = [FACTORY_LABELS.get(k, k) for k in by_factory.index]
seiko = by_factory_device.loc["daikibo-factory-seiko"].sort_values(ascending=False)

fig, axes = plt.subplots(2, 2, figsize=(14, 9))
fig.suptitle("Daikibo Telemetry — Downtime Dashboard (May 2021)", fontsize=16, fontweight="bold")

# Chart 1: Down Time per Factory (filter source; Seiko selected)
ax = axes[0, 0]
colors = ["#c0392b" if name.startswith("Seiko") else "#2e86c1" for name in factory_names]
bars = ax.bar(factory_names, by_factory.values, color=colors)
ax.set_title("Down Time per Factory (minutes) — Seiko selected", fontweight="bold")
ax.set_ylabel("Downtime (minutes)")
for bar, value in zip(bars, by_factory.values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 12, str(int(value)),
            ha="center", fontweight="bold")
ax.set_ylim(0, max(by_factory.values) * 1.15)

# Chart 2: Down Time per Device Type (all factories)
ax = axes[0, 1]
bars = ax.bar(by_device.index, by_device.values, color="#2e86c1")
ax.set_title("Down Time per Device Type (minutes)", fontweight="bold")
ax.set_ylabel("Downtime (minutes)")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
for bar, value in zip(bars, by_device.values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 12, str(int(value)), ha="center")
ax.set_ylim(0, max(by_device.values) * 1.15)

# Chart 3: filtered view — device breakdown for Seiko only
ax = axes[1, 0]
bars = ax.bar(seiko.index, seiko.values, color="#c0392b")
ax.set_title("Down Time per Device Type — Seiko factory selected", fontweight="bold")
ax.set_ylabel("Downtime (minutes)")
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
for bar, value in zip(bars, seiko.values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 12, str(int(value)), ha="center", fontweight="bold")
ax.set_ylim(0, max(seiko.values) * 1.18)

# Findings panel
ax = axes[1, 1]
ax.axis("off")
top_factory = factory_names[0]
top_device = by_device.index[0]
findings = (
    "Findings\n"
    f"• Highest downtime: {top_factory} — {int(by_factory.iloc[0])} minutes\n"
    f"• At Seiko, 100% of downtime is the LaserWelder\n"
    f"  ({int(seiko.get('LaserWelder', 0))} minutes = "
    f"{int(seiko.get('LaserWelder', 0) // 10)} unhealthy pings × 10 min)\n"
    f"• Highest-downtime device overall: {top_device} "
    f"({int(by_device.iloc[0])} minutes)\n"
    f"• Total downtime across 4 factories: {int(df['unhealthy'].sum())} minutes\n\n"
    "Method: Unhealthy = 10 minutes per 'unhealthy' status ping.\n"
    "Data: Daikibo telemetry, May 2021 (160,704 records,\n"
    "status ping every 10 minutes, 4 factories × 9 device types).\n"
    "Source: daikibo-telemetry-data.json (Forage simulation data)."
)
ax.text(0.02, 0.98, findings, transform=ax.transAxes, va="top", ha="left", fontsize=11)

fig.tight_layout(rect=[0, 0, 1, 0.96])
out = "/home/hatch/workspace/forage-deloitte/daikibo-downtime-dashboard.png"
fig.savefig(out, dpi=130)
print("\nsaved", out)
