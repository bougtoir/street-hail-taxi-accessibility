# NYC Gate 1.6 — Geometric plausibility audit (outcome-blind, stage B)

**Automated checks** on every distinct (candidate, attaching walk node) link used by an attached origin within 500 m, and on every selected relocation link. A link is implausible if any of these holds:
- (a) It crosses another drive edge, i.e. a different `useg`. This covers cross-street, divided-highway (motorway/trunk) and same-name opposite-carriageway crossings.
- (b) It leaves the study polygon. This covers rivers and the shoreline.
- (c) The attaching walk node's nearest drive edge is neither the candidate nor adjacent to it (block-crossing or non-adjacent street).

Non-hail-feasible and pedestrian-inaccessible segments are excluded by construction: only `hail_ok` candidates and walk-graph nodes. The semantic audit confirms that every chosen segment is `hail_ok`.

| T (m) | implausible (all links) | implausible (selected) | crosses street | divided highway | same-name carriageway | leaves study area | non-adjacent street | primary-eligible (≤ 5%) |
|---|---|---|---|---|---|---|---|---|
| 5 | 0.4% | 0.6% | 0.6% | 0.4% | 0.1% | 0.0% | 0.1% | no |
| 10 | 1.4% | 1.7% | 0.8% | 0.3% | 0.1% | 0.6% | 0.6% | yes |
| 15 | 4.2% | 3.7% | 2.1% | 0.6% | 0.8% | 0.7% | 1.8% | yes |
| 25 | 10.9% | 11.2% | 6.1% | 1.3% | 2.4% | 0.8% | 6.8% | no |
| 35 | 15.1% | 15.4% | 10.0% | 1.6% | 4.2% | 1.0% | 8.5% | no |
| 50 | 34.5% | 38.0% | 35.3% | 1.7% | 13.5% | 1.7% | 8.9% | no |
| 75 | 51.8% | 55.1% | 51.2% | 1.9% | 19.5% | 2.2% | 15.9% | no |

**Reading**
- The implausible share rises steeply with T.
- The 5 m row is a false-positive floor: links of ≤ 5 m that the checks still flag, at intersection nodes or on duplicated OSM segments.
- 25 m exceeds the pre-registered 5% threshold, mainly through links across the cross street at intersections and through non-adjacent streets.
- 50 m and 75 m produce widespread implausible attachments. They are kept only as sensitivity boundaries.

**Manual spot checks: worst selected implausible links** (longest flagged links among selected relocations). Coordinates are in the registry under `worst_links`.

Primary 15 m:
| highway | name | link (m) | crosses street | divided hwy | same-name carriageway | leaves area | non-adjacent |
|---|---|---|---|---|---|---|---|
| primary | East 42nd Street | 14.9 | False | False | False | False | True |
| primary | Chatham Square | 14.9 | False | False | False | False | True |
| secondary | 8th Avenue | 14.9 | True | False | False | False | False |
| primary | Allen Street | 14.9 | False | False | False | False | True |
| primary | Broadway | 14.9 | True | False | False | False | False |
| secondary | West 23rd Street | 14.9 | True | False | False | False | False |
| primary | East Houston Street | 14.9 | True | False | False | False | False |
| primary | State Street | 14.7 | True | False | False | False | False |

Frozen 25 m:
| highway | name | link (m) | crosses street | divided hwy | same-name carriageway | leaves area | non-adjacent |
|---|---|---|---|---|---|---|---|
| primary | 3rd Avenue | 25.0 | True | False | True | False | True |
| primary | East Houston Street | 25.0 | False | False | False | False | True |
| primary | Essex Street | 25.0 | True | False | False | False | True |
| primary | 6th Avenue | 24.9 | True | False | False | False | False |
| primary | 2nd Avenue | 24.9 | True | True | False | False | False |
| primary | State Street | 24.9 | True | False | False | False | False |
| secondary | 8th Avenue | 24.9 | True | False | False | False | False |
| secondary | Park Avenue | 24.9 | False | False | False | False | True |

**Manual reading of these cases**
- From the names, OSM highway classes and coordinates, the flagged links at 15 m lie at intersections. They run either from an avenue or street midpoint to a walk node on the cross street, or between parallel OSM ways of the same street.
- At 25 m, the same patterns cover longer distances, and they include a same-name carriageway crossing (3rd Avenue) and a motorway/trunk crossing (the 2nd Avenue case at E 59th–60th Street, at the Queensboro Bridge approach).
- None of the listed cases spans a river or park. Study-area exits stay below 1.7% of selected links in the reasonable range.
