# NYC Gate 1.5 — Hail-feasibility preservation

- The candidate universe (hail_ok segments) is computed before and independently of the walk graph. Densification cannot add segments.
- Every segment chosen by the proxy, the nearest-major-road heuristic and a sample of permutation selectors is hail_ok and not motorway/trunk/link/pedestrian: literal True (2777 distinct), 5 m True (5536 distinct), 10 m True (5538 distinct), 20 m True (5549 distinct), 25 m True (5529 distinct), 50 m True (5540 distinct).
- Inserted nodes lie on existing walk-edge geometries, so no pedestrian-inaccessible location is created.
- Limitation, unchanged from Tokyo: the 25 m attachment tolerance can attach a pedestrian to a carriageway across a barrier. Densification makes this tolerance bind more often. The tolerance itself was not varied in this gate.
