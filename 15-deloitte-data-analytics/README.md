# Deloitte Australia — Data Analytics

**Status: IN PROGRESS — not complete**

## What is done so far

- **Task 1 is done:** a downtime dashboard built from the real Daikibo telemetry data (160,704 records, May 2021). Unhealthy = 10 minutes per "unhealthy" ping; 103 unhealthy pings, 1,030 minutes total. Down time per factory: Seiko 480, Shenzhen 420, Meiyo 110, Berlin 20 minutes. Down time per device: LaserWelder 480, LaserCutter 430, HeavyDutyDrill 70, Furnace 20, CNC / SpotWelder / ConveyorBelt 10, AirWrench / MetalPress 0 minutes.
- **Task 2 is pending:** the "Equality Table.xlsx" with a 4th column, "Equality class" (Fair: |score| ≤ 10; Unfair: 10 < |score| ≤ 20; Highly Discriminative: |score| > 20).

## Files

- `daikibo-downtime-dashboard.png` — the Task 1 dashboard (1820×1170).
- `build_dashboard.py` — the script used to build it.
- `daikibo-telemetry-data.json.zip` — the source telemetry dataset as downloaded.

The 61 MB uncompressed JSON is not included; the zip above is the same dataset.

## Honest note — built with Python charts, not Tableau

Tableau Desktop does not run on the Linux machine used for this work, so the dashboard was drawn with Python charts (pandas/matplotlib) from the real data. The figures are real and verified; the tool is not Tableau.

Do not treat this simulation as complete. No certificate exists for it yet, and the completion quiz has not been taken.
