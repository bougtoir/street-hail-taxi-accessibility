# NYC Gate 1 — TLC cleaning audit

The rules were fixed before loading and are applied in this order by `nyc_gate1/scripts/outcome_nyc.py`. No rule depends on any proxy score, selection or validation result. Row counts removed at each step are written to `analysis/nyc_gate1_canonical_results.json` → `outcome.<month>.cleaning`.

| # | Rule | Rationale |
|---|---|---|
| R0 | Window completeness: every expected (date, hour) window must be present, and the returned rows must be below the request limit | otherwise the month is marked incomplete and not used |
| R1 | Malformed or missing `tpep_pickup_datetime` / `tpep_dropoff_datetime` → drop | unparseable timestamps |
| R2 | Pickup time outside the requested window → drop | guard against API boundary errors |
| R3 | Missing pickup longitude/latitude, or exactly 0 → drop | TLC encodes missing GPS as 0 |
| R4 | Pickup outside the NYC bounding box [−74.30, −73.65] × [40.45, 40.95] → drop | impossible coordinates |
| R5 | Exact duplicate rows (all columns) → keep one | known duplicate-record issue |
| R6 | Duration ≤ 0 s or > 6 h → drop | impossible durations (clock errors) |
| R7 | `trip_distance` ≤ 0 or > 100 mi → drop | odometer errors / void trips |
| R8 | `fare_amount` < 0 → drop | voids and adjustments |
| R9 | `ratecodeid` not in 1–6 → drop | invalid code (99) |
| R10 | Pickup outside the study polygon → not part of the study outcome (counted) | study-area restriction |
| R11 | Pickup > 50 m from any study-area drive edge → excluded from Y (counted; sensitivity at 25 m) | GPS points in parks/courtyards/river cannot be assigned to a street |

Known TLC data-quality issues: urban-canyon GPS drift in Midtown/Lower Manhattan (handled by R11 and the snapping sensitivity), zero coordinates (R3), negative fares (R8), duplicates (R5), and store-and-forward records (`store_and_fwd_flag = Y`, kept; the pickup time and place are still valid). Airport and negotiated rate codes are kept, because the pickup location is still a street pickup inside the study area.
