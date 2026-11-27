# Forage — British Airways Data Science, Task 1: Findings

**Task:** Model lounge eligibility at Heathrow Terminal 3 — for any flight on the BA
summer schedule, predict the % of passengers eligible for each lounge tier,
by departure time and destination.
**Files:** `ba-summer-schedule.xlsx` (dataset), `lounge-eligibility-template.xlsx`
(blank template), `lounge-eligibility-lookup.xlsx` (completed deliverable).

## 1. Dataset profile (real numbers)

- **10,000 flights, 17 columns, 0 missing values.** Dates 1 Apr – 30 Oct 2025
  (210 unique dates; ~1,350–1,490 flights/month, fairly even).
- All flights are BA, all depart **LHR** (Heathrow). 15 destinations in 10 countries.
- **HAUL:** SHORT 5,975 flights (59.8%), LONG 4,025 (40.3%). **No medium-haul
  flights exist in the file** — the HAUL column has only these two values, so
  no medium-haul group was needed.
- **Departure time:** Morning 06:00–11:59 (3,530 flights), Lunchtime 12:00–13:59
  (1,192), Afternoon 14:00–17:59 (2,305), Evening 18:00–22:59 (2,973). Hours are
  spread almost evenly 06:00–22:00 (~560–640 flights per hour).
- **Regions:** Europe 5,975 (= all short-haul), North America 2,658, Middle East
  688 (Dubai DXB only), Asia 679 (Tokyo HND only).
- **Destinations:** short-haul (9 European cities) — FRA 714, MUC 691, VIE 682,
  MAD 673, IST 650, BCN 645, AMS 641, CDG 641, ZRH 638. Long-haul (6) — HND 679,
  ORD 675, JFK 664, LAX 666, DFW 653, DXB 688. Every destination has both AM and
  PM departures.
- **Aircraft:** A320 = all 5,975 short-haul flights (180 seats each, 0 First,
  ~10 business). Long-haul: B777 1,878, B787 1,236, A350 535, A380 376.
  First-class seats exist only on some B777/B787 (0–8) and the A380 (14);
  A350s have no First. Business seats: A320 0–20, B777 32–49, B787 31–48,
  A350 56, A380 97. Mean total seats: short-haul 180, long-haul 292.
- **The file DOES contain passenger-eligibility data:** per-flight counts
  `TIER1_ELIGIBLE_PAX` (mean 0.61, max 20), `TIER2_ELIGIBLE_PAX` (mean 7.95,
  max 29), `TIER3_ELIGIBLE_PAX` (mean 30.42, max 92). Total eligible passengers
  in the file: 389,810 out of 2,250,069 seats offered (17.3% overall).

## 2. Groups chosen (mutually exclusive, collectively exhaustive)

Two dimensions only — departure time (AM = before 12:00, PM = 12:00 onwards)
× haul (SHORT / LONG) — giving 4 groups. AM is exactly the file's "Morning"
label (3,530 flights); PM is Lunchtime + Afternoon + Evening (6,470).

| Grouping | Example destinations | Tier 1 % | Tier 2 % | Tier 3 % | Flights | Seats |
|---|---|---|---|---|---|---|
| AM – Short-haul (Europe) | FRA, MUC, BCN, VIE, MAD | 0.3 | 4.4 | 16.7 | 2,069 | 372,420 |
| PM – Short-haul (Europe) | FRA, MAD, VIE, MUC, ZRH | 0.3 | 4.4 | 16.9 | 3,906 | 703,080 |
| AM – Long-haul (all regions) | ORD, DXB, HND, JFK, DFW | 0.2 | 2.8 | 10.6 | 1,461 | 426,563 |
| PM – Long-haul (all regions) | LAX, DXB, HND, JFK, DFW | 0.2 | 2.7 | 10.4 | 2,564 | 748,006 |
| OVERALL – all flights (reference only) | All 15 destinations | 0.3 | 3.5 | 13.5 | 10,000 | 2,250,069 |

**How each % was derived:** for each group, (sum of `TIERn_ELIGIBLE_PAX`) ÷
(sum of seats offered: First + Business + Economy), rounded to 1 decimal place.
No customer data was invented — every percentage comes from the counts in the file.

## 3. Why this grouping — what the data actually showed

- **Haul is the only dimension that matters.** Short-haul averages 21.6%
  eligible overall vs 13.4% long-haul (Tier 3: ~16.8% vs ~10.5%).
- **Departure time does not matter.** Within each haul, AM vs PM differ by at
  most 0.3 pp (long-haul Tier 3: 10.6% AM vs 10.4% PM; short-haul Tier 3:
  16.7% vs 16.9%). The four time-of-day labels show the same flat pattern.
  The AM/PM split was kept anyway: the business question is time-based, it
  costs nothing, and it lets the table absorb a time effect if a future
  schedule shows one.
- **Region does not matter either.** Within long-haul: North America 13.5%,
  Middle East 13.2%, Asia 13.2% eligible overall. Destination-level rates sit
  in a narrow band within each haul (short-haul 20.5–22.1%, long-haul
  13.2–13.9%). Splitting by region/destination would add rows without signal
  — and would create overlapping groups (a flight cannot be both "European"
  and "short-haul" as separate groups).
- **The textbook assumptions were NOT used, because the data refutes them:**
  long-haul does *not* carry a higher premium mix (its eligible share is
  lower), and early-morning flights do *not* carry more business travellers
  (AM vs PM is flat). The haul gap is a **denominator effect**: long-haul
  widebodies average 292 seats per flight vs 180 on short-haul — about 71
  extra economy seats per flight (mean economy 241 vs 170) plus more business
  seats (47 vs 10) — while the absolute number of eligible passengers per
  flight is almost identical — 38.9 on short-haul vs 39.2 on long-haul
  (Tier 1 ~0.6, Tier 2 ~8, Tier 3 ~30 per flight on every aircraft type).
- **Group sizes are large** (1,461–3,906 flights), so the rates are stable
  averages. But per-flight variation is wide: a single flight's Tier 3 share
  ranges 0–50% on short-haul (std ≈ 8.4 pp) and 0–37.5% on long-haul
  (std ≈ 6.3 pp). The lookup gives *expected* percentages, not exact
  per-flight predictions.

## 4. What the data could and could not validate

**Could validate:**
- Group rates (directly computed from the per-flight eligible-passenger counts).
- That haul drives eligibility, and that time-of-day and region do not
  (tested across all 10,000 flights).
- That the four groups cover every flight exactly once.

**Could not validate / limitations (stated in the justification too):**
- **Denominator is seats, not passengers.** The file has no actual passenger
  counts or load factor, so % = eligible ÷ seats offered. This treats flights
  as full, or assumes eligible passengers board at the same rate as others.
  If real load factors vary by route, the true share of *boarded* passengers
  would be higher than these seat-based rates.
- **Tier split cannot be verified.** The file gives eligible counts per tier
  but no breakdown by status or cabin. Tier 1 counts (mean 0.6/flight) are far
  below First-class seat counts, consistent with Tier 1 being mostly
  status-holders rather than First-cabin passengers — but that cannot be
  checked from this file.
- **The counts look generated, not observed.** Mean eligible passengers per
  flight is ~0.6 / 8 / 30 in *every* aircraft type (180-seat A320 to 469-seat
  A380), and Tier 2 vs Tier 3 counts correlate 0.99. Treat the percentages as
  best estimates from the supplied data; re-validate against real lounge-entry
  scans when available.
- **Data-quality notes:** no exact duplicate rows; 20 (date, flight number)
  pairs repeat, but they are different flights (same number reused for a
  different route/time the same day, e.g. BA6401 to Vienna in the morning and
  to Frankfurt in the evening) — flight number alone does not identify a
  flight. One outlier: BA1039 to Frankfurt, 19 Aug 2025, with 20 Tier 1
  passengers against a typical 0–1; kept in the totals (removing it would move
  the short-haul PM Tier 1 rate by <0.01 pp). 174 flights (1.7%) have zero
  eligible passengers in all three tiers.

## 5. How the model applies to future schedules

Any future flight: AM if it departs before 12:00, PM if at 12:00 or later;
short-haul if HAUL = SHORT, long-haul if LONG — then read off that group's
row. A new destination is classified once by haul and inherits the group's
percentages. A genuinely new haul band (e.g. medium-haul) would need one new
AM row and one new PM row, computed the same way. Recompute the four rates
each season (or on any material schedule change) with the same formula, and
swap the denominator to boarded passengers if real passenger counts become
available.

## Files

- `~/workspace/forage-ba/ba-summer-schedule.xlsx` — dataset copy (10,000 flights)
- `~/workspace/forage-ba/lounge-eligibility-template.xlsx` — blank template copy
- `~/workspace/forage-ba/lounge-eligibility-lookup.xlsx` — **completed deliverable**
  (lookup table rows 11–15 + 4 justification answers in the Justification sheet)
- `~/workspace/forage-ba/build_task1.py` — reproducible build script
- `~/workspace/forage-ba/task1-findings.md` — this note
