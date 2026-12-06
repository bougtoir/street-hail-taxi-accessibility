# NYC Gate 1 — Study-area decision

Decided before any TLC outcome was opened. Built by `nyc_gate1/scripts/build_study_area.py` from the official TLC taxi-zone shapefile and lookup table (`data/raw/nyc_gate1/tlc/taxi_zones.zip`, `taxi_zone_lookup.csv`). Output: `data/processed/nyc_gate1/study_polygon.geojson`, `study_zones.geojson`. Zone count, area and bounds are in `analysis/nyc_gate1_canonical_results.json` → `study_area`.

| Option | Taxi regime | Density / comparability with Tokyo 5 wards | Pickup support | OSM 2016 quality | Tractability | Decision |
|---|---|---|---|---|---|---|
| Manhattan TLC "Yellow Zone" zones, excluding the island zones (Governors/Ellis/Liberty, Randalls, Roosevelt) | Yellow-cab street hail only. Green (boro) taxis may not pick up street hails in this zone. | Dense CBD street grid, rail-station-centred, closest NYC analogue of Chiyoda/Chuo/Minato/Shinjuku/Shibuya | Highest point density in TLC data | Complete road network | Tractable (thousands of segments) | **PRIMARY** |
| Manhattan + dense adjacent zones (Downtown Brooklyn, LIC, Williamsburg) | Mixed: yellow and green may both pick up street hails | Comparable only in parts | Lower, and split across two fleets that yellow data only half capture | Adequate | Tractable | Not primary (fleet mixing breaks the outcome definition) |
| All yellow-legal street-hail area (five boroughs) | Yellow legal everywhere, but outside Manhattan's Yellow Zone most hails are green/for-hire | Heterogeneous (suburban to CBD) | Very sparse outside Manhattan / airports | Heterogeneous | Large | Not chosen (airports and sparse areas dominate) |

**Manhattan (Yellow Zone, south of East 96th St / West 110th St) is the primary external-validation area. It must not be presented as representative of all of NYC.** Island zones are excluded because they are not reachable on the street grid used for walking relocation.

Graph download uses the study polygon plus a ~500 m buffer, so that walking paths and degree counts near the boundary are not truncated. Segments, origins and candidates are restricted to drive edges whose midpoints lie inside the polygon.
