# Datacom — Software Development

**Completed:** 27 Nov 2026
**Certificate:** [datacom-certificate.pdf](../certificates/datacom-certificate.pdf)

## What the simulation covered

- **Task 1** — software review of the Cinema Finder proof of concept.
- **Task 2** — find and fix the root cause of a map bug.

## The bug and the fix

In `src/components/Map/MaplibreMap.jsx`, MapLibre's `flyTo` was given `center: [lat, lng]` — but MapLibre GL expects `[longitude, latitude]`. For the ACMI cinema (latitude -37.8185815, longitude 144.9637799) the map flew to the wrong place. The fix swaps the pair to `[lng, lat]`. The fix was verified in the CodeSandbox embed preview before submitting.

## Files

- `MaplibreMap.jsx` — the fixed file (only the changed file is included, not the whole starter project).
- `cinema-finder-poc-fixed.zip` — the fixed project as submitted to Forage.

## Honest note

The completion quiz for this simulation was not taken (it is mine to take; Forage prohibits AI tools on it).
