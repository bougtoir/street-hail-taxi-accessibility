# NYC Gate 1 — Semantic code audit

Each item was checked by reading the implementing lines, and, where possible, by an executable check. "Script runs" was not accepted as evidence.

| Requirement | Implementation (file → logic) | Check |
|---|---|---|
| Study-area restriction | `build_study_area.py`: TLC zones with Borough = Manhattan, service_zone = Yellow Zone, "Island" zones removed; union → polygon. `build_segments_nyc.py`: edge midpoint inside polygon. `outcome_nyc.py` R10: `contains_xy(poly, lon, lat)` | zone count / area in `canonical → study_area` |
| Historical OSM snapshot | `download_osm_attic.py` sets the Overpass `[date:"2016-06-15T00:00:00Z"]` setting for every OSMnx request; all stages read the saved GraphML/GeoJSON, never the live API | `verify_osm_attic.py`: dated and current responses differ in object versions; Second Av stations absent in 2016 |
| Hail-feasible segments | `hail_ok = ~highway1 ∈ {motorway, motorway_link, trunk, trunk_link, pedestrian}`, verbatim from Tokyo | `n_hail_ok` in canonical; motorway/trunk counts in `highway_counts` |
| Frozen proxy architecture | `build_segments_nyc.py`: CLASS_W, kernels (σ 300 m, 8 NN, 3σ cutoff), D, F, SUIT, CTX, A_A/A_B/A_C, S_ROAD/S_ATTR, z over the study segments; constants copied verbatim | diff of constants against `analysis/build_segments.py`/`run_ablation.py` (identical numbers) |
| Outcome-independent proxy | stages A/B read no trip data | `leakage_check.py` (static scan) |
| TLC cleaning | `outcome_nyc.py` R0–R11, in order, with a count per rule | counts in `canonical → outcome.2016-06.cleaning`; R1/R2/R5 = 0 is consistent with Socrata typed fields and exact window queries |
| Origin sampling | `select_nyc.py`: `default_rng(42).choice(n_cand, 2000, replace=False)` over hail-feasible edges, as in Tokyo | `origin_eid.npy` hash in the manifest |
| Candidate radii | `RADII = [100, 200, 300, 500]`; candidate eligible if network walk distance ≤ r | radius-wise walk means ≤ r in FRONTIER |
| Network distances | undirected walk graph (OSMnx walk), densified ≤ 10 m (primary) or literal; Dijkstra cutoff 500 m from the walk node nearest the origin midpoint; candidate distance = distance of the nearest reachable walk node ≤ 25 m from the candidate midpoint | `walk_m_mean` < r at every radius; literal run kept as S5 |
| Proxy optimisation | j* = argmax score over eligible candidates (origin included when eligible), ties → nearest | `proxy_self_improve` ≥ k/(k+1) pattern; G ≥ 0 whenever the origin is in the set |
| Observed outcome lookup | `evaluate_nyc.py` `Ymat`: per (useg, date, hour) counts → day-type mean → divided by max(length, 25 m)/100; candidate → useg map. Twins share Y | synthetic Poisson check returns NOT VALIDATED |
| External ΔY | `dY`: Y[period, j*] − Y[period, origin], NaN where no selection | random-candidate benchmark has P[ΔY>0] ≈ P[ΔY<0] (sign symmetry when selection ignores Y) |
| Permutation | 500 global + 500 within-band permutations of COMB, re-selection in stage B (outcome-blind), evaluated in stage D. Statistic: net improvement (A1) | synthetic null: net-p not small (`NYC_GATE1_SYNTHETIC_NULL_CHECK.json`) |
| Bootstrap / uncertainty | origin-clustered bootstrap (5,000; resample origins with all periods; ratio estimators) and day-block bootstrap (200; resample days within day type, recompute Y) | intervals in canonical |
| Heuristic comparison | nearest candidate with w_road ≥ 0.99 within r (Tokyo rule); paired Y(j*) − Y(nm) where nm exists; coverage reported | `heuristic` block |

Known implementation caveats (none changes the analysis):
- `build_segments_nyc.py` computes midpoints (normalised interpolation) and POI polygon centroids in EPSG:4326. GeoPandas warns about this. At 40.76° N over a few hundred metres, the resulting positional error is far below the 25 m snapping tolerance and the 300 m kernel. Metric lengths come from OSMnx's `length` attribute (metres). Snapping in `outcome_nyc.py` is done in EPSG:32618 (UTM 18N, metres).
- The `useg` identifier rounds the GeoSeries length in degrees, which gives 0.0. The identifier therefore reduces to the node pair (u, v), so parallel edges between the same two nodes share Y. Unique pairs = unique useg (`n_undirected_segments`).
- The Tokyo POI category split is not in the repo, so the NYC split was reconstructed from the frozen tag list (FROZEN_PROXY_SPEC).
