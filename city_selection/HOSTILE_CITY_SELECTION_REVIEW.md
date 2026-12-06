# Hostile city-selection review (Phase 17)

| # | Attack | Verdict | Response |
|---|---|---|---|
| 1 | Cities chosen because the data were convenient | MANAGEABLE | Selection is by the uncertainty each city resolves (Level 5 outcome or supply). The paper must state that NYC and Singapore were chosen for their outcome data, not for representativeness. |
| 2 | Not comparable to Tokyo | MAJOR | True for strict replication. That is why B, not A. The text must call them validation or contrast cities, never replicas. |
| 3 | Proxy semantics differ | MAJOR | The temporal anchor changes from a user survey to fleet pickups or vacant counts. Mitigation: keep the Tokyo histogram as the primary spec in every city and report the local anchor as a sensitivity. |
| 4 | Taxi regimes differ | MANAGEABLE | NYC yellow is hail-dominant but mixes e-hail. Singapore CBD rules were not verified. Both are documented in CITY_TAXI_REGIME_COMPARABILITY.md. Hong Kong was excluded partly for this reason. |
| 5 | Temporal data differ | MAJOR | NYC point data stop in 2016, against a 2026 OSM network. This needs an OSM history extract for the same year, or the mismatch must be disclosed. Singapore is contemporaneous. |
| 6 | Replication only reflects OSM structure | MAJOR for Osaka; MANAGEABLE for NYC/Singapore | An OSM-only replication cannot test validity, so Osaka is optional and limited to role D. NYC and Singapore add non-OSM observations. |
| 7 | Richer taxi data changes the question | MAJOR (accepted) | Yes: from "is optimisation gain evidence of validity?" (argued) to "does it track observed outcomes?" (tested). The paper must present this as a design change, not as a supplement. |
| 8 | Availability bias (only open-data cities) | MANAGEABLE | Unavoidable and disclosed. All 20 screened cities are listed with reasons. |
| 9 | Multiple cities do not solve external validity | MAJOR (accepted) | Pickups are not hail success, and vacant positions are not waiting time. Level 5 becomes partially observed, not resolved. The language lock still applies: no waiting-time, hail-probability, welfare or causal claims. |
| 10 | Tokyo remains exceptional | MANAGEABLE | Tokyo stays the primary construct city. The other cities test properties of the construct, not Tokyo generalisation. |

No FATAL item. Six MAJOR items, all with stated mitigations. Seoul, Madrid and Amsterdam remain unresolved screens, which a reviewer could raise; re-screening them with a browser is cheap.
