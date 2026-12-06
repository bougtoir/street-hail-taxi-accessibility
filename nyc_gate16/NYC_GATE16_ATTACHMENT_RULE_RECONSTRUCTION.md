# NYC Gate 1.6 — Attachment-rule reconstruction (Gate 1 / 1.5 code as frozen)

| Object | Attached to | Rule (Gate 1.5 primary) | Metric | Tolerance | Ties | Unmatched |
|---|---|---|---|---|---|---|
| Origin (midpoint of a hail-feasible Gate 1 origin segment) | nearest node of the 10 m-densified walk graph | `cKDTree.query`, k = 1 | Euclidean, local metric frame | **none** in Gate 1 / 1.5 (max observed 5.0 m) | first index | n/a |
| Candidate drive segment (midpoint) | every reachable walk node within the tolerance; network distance = min over those nodes of the Dijkstra walk length | `query_ball_point(midpoint, 25)` | Euclidean link, then network distance | **25 m** (`SNAP` in select_gate15.py) | lexicographic (distance, query order) | segment absent from C_r(o) |
| TLC pickup point | nearest undirected drive edge (all drive classes) | `gpd.sjoin_nearest(max_distance=50)` in EPSG:32618 | Euclidean to the edge geometry | **50 m** (`SNAP` in outcome_nyc.py) | first match kept | dropped: 5709 of 2488586 pickups |
| Road segment ↔ outcome | Y is defined per undirected segment (`useg`); both directions share Y | identity join on `useg` | — | — | — | — |
| Road segment ↔ walk network | only through the candidate link above; drive and walk graphs are separate OSMnx graphs | — | — | 25 m | — | — |

**Every use of 25 m**
- (1) Gate 1.5 candidate link `SNAP = 25` (the subject of this gate).
- (2) Gate 1 secondary outcome `n25` = pickups within 25 m. It is a sensitivity column, not the primary outcome.
- (3) The minimum segment length used to normalise intensity, `max(length, 25 m)`. This is an outcome-definition constant and is held fixed.
- (4) The Tokyo canonical candidate rule, which Gate 1.5 reproduces.

**Properties of the frozen rule**
- **Barriers:** the candidate link is a straight segment. Nothing prevents it from crossing another street, a divided highway or the study boundary. Barriers enter only through the walk-graph topology of the network distance.
- **Road class:** only `hail_ok` segments can be candidates (no motorway/trunk/links/pedestrian). Outcome points snap to all drive classes.
- **Direction:** directed candidate segments share the outcome of their undirected `useg`.
- **Origin:** the origin is always in the stay-inclusive set J_r(o) = {o} ∪ C_r(o).

**Gate 1.6 changes**
- The candidate-link tolerance becomes T.
- The same T becomes a maximum for the origin link. Origins beyond T are excluded and counted, not resampled.
- The outcome tolerance is varied separately, in the factorial.
