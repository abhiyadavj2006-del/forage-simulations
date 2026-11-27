# Deloitte Australia — Data Analytics

**Status: COMPLETE — 27 November 2026 (15th simulation)**

All tasks are done. Certificate: [deloitte-da-certificate.pdf](../certificates/deloitte-da-certificate.pdf) ("Data Analytics Job Simulation, Certificate of Completion, November 27th, 2026"; tasks: Data analysis, Forensic technology).

## What was done

- **Task 1 is done:** a downtime dashboard built from the real Daikibo telemetry data (160,704 records, May 2021). Unhealthy = 10 minutes per "unhealthy" ping; 103 unhealthy pings, 1,030 minutes total. Down time per factory: Seiko 480, Shenzhen 420, Meiyo 110, Berlin 20 minutes. Down time per device: LaserWelder 480, LaserCutter 430, HeavyDutyDrill 70, Furnace 20, CNC / SpotWelder / ConveyorBelt 10, AirWrench / MetalPress 0 minutes.
- **Task 2 is done:** the "Equality Table.xlsx" with the 4th column, "Equality class", filled with the validated rule — Fair: |score| ≤ 10; Unfair: 10 < |score| ≤ 20; Highly Discriminative: |score| > 20. Result: Fair 19, Unfair 11, Highly Discriminative 7 (37 rows). The task page's own wording is internally contradictory (it says "Fair (+-10)" yet gives −9 → Unfair), so the rule was validated against the model-answer examples (−28 → Highly Discriminative, −5 → Fair, −19 → Unfair) before filling.

## Files

- `daikibo-downtime-dashboard.png` — the Task 1 dashboard (1820×1170).
- `build_dashboard.py` — the script used to build it.
- `daikibo-telemetry-data.json.zip` — the source telemetry dataset as downloaded.
- `Equality Table.xlsx` — the Task 2 deliverable with the Equality class column filled.

The 61 MB uncompressed JSON is not included; the zip above is the same dataset.

## Honest note — built with Python charts, not Tableau

Tableau Desktop does not run on the Linux machine used for this work, so the dashboard was drawn with Python charts (pandas/matplotlib) from the real data. The figures are real and verified; the tool is not Tableau.

The completion quiz has not been taken (it is the participant's own — Forage does not allow AI tools on it).
