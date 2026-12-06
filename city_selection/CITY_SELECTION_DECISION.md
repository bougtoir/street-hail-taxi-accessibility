# City-selection decision (Phase 8, 9, 18)

PRIMARY DECISION: **B. PARTIAL CROSS-CITY EXTENSION GO**

Why not A: no screened city offers both the same proxy inputs (which are trivial, since they are OSM) and a hourly taxi-use anchor with the same semantics as the Tokyo user-monitor survey, together with a Tokyo-like regime. Every second city needs at least the temporal-anchor substitution. The cities worth adding are the ones whose data are richer than Tokyo's, and that changes the scientific question from replication to validation.
Why not C: real-data extension is feasible and resolves the uncertainty the paper currently cannot touch (Level 5), so falling back to theory plus simulation alone is not forced by data.
Why not D: at least two cities pass the licence, reproducibility and granularity gates.

Selected cities and the uncertainty each resolves
| City | Role | Question answered | Not answered |
|---|---|---|---|
| New York City (Manhattan south of W110/E96; yellow trips 2015 with GPS points) | PRIMARY: C external validation + B contrast + E destination alignment | Does proxy self-optimisation gain track observed pickup intensity? Do destination-aligned relocations (D_j, P_j) differ from detours on observed trips? | waiting time, hail success, vacant supply |
| Singapore (Central Area; data.gov.sg vacant-taxi coordinates, about 1 min, 2016-) | SECONDARY: C external validation, supply side | Do proxy-optimal segments coincide with observed vacant-taxi presence? | demand, hail success, destinations |
| Osaka (optional) | A/D replication on the same Japanese data stack | Does the distance-gain curve recur on another network? | any validity question |

Not selected: London (contrast without outcome data; the larger PHV fleet is not hailable). Hong Kong (one fleet's current-only feed, EPHEMERAL; time-windowed zone rules). Seoul (unverified). Chicago and Washington DC (coarser alternates: tract centroids with 15-min rounding; blocks with hourly rounding). The 10 European / North American / Australian cities offer stands or counts only.

Approved wording on the single-city limitation (supported by this audit):
"We did not identify another comparably large city for which the same spatial proxy, including a city-level hourly taxi-use profile of the same kind, could be reconstructed from openly accessible inputs at equivalent spatial and temporal granularity; the cities with richer public taxi data (New York City, Singapore) supply outcome or supply observations that Tokyo lacks, so we use them for external validation rather than as strict replications."
Do not write: "No other city has such data."
