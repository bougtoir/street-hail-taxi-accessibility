# NYC Gate 1 — Frozen proxy specification and portability

Source of truth for the frozen Tokyo proxy: `analysis/build_segments.py`, `analysis/run_relocation.py`, `analysis/run_ablation.py`, `analysis/run_ceus_analyses.py` (unchanged). NYC port: `nyc_gate1/scripts/build_segments_nyc.py` (stage A) and `nyc_gate1/scripts/select_nyc.py` (stage B). **No weight, transform, bandwidth, profile or radius was changed. No component was selected or tuned with TLC data.**

Classes: **A** directly portable · **B** portable with semantically equivalent NYC input · **C** not portable · **D** optional.

| Component | Tokyo frozen definition | NYC implementation | Class |
|---|---|---|---|
| Road network | OSM drive graph via OSMnx 2.0.7 (`graph_from_polygon`, simplify, retain_all=False), current snapshot | Same call on the 2016-06-15 OSM attic snapshot (`maps.mail.ru` Overpass, `[date:]`), study polygon + ~500 m buffer. Segment universe = edges with midpoint inside the polygon | B |
| Directed network / one-way | each (u,v,key) is a direction | identical | A |
| Road hierarchy w_road | motorway/trunk/primary 1.0, secondary 0.7, tertiary 0.5, residential/unclassified 0.25, living_street/service 0.10, pedestrian 0, other 0.15 | identical weights. US OSM tagging maps Manhattan avenues to primary/secondary, as in Tokyo trunk roads/major streets | A (semantic caveat in hostile review) |
| Hail feasibility | exclude motorway(_link), trunk(_link), pedestrian | identical (excludes FDR Drive, Henry Hudson Pkwy, Harlem River Dr ramps) | A |
| Lanes | `lanes` tag, missing → 1 | identical. Coverage share in `canonical → proxy.segments.lanes_mapped_share` | A |
| Intersection intensity | mean endpoint out-degree | identical (degree from buffered graph) | A |
| Metric | equirectangular, LAT0 = 35.68° | same formula, LAT0 = 40.76° (geometric constant, not a weight) | B |
| Station attractor | NLNI N02 (2023) station geometries, unweighted presence kernel | OSM attic `railway=station` (subway, PATH, LIRR/Metro-North terminals). Official MTA list is current (includes the 2017 stations), so it is audit-only | B |
| POI kernels | nightlife 1.0, hotel/hospital 0.8, transit 0.5, taxi stands 1.5; Gaussian σ = 300 m, 8 nearest, cutoff 3σ | identical weights/σ. Category split reconstructed from the frozen OSM tag list (Tokyo split code is not in the repo): nightlife = amenity∈{bar,nightclub}; hotel_hosp = tourism=hotel ∪ amenity=hospital; transit = public_transport present; taxi stands = amenity=taxi | B (reconstruction documented) |
| Taxi-stand proximity | binary ≤ 100 m from amenity=taxi | identical. Sparse in both cities | A |
| Demand field D | log1p kernels × (1.0, 0.8, 0.6, 0.4) + w_road + 0.3·log1p(deg) | identical | A |
| Nightlife share | logistic(z(log1p k_nightlife)) | identical | A |
| Temporal profile | Tokyo Taxi Center monitor FY2023 hourly histogram (n = 2,662), +3 h night shift, weekend nightlife boost 1.4 | identical (frozen, primary; contains no NYC information) | A (semantic caveat: Tokyo behaviour) |
| Periods | weekday/weekend × {08, 13, 17, 21, 23} | identical | A |
| Circulation proxy F / PROXY (A_A) | w_road⁺·(0.3 + D)·P_t; A_A = z(log1p F) | identical → `PROXY_NYC` | A |
| A_B, COMB (A_C) | z(z log1p F + 0.5 SUIT [+ 0.4 CTX]) | identical → `COMBINED_NYC` (primary selector) | A |
| ROAD (S_ROAD) | z(z w_road + 0.5 z log1p deg + 0.3 z log1p lanes) | identical → `ROAD_NYC` | A |
| ATTR (S_ATTR) | z(z log1p k_station + 0.6 z nightlife + 0.5 z hotel_hosp + 0.4 z transit + 0.8 stand100) | identical → `ATTRACTOR_NYC` | B (inputs) |
| z-standardisation | over all segments of the study graph | over all segments inside the study polygon | A |
| Search radii | 100, 200, 300, 500 m walking | identical | A |
| Origins | 2,000 hail-feasible segments, uniform without replacement, `default_rng(42)` | identical rule over the NYC candidate frame | A |
| Walking distance | undirected OSM walk graph, Dijkstra from nearest walk node to the origin midpoint, cutoff 500 m | identical | A |
| Candidate eligibility | hail-feasible edge whose midpoint is ≤ 25 m from a reachable walk node; distance = that node's distance | **Deviation (pre-specified, outcome-blind):** walk edges are densified with interpolated nodes every ≤ 10 m (distances preserved). The literal rule makes only a minority of Manhattan segments ever eligible (`canonical → selection.literal.candidate_ever_eligible_share`), because Manhattan block faces are long and 2016 OSM has few sidewalk nodes. That would turn the search space into an artefact of node placement. The literal rule is kept as sensitivity S5 | B (deviation) |
| Tie-breaking | first in dict order (Dijkstra discovery ≈ nearest) | nearest candidate first (explicit) | A |
| Nearest-major-road heuristic | nearest w_road ≥ 0.99 candidate within r | identical | A |
| Random benchmark | mean of 10 random draws (score) | exact expectation over all reachable candidates (outcome) | A |
| Spatial permutation null | 500 global + 500 within-ward permutations of A_C | 500 global + 500 within-band (5 equal-count bands along the Manhattan axis, the analogue of 5 wards) | B |
| Cross-specification transfer | 9 selector→evaluator pairs | identical. Secondary, internal only | A |
| Bootstrap | 5,000 origin-clustered | identical, plus 200 day-block replicates for the outcome | A |
| Kernel σ sensitivity (150/500 m) | Tokyo sensitivity | not run (σ frozen at 300 m) | D |

Component availability: all four specifications (ROAD_NYC, ATTRACTOR_NYC, PROXY_NYC, COMBINED_NYC) could be built. No component is class C. Attractor counts, segment counts and highway composition are in `analysis/nyc_gate1_canonical_results.json` → `proxy.segments`.
