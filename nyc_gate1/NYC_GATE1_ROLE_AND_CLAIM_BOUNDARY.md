# NYC Gate 1 — Role and claim boundary

## Roles
| City | Role | What it can establish |
|---|---|---|
| Tokyo (5 central wards) | Proxy construction and internal stress test | Behaviour of the frozen constructed proxy under its own assumptions (proxy-score gains, null comparisons, cross-specification transfer). It cannot establish observed taxi opportunity, because Tokyo has no public point-level taxi outcome. |
| New York City (Manhattan Yellow Zone) | External outcome evaluation | Whether a relocation chosen by the frozen proxy moves a traveller toward a street segment with higher independently observed yellow-taxi pickup intensity (TLC 2016 records). |

NYC is **not** a strict replication of Tokyo. The proxy is transported with frozen weights, transforms and temporal profile. Only the inputs are replaced by semantically equivalent NYC inputs, as documented in `NYC_GATE1_FROZEN_PROXY_SPEC.md`. The two cities differ in regulation, fleet, street geometry and the meaning of OSM tags. A positive or negative NYC result does not reproduce or overturn any Tokyo number. It answers a different question: does the frozen construct carry outcome information outside its construction city?

## What the NYC outcome is
Y = observed TLC yellow-taxi pickup events per hour per 100 m of street segment, in the frozen Tokyo period hours, June 2016 (`NYC_GATE1_OUTCOME_DEFINITION.md`). Recorded pickups are **realised matches** (an occupied trip started there).

## Claims that are allowed
- The proxy-selected candidate has higher / not higher observed pickup intensity than the origin segment, at each frozen radius, with stated uncertainty and null comparisons.
- The proxy-selected candidate beats / does not beat the nearest-major-road heuristic on the same outcome.
- The relationship changes / does not change across the 100–500 m distance frontier.

## Claims that are NOT allowed
- Pickup intensity is **not** waiting time, hail success probability, vacant-taxi supply, or passenger welfare. Realised pickups mix demand and supply and are censored by unmet hails.
- No observed passenger detour or destination-aligned walking: TLC does not observe where the traveller stood before the hail (`NYC_GATE1_DESTINATION_ALIGNMENT_BOUNDARY.md`).
- Manhattan results do not represent all of NYC (`NYC_GATE1_STUDY_AREA_DECISION.md`).
- Nothing in Gate 1 changes the Tokyo manuscript, the Tokyo frozen analysis, or `analysis/canonical_results.json`.
