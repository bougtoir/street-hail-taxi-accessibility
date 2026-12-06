# SG Gate 2 — Role and claim boundary

Singapore is a **supply-side external-validation city**, not a strict replication city.

| Layer | City | Observed quantity | What it can establish |
|---|---|---|---|
| Internal / search-space diagnostics | Tokyo | proxy score only (constructed) | the selector improves its own score; distance–gain structure of the search space |
| Realized-pickup validation | NYC (Gates 1–1.6, PRs #922–#924) | TLC yellow-cab pickup locations (meter-on points), June 2016 | proxy-selected relocations reach segments with more realized pickups |
| Available-supply validation | Singapore (this gate) | LTA/data.gov.sg positions of taxis available for hire, November 2026 | proxy-selected relocations reach locations with more vacant, hireable taxis nearby |

The Singapore feed does not measure passenger demand, waiting time, hail success or completed trips. It is a set of snapshots of vacant taxis at scrape times.

Allowed claim if supported: *frozen proxy-selected locations are associated with higher independently observed available-taxi supply.*

Claims that are not allowed in any outcome: causal supply effects; shorter waiting; demand prediction; higher hail success; three-city generalizability beyond the two outcome types observed.
