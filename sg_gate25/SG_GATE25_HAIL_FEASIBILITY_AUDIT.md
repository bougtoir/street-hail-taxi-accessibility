# SG Gate 2.5 — Taxi-hail feasibility of destinations (separate from pedestrian reachability)

Sources: SG_GATE2_TAXI_REGIME_AUDIT.md (LTA "Getting a ride", LTA CBD taxi map, OneMotoring driving rules; saved in Gate 2), OSM tags of the 2026-11-15 drive graph.

| Restriction | Represented? | Rule in H | Candidates affected |
|---|---|---|---:|
| Expressways / trunk roads | yes (road class) | excluded by Gate 2 `hail_ok` (motorway, trunk and their links) | outside the candidate universe |
| Pedestrian-only streets | yes | excluded by `hail_ok` | outside the candidate universe |
| Road tunnels (no stopping) | yes (`tunnel=yes`) | excluded | 1 |
| `access=no/private` (incl. bus-only ways tagged access=no) | yes | excluded | 2 |
| LTA named CBD no-pickup roads | yes (road names, Gate 2 list) | excluded in every period (conservative: the official restriction is 07:30–20:00 Mon–Sat, some roads peak hours only) | 334 |
| Taxi-stand-only areas, building driveways | no | not modelled (would add a new proxy input) | — |
| Double yellow lines / no-stopping zones, bus-lane hours | no (not in OSM graph) | not modelled | — |
| Elevated roads / flyovers | partly (`bridge`) | not excluded by H; pedestrian access requires a walk node on the same grade, so flyovers without footways are unreachable | — |

Hail-feasible candidates: H = 1953 of the frozen candidate universe; H0 (without the named-road condition) = 2287. Origins on non-H roads are excluded (staying there is not a legal hail): 307 origins at T = 15 m; 2 under H0.

Audit of repaired selections: all 5863 selected (origin, destination) pairs have an H destination (`destinations_all_hail_feasible` = True).

Sensitivity H0 (named-road condition dropped; 1915 attached origins), net improvement 100/200/300/500 m: 0.142 [0.113, 0.164] | 0.265 [0.219, 0.284] | 0.331 [0.285, 0.352] | 0.397 [0.361, 0.425]. Classification against the repaired primary: STABLE.

Pedestrian reachability (SG_GATE25_PEDESTRIAN_FEASIBILITY.csv) and hail legality are evaluated separately: a destination can be walkable and not hail-feasible (CBD named road) or hail-feasible and unreachable (no rule-valid access node).
