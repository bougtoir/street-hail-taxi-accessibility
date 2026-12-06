# City comparability requirements (Phase 0-1)

Gate type: city-selection / data-comparability. No manuscript, model, number or analysis was changed.
Frozen base: wip `f66eaf4b1` (TGIS head); `analysis/canonical_results.json` SHA-256 `ee1ce5bb26df5605aec7b803c459056b525de133b7f1d9bf8e81d448e33a22ac`.
Evidence: raw snapshots under `data/raw/city_selection/<city>/`, ledger `data/raw/city_selection/acquisition_ledger.jsonl` (UTC time, HTTP status, bytes, SHA-256; failures recorded).

## What the Tokyo proxy actually consumes (read from `analysis/build_segments.py`, `analysis/run_relocation.py`, `DATA_SOURCE_AUDIT.md`)

| Input | Tokyo source | Used as | Class |
|---|---|---|---|
| Directed drive graph (highway class, one-way, length, lanes, degree) | OSM via OSMnx 2.0.7 | candidate segments, `CLASS_W` road weight, `hail_ok` (excludes motorway/trunk/pedestrian), intersection degree | ESSENTIAL; REPLACEABLE BY GENERIC DATA (OSM is already generic) |
| Walk graph | OSM | Dijkstra walking distance, radii 100/200/300/500 m, 25 m edge snapping | ESSENTIAL; GENERIC |
| POIs: nightlife, hotel/hospital, transit, taxi stands | OSM | 300 m Gaussian kernels; `stand100` | ESSENTIAL (nightlife drives the night-shift mix); GENERIC |
| Railway stations | MLIT NLNI N02 FY2023, unweighted presence (no passenger field) | station kernel | ESSENTIAL; REPLACEABLE BY GENERIC DATA (OSM `railway=station` or any official stop list carries the same information because no ridership weight is used) |
| Hourly taxi-use histogram (24 bins, n = 2,662) | Tokyo Taxi Center monitor survey FY2023 (PDF) | temporal multiplier P(h) on flow prior; shape only | ESSENTIAL for the 10 periods; TOKYO-SPECIFIC; replaceable by any city-level hourly taxi-use profile, with a change of semantics if the substitute is fleet pickups or vacant counts rather than a user survey |
| Night shift (+3 h), weekend nightlife boost 1.4, class weights, kernel weights | documented assumptions in code | specification constants | GENERIC (transfer unchanged) |
| Study area: union of 5 central wards | OSM/Nominatim boundaries | domain | TOKYO-SPECIFIC; needs an analogous CBD-scale polygon per city |
| Taxi fleet / yearbook statistics | Tokyo Hire-Taxi Association | context only, not a model input | OPTIONAL |
| Taxi GPS, trip records, waiting time, hail success | none (CSIS Pseudo-PFLOW needs JoRAS application) | not used | EXTERNAL VALIDATION BONUS (absent in Tokyo) |

Consequences:
1. Apart from the hourly profile and the study polygon, every Tokyo input is OSM or replaceable by OSM. Building the same proxy in another OSM-mapped city is mainly a data-engineering task.
2. Because the construct is mostly OSM, replication in another city tests the construction rule on another OSM network. It does not test validity (hostile point 6).
3. The scientific value of a second city therefore lies in (C) external outcome or supply data, which Tokyo lacks, and in (B/D) network-morphology contrast for the search-space / distance-gain theory.

## Temporal structure required
Hour-of-day (5 hours x weekday/weekend = 10 periods) and a nightlife share. There is no supply proxy, no station ridership and no day-specific data. An equivalent input is an hourly taxi-use profile at city level. A finer input (segment x hour pickups or vacant counts) is richer but non-equivalent.

## Comparability criteria (Phase 1; qualitative STRONG / MODERATE / WEAK / UNAVAILABLE, no composite score)
1 metro scale; 2 population scale; 3 dense street-hail environment; 4 street-level network; 5 taxi-relevant public information; 6 transit/POI open data; 7 spatial granularity; 8 temporal granularity; 9 licence/redistribution; 10 reproducibility; 11 API stability; 12 historical snapshots; 13 English documentation; 14 legal street-hail comparability; 15 external validation data; 16 engineering burden; 17 conceptual comparability.
Granularity classes (Phase 6): EQUIVALENT, NEAR-EQUIVALENT, COARSER, NON-COMPARABLE. A city whose only taxi information is a citywide annual total is not called comparable on taxi information.
Reproducibility classes (Phase 13): HIGH, MODERATE, LOW, EPHEMERAL.
Outcome availability classes (Phase 11): DIRECT, DERIVABLE, PROXY ONLY, UNAVAILABLE.
