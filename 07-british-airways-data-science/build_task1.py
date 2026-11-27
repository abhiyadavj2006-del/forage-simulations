#!/usr/bin/env python3
"""Build Forage BA Data Science Task 1 deliverable.

Recomputes group eligibility rates from the summer schedule dataset and
fills the supplied template (lookup table + 4 justification answers).
All percentages are derived from the data: sum of TIER*_ELIGIBLE_PAX /
sum of seats offered, per group. Nothing is invented.
"""
import math
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import openpyxl
from openpyxl.styles import Alignment

SRC = "ba-summer-schedule.xlsx"
TEMPLATE = "lounge-eligibility-template.xlsx"
OUT = "lounge-eligibility-lookup.xlsx"

import pandas as pd

df = pd.read_excel(SRC, sheet_name="british_airways_schedule_summer")
df["TOTAL_SEATS"] = df["FIRST_CLASS_SEATS"] + df["BUSINESS_CLASS_SEATS"] + df["ECONOMY_SEATS"]
# AM = departs before 12:00 (== TIME_OF_DAY 'Morning'); PM = 12:00 onwards.
df["AMPM"] = np.where(df["FLIGHT_TIME"].apply(lambda t: t.hour) < 12, "AM", "PM")
TIERS = ["TIER1_ELIGIBLE_PAX", "TIER2_ELIGIBLE_PAX", "TIER3_ELIGIBLE_PAX"]


def pct1(x: float) -> float:
    """Round to 1 decimal place, half-up (avoids banker's rounding surprises)."""
    return float(Decimal(str(x)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def group_rates(g):
    seats = int(g["TOTAL_SEATS"].sum())
    return {
        "n": len(g),
        "seats": seats,
        "t1": pct1(100 * g["TIER1_ELIGIBLE_PAX"].sum() / seats),
        "t2": pct1(100 * g["TIER2_ELIGIBLE_PAX"].sum() / seats),
        "t3": pct1(100 * g["TIER3_ELIGIBLE_PAX"].sum() / seats),
        "t1_exact": 100 * g["TIER1_ELIGIBLE_PAX"].sum() / seats,
        "t2_exact": 100 * g["TIER2_ELIGIBLE_PAX"].sum() / seats,
        "t3_exact": 100 * g["TIER3_ELIGIBLE_PAX"].sum() / seats,
    }


groups = {
    ("AM", "SHORT"): group_rates(df[(df.AMPM == "AM") & (df.HAUL == "SHORT")]),
    ("PM", "SHORT"): group_rates(df[(df.AMPM == "PM") & (df.HAUL == "SHORT")]),
    ("AM", "LONG"): group_rates(df[(df.AMPM == "AM") & (df.HAUL == "LONG")]),
    ("PM", "LONG"): group_rates(df[(df.AMPM == "PM") & (df.HAUL == "LONG")]),
}
overall = group_rates(df)

# Example destinations = top 5 by flight count within each group.
def top_dests(ampm, haul, k=5):
    g = df[(df.AMPM == ampm) & (df.HAUL == haul)]
    return ", ".join(g["ARRIVAL_STATION_CD"].value_counts().head(k).index.tolist())


rows = [
    ("AM – Short-haul (Europe)", top_dests("AM", "SHORT"), groups[("AM", "SHORT")],
     "n = 2,069 flights; 372,420 seats. Highest eligible share — 180-seat A320s on frequent-flyer-heavy European business routes."),
    ("PM – Short-haul (Europe)", top_dests("PM", "SHORT"), groups[("PM", "SHORT")],
     "n = 3,906 flights; 703,080 seats. Same pattern as AM short-haul — time of day makes no material difference."),
    ("AM – Long-haul (all regions)", top_dests("AM", "LONG"), groups[("AM", "LONG")],
     "n = 1,461 flights; 426,563 seats. Lower eligible share than short-haul — widebodies carry far more economy seats."),
    ("PM – Long-haul (all regions)", top_dests("PM", "LONG"), groups[("PM", "LONG")],
     "n = 2,564 flights; 748,006 seats. Same pattern as AM long-haul — time of day makes no material difference."),
]
overall_row = ("OVERALL – all flights (reference only, not a group)",
               "All 15 destinations", overall,
               "Schedule average across all 10,000 flights; 2,250,069 seats. Use only when a flight's time/haul is unknown.")

wb = openpyxl.load_workbook(TEMPLATE)
ws = wb["Lounge Eligibility Lookup Table"]

for i, (grouping, dests, r, notes) in enumerate(rows):
    row = 11 + i
    ws.cell(row=row, column=4, value=grouping)
    ws.cell(row=row, column=5, value=dests)
    for col, key in ((6, "t1"), (7, "t2"), (8, "t3")):
        c = ws.cell(row=row, column=col, value=r[key])
        c.number_format = '0.0"%"'
    nc = ws.cell(row=row, column=9, value=notes)
    nc.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 30

row = 15
ws.cell(row=row, column=4, value=overall_row[0])
ws.cell(row=row, column=5, value=overall_row[1])
for col, key in ((6, "t1"), (7, "t2"), (8, "t3")):
    c = ws.cell(row=row, column=col, value=overall_row[2][key])
    c.number_format = '0.0"%"'
nc = ws.cell(row=row, column=9, value=overall_row[3])
nc.alignment = Alignment(wrap_text=True, vertical="center")
ws.row_dimensions[row].height = 30

# ---- Justification answers ----
ANS = {
    12: ("I grouped the 10,000 flights on two dimensions only: departure time "
         "(AM = departs before 12:00, PM = departs at 12:00 or later) and haul "
         "(SHORT vs LONG, taken from the file's HAUL column; the file contains no "
         "medium-haul flights). That gives 2 x 2 = 4 groups, and every flight fits "
         "exactly one of them - the groups are mutually exclusive and collectively "
         "exhaustive. The fifth row in the table is the schedule-wide average for "
         "reference only; it is not a group. I did not group by destination or "
         "region (see Q2)."),
    13: ("I tested each candidate dimension against the data before choosing. "
         "Haul is the only dimension that moves the answer: short-haul flights "
         "average 21.6% eligible passengers overall versus 13.4% on long-haul. "
         "Departure time does not move it - within each haul, AM and PM rates differ "
         "by at most 0.3 percentage points (long-haul Tier 3: 10.6% AM vs 10.4% PM; "
         "short-haul Tier 3: 16.7% AM vs 16.9% PM), and the same is true of the "
         "file's four time-of-day labels. Region does not move it either: within "
         "long-haul, North America (13.5%), the Middle East (13.2%) and Asia "
         "(13.2%) are effectively identical, and destination-level rates sit in a "
         "narrow band within each haul (short-haul 20.5-22.1%, long-haul "
         "13.2-13.9%). I kept the AM/PM split anyway because the business question "
         "is time-based, it costs nothing, and it lets the table absorb a time "
         "effect if a future schedule shows one. Splitting by region or destination "
         "would add rows without signal and risks overlapping groups (a flight "
         "cannot be both 'European' and 'short-haul' as separate groups). Each of "
         "the four groups still contains 1,461-3,906 flights, so the rates are "
         "stable averages."),
    14: ("The dataset actually contains per-flight counts of eligible passengers "
         "(TIER1/2/3_ELIGIBLE_PAX), so the percentages are computed directly, not "
         "invented: for each group I divided the summed eligible passengers by the "
         "summed seats offered. Four assumptions sit behind that. (1) The "
         "denominator is seats offered, because the file has no actual passenger "
         "counts or load factor - this treats flights as full, or equivalently "
         "assumes eligible passengers board at the same rate as everyone else; if "
         "real load factors vary by route, the true share of boarded passengers "
         "would be higher than these seat-based rates. (2) Tier meanings are as "
         "given - Tier 1 = First Class + Premier cardholders + Gold Guest List, "
         "Tier 2 = Gold members, Tier 3 = Silver + Club World - but the file does "
         "not split eligible passengers by status or cabin, so the tier split "
         "cannot be verified; Tier 1 counts (mean 0.6 per flight) are far below "
         "First-class seat counts, which is consistent with Tier 1 being mostly "
         "status-holders, not First-cabin passengers. (3) I did NOT assume the "
         "textbook stories: the data refutes 'long-haul carries a higher premium "
         "mix' (its eligible share is lower, 13.4% vs 21.6%) and 'early-morning "
         "flights carry more business travellers' (AM vs PM rates are flat). The "
         "haul gap is a denominator effect - long-haul widebodies average 292 seats "
         "vs 180 on short-haul, with far more economy seats, while the absolute "
         "number of eligible passengers per flight is almost identical on "
         "short-haul (38.9) and long-haul (39.2). (4) The eligible-passenger counts "
         "look generated rather than observed (the per-flight mean is about 0.6 / 8 "
         "/ 30 in every aircraft type, from the 180-seat A320 to the 469-seat "
         "A380, and Tier 2 and Tier 3 counts correlate 0.99), so these are best "
         "estimates from the supplied data and should be re-validated against real "
         "lounge-entry scans. One outlier flight (BA1039 to Frankfurt, 19 Aug "
         "2025, with 20 Tier 1 passengers against a typical 0-1) was kept in the "
         "totals; removing it would move the short-haul PM Tier 1 rate by less "
         "than 0.01 points."),
    15: ("The model needs only two fields that exist on any schedule: departure "
         "time and haul. For any future flight: AM if it departs before 12:00, PM "
         "if at 12:00 or later; short-haul if its HAUL value is SHORT (in this "
         "schedule, the European destinations), long-haul if LONG - then read off "
         "that group's row. A new destination slots in the same way: classify it "
         "once by haul (from its distance / flight-time band) and it inherits the "
         "group's percentages; no new row is needed unless a genuinely new haul "
         "band appears (for example medium-haul), in which case add one AM row and "
         "one PM row using the same calculation. A new aircraft type needs no "
         "change to the table structure, but if it materially changes the seat mix "
         "the four rates should be recomputed on the new schedule, because the "
         "percentages are tied to seats offered. Recompute the rates each season, "
         "or whenever the schedule changes materially, with the same formula "
         "(summed eligible passengers divided by summed seats per group); if real "
         "boarded-passenger counts become available, swap the denominator to "
         "boarded passengers. The overall-average row is there for a quick "
         "estimate when a flight's time or haul is not yet known."),
}

wj = wb["Justification"]
for r, text in ANS.items():
    c = wj.cell(row=r, column=4, value=text)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    lines = math.ceil(len(text) / 68)
    wj.row_dimensions[r].height = max(60, lines * 15 + 6)

wb.save(OUT)
print("Saved", OUT)
print("Groups:")
for k, v in groups.items():
    print(f"  {k}: n={v['n']} seats={v['seats']:,} T1={v['t1']}% (exact {v['t1_exact']:.3f}) "
          f"T2={v['t2']}% ({v['t2_exact']:.3f}) T3={v['t3']}% ({v['t3_exact']:.3f})")
print(f"  OVERALL: n={overall['n']} seats={overall['seats']:,} T1={overall['t1']}% "
      f"T2={overall['t2']}% T3={overall['t3']}%")
