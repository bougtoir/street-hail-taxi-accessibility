# SG Gate 2 — Frozen proxy port

Code: `sg_gate2/scripts/build_segments_sg.py` = `nyc_gate1/scripts/build_segments_nyc.py` with only the paths, LAT0 and the coarse geography changed. Taxi-availability data are never read by it (no API file path is referenced). Classes: DIRECT PORT (A), SEMANTICALLY EQUIVALENT PORT (B), NOT PORTABLE (C).

| Component | Tokyo frozen definition | Singapore implementation | Class |
|---|---|---|---|
| Road network | OSM drive graph (OSMnx `graph_from_polygon`) | same call, OSM attic 2026-11-15, Central Area + ~500 m buffer; segments with midpoint inside | B |
| Directed edges | (u,v,key) | identical | A |
| Road hierarchy w_road | motorway/trunk/primary 1.0, secondary 0.7, tertiary 0.5, residential/unclassified 0.25, living_street/service 0.10, pedestrian 0 | identical weights; Singapore OSM tags expressways as motorway and arterials as primary/secondary | A |
| Hail feasibility | exclude motorway(_link), trunk(_link), pedestrian | identical (primary). LTA CBD named-road restriction = sensitivity R | A |
| Lanes, intersection degree | `lanes` (missing → 1), mean endpoint out-degree | identical | A |
| Metric | equirectangular, LAT0 = 35.68° | LAT0 = 1.29° | B |
| Station attractor | NLNI N02 station geometries | OSM attic `railway=station` (MRT/LRT) | B |
| POI kernels (σ = 300 m, weights 1.0/0.8/0.5/1.5) | nightlife, hotel/hospital, transit, taxi stands | identical OSM tag rules as NYC | B |
| Demand field D, nightlife share, F (A_A), COMB (A_C), ROAD, ATTR | frozen formulas | identical | A |
| Temporal profile | Tokyo Taxi Center FY2023 hourly histogram, +3 h night shift, weekend boost 1.4 | identical (contains no Singapore information) | A (semantic caveat: Tokyo behaviour) |
| Periods | weekday/weekend × 08/13/17/21/23 | identical | A |
| Coarse geography (within-zone null) | 5 Tokyo wards | 50 URA MP2019 subzones of the Central Area | B |
| Origins, radii, walking distance | 2,000 uniform, seed 42; 100/200/300/500 m; Dijkstra cutoff 500 m | identical | A |
| Candidate representation | Gate 1.5/1.6: walk graph densified ≤ 10 m, stay option, T = 15 m (10/25 m sensitivity) | identical | A |
| Taxi-stand list | OSM amenity=taxi | identical (LTA's stand list is not added: it would be a new input) | A |
| Anything using taxi supply | none | none | — |

NOT PORTABLE: none. Caveat: the Tokyo temporal profile describes Tokyo taxi use, not Singapore; it is kept frozen by design.
