# NYC Gate 1.5 — Candidate-rule reconstruction

| Item | A Tokyo canonical (`analysis/run_relocation.py`) | B NYC Gate 1 primary (10 m) | C NYC Gate 1 literal (`DENSIFY=0`) | D origin-eligible subset (Gate 1 post-hoc) |
|---|---|---|---|---|
| Graph | OSMnx walk graph, undirected | same, plus nodes every ≤ 10 m along each walk edge | OSMnx walk graph, undirected (Tokyo rule) | literal graph |
| Origin representation | nearest walk node to the origin midpoint (no tolerance) | same | same | same |
| Candidate representation | hail_ok drive segment whose midpoint is ≤ 25 m from a reachable walk node | same | same | same |
| Network distance | Dijkstra walk length to that node, cutoff 500 m | same | same | same |
| Hail feasibility | frozen `hail_ok` (no motorway/trunk/links/pedestrian) | same | same | same |
| Origin guaranteed in set | **no** | **no** (origin-in-set 1.000) | **no** (origin-in-set 0.231) | yes, by conditioning |
| Set can be empty | yes (origin skipped) | yes | yes | no |
| Optimizer can force a move | yes, when o is absent | yes | yes | no |
| Origin score available when o is absent | yes (S(o) used for proxy gain) | yes | yes | yes |

- The Tokyo, Gate 1 primary and Gate 1 literal rules are the same rule on different graphs.
- In every one of them, the origin's own membership depends on whether a reachable walk node lies within 25 m of its midpoint.
- Candidate-ever-eligible share: literal 0.218, 10 m 1.000.
- Gate 1.5 primary rule: J_r(o) = {o} ∪ C_r(o) (see NYC_GATE15_FORMAL_DECISION_RULE.md).
- The Tokyo origin-in-set share was not recomputed: the Tokyo reach cache is not present and Tokyo analyses are frozen.
