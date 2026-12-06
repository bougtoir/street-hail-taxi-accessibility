# SG Gate 2.5 — Reconstruction of the Gate 2 attachment pipeline

Source code reconstructed: `sg_gate2/scripts/build_segments_sg.py`, `sg_gate2/scripts/select_sg.py`, `sg_gate2/scripts/evaluate_sg.py`, `sg_gate2/scripts/download_osm_sg.py` (Gate 2 head of [#925](https://github.com/bougtoir/wip/pull/925)).
Re-implementation for audit: `sg_gate25/scripts/common25.py::load_walk` and `diagnose_sg25.py`. The re-implementation rebuilds the Gate 2 densified walk graph with the identical node order and reproduces the Gate 2 manifest plausibility shares exactly (entry and selected shares at T = 10/15/25 m, `data/processed/sg_gate25/diagnosis_sg25.json` vs `data/processed/sg_gate2/selection_manifest_sg.json`).

| Item | Gate 2 implementation |
|---|---|
| Origin representation | 2,000 hail-feasible drive segments drawn uniformly without replacement (`default_rng(42)`); the traveller is at the segment midpoint `(mx, my)`, the midpoint of the edge geometry in lon/lat. |
| Candidate representation | every hail-feasible drive segment (`hail_ok`: not motorway/motorway_link/trunk/trunk_link/pedestrian) of the Central Area study set, represented by its midpoint. |
| Road-segment midpoint use | the midpoint is used for (i) proxy features, (ii) the walk-network attachment, (iii) the supply outcome (taxis within 100 m of the midpoint). Gate 2.5 changes (ii) only. |
| Pedestrian graph | OSM `network_type="walk"` (osmnx 2.0.7, attic date 2026-11-15, simplify=True), undirected, every edge densified to sub-edges of ≤ 10 m (`SPACING`). The osmnx walk filter drops ways tagged `sidewalk=separate` (and `sidewalk:*=separate`), `foot=no`, motorways, cycleways, `service=private`. |
| Road graph | OSM `network_type="drive"`, same date; used for segments, proxy and the audit, not for walking. |
| Snapping | origin: midpoint → nearest densified walk node (Euclidean, metric frame), attached iff distance ≤ T. Candidate: **any** densified walk node within T of the candidate midpoint that is reachable from the origin node; the walking distance is the minimum network distance over those nodes. |
| Tolerance | T = 15 m primary, 10/25 m sensitivity; the Euclidean leg is not added to the walking distance. |
| Nearest-object rule | origin: nearest node. Candidate: network-nearest (from the origin) node among all nodes within T, i.e. the node choice depends on the origin. |
| Tie rule | lexsort by (candidate, network distance, query order); the first is kept. |
| CRS | lon/lat (EPSG:4326) converted to a local equirectangular metric frame (`common_sg.to_m`); the outcome uses SVY21 (EPSG:3414). |
| Euclidean vs network | attachment Euclidean; eligibility (≤ r) network distance from origin node to the candidate's attachment node. |
| Bridge/tunnel/layer | not used in attachment. OSM `layer` is not retained in the graphml files; `bridge` and `tunnel` are retained. |
| Divided roads | represented as two drive edges (one per carriageway); no rule prevents attaching a candidate to a node on the other carriageway. |
| Pedestrian restrictions | only those embedded in the osmnx walk filter. |
| Taxi restrictions | `hail_ok` road-class rule (frozen Tokyo rule); the LTA CBD named-road restriction only as sensitivity R. |
| Stay option | origin prepended as column 0 with distance 0 (`Es`, `Ds`). |
| Unmatched objects | origins with no node within T are excluded (not resampled); candidates with no node within T of their midpoint are never eligible. |
| Plausibility audit | straight line midpoint → attached node; flagged if it crosses another drive edge, leaves the study polygon, or the node's nearest drive edge is neither the candidate nor incident to its end nodes. Origin links were not audited in Gate 2. |

Consequence identified by the reconstruction: the "any node within T" rule lets the selector pick, per origin, whichever walk node within T of the midpoint is closest along the network. When a candidate's midpoint lies within T of another carriageway, a cross street, or the next segment past a junction, the network-closest node is frequently on that other object. This is a rule-level property, not a coding error; it is diagnosed in `SG_GATE25_FAILURE_MODE_SUMMARY.csv`.
