# NYC Gate 1.6 — Positional uncertainty audit

**Evidence**

| Source | Fact |
|---|---|
| TLC data dictionary, yellow, Wayback capture 2016-06-17 (SHA-256 e5bed4102082…) | "Pickup_longitude Longitude where the meter was engaged."; "Pickup_latitude Latitude where the meter was engaged." |
| TLC trip record user guide, Wayback capture 2019-08-10 (SHA-256 131f5746eb3c…) | "technology service providers. The trip data was not created by the TLC, and TLC cannot"; "guarantee their accuracy."; "not created by the TLC, and TLC cannot" |
| Raw June 2016 hour files (150 files, 2845430 rows) | all coordinates are exactly float32-representable: 1.000; float32 step ≈ 0.6 m (lon) and 0.4 m (lat); rows with a zero coordinate: 35758 (removed by the frozen study-area filter) |
| Observed TLC-to-OSM-edge distance (study area) | median 6.0 m, P90 19.6 m, P95 26.1 m; within 50 m 0.998 |

**Interpretation (no exact GPS error is claimed)**
- **Coordinate rounding:** float32 storage gives under 1 m of rounding. This is negligible against every tested tolerance.
- **Historical TLC accuracy:** TLC states no accuracy and does not guarantee accuracy. The coordinate is where the meter was engaged, which can differ from where the passenger hailed or stood.
- **Combined error:** the snap-distance distribution combines GPS error, kerb-to-centre-line offset and OSM placement. Its P95 of about 25.8 m is consistent with half to one road width plus a few metres of noise. It is an empirical envelope, not a GPS accuracy estimate.
- **OSM geometry:** OSM gives centre lines. Wide multi-lane avenues and divided carriageways put the kerb 9–15 m or more from the centre line.
- **Intersections:** at intersections, the nearest edge to a point can be the cross street. This affects outcome assignment (both outcome and candidate are defined on undirected segments) and the candidate link, as the plausibility audit shows.
- **Consequence:** the conclusion holds for outcome tolerances 15–75 m (factorial). Segment-level *point* accuracy is not established. Only segment-level *aggregate* intensity is used.
