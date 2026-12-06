# NYC Gate 1.5 — Hostile review

| attack | class | response |
|---|---|---|
| 1 Positive validation exists only because the graph was densified | MANAGEABLE | The literal graph fails R1 (ever-eligible 0.218). Every reasonable spacing (5 m, 10 m, 20 m, 25 m, 50 m) gives net improvement CI > 0 at every radius. With the stay option, the literal graph is also positive (0.036, 0.067, 0.092, 0.129), but weaker. |
| 2 Explicitly adding the origin artificially improves results | RESOLVED | On the 10 m graph the stay option changes net improvement by at most 0.002. Random and permuted selectors on the same stay-inclusive sets stay near 0 (permuted net 0.006, 0.018, 0.011, 0.008). |
| 3 Stay option introduced post hoc after negative literal results | MANAGEABLE | Yes, the literal pattern was known. However, the rule is decision-theoretic, applies to every representation and null, was committed before any Gate 1.5 outcome evaluation, and barely moves the densified results. No-stay results are reported throughout. |
| 4 Densification changes the underlying search problem | MANAGEABLE | Path lengths and reachability between original walk nodes are identical (topology audit). Only attachment of segments changes, which is the intended repair. |
| 5 Candidate counts differ materially | MANAGEABLE | Mean k at 100 m: literal 2.0, 5 m 6.2, 10 m 6.1, 20 m 5.7, 25 m 5.6, 50 m 5.0. Reasonable spacings agree closely. External improvement does not rise with k (search-space null). |
| 6 Selected locations are unstable | MANAGEABLE | Same COMB choice as 10 m: 5 m 0.95, 10 m 1.00, 20 m 0.92, 25 m 0.90, 50 m 0.79 (minimum over radii); literal 0.30 (maximum). |
| 7 Proxy performance depends on one arbitrary snapping tolerance | MAJOR | The 25 m attachment tolerance is the frozen Tokyo value and was not varied here. Only the graph spacing was varied. This is an untested dimension. |
| 8 Literal Tokyo implementation is canonical, so NYC failed | MANAGEABLE | The literal rule forces moves whenever o is not attachable (origin absent for 0.769 of origins). It reaches only 0.218 of segments, which is a representation failure under R1. It is reported as decomposition, not hidden. |
| 9 The origin is not necessarily legally hail-feasible | MANAGEABLE | Origins satisfy the frozen road-class hail rule. Curb-level no-standing data are absent (stated limitation). |
| 10 The decision set should contain only relocations | RESOLVED | A relocation decision includes no relocation. Excluding it makes a graph artifact decide whether a move is mandatory. No-stay results are still reported for every representation. |
| 11 Search-space size still explains the external effect | RESOLVED | Selectors with identical sets and no proxy information: random net 0.006, 0.017, 0.009, 0.003, permuted 0.006, 0.018, 0.011, 0.008 (p = 0.002, 0.002, 0.002, 0.002). |
| 12 TLC intensity too smooth to separate nearby candidates | MANAGEABLE | At 100 m the random selector gains 0.006 while the proxy gains 0.213, so the outcome varies between nearby candidates. Twin-direction segments share Y. |
| 13 The 300 m knee is a discretization artifact | RESOLVED | The pre-registered knee definition puts the knee at 200 m in every reasonable representation. A 300 m knee is not supported. The gain does keep rising to 500 m at a diminishing rate. |
| 14 Manhattan network topology invalidates porting | MANAGEABLE | The candidate-attachment problem is specific to long Manhattan block faces and is repaired without changing distances. The proxy itself is unchanged. |
| 15 Single-city external validation | MAJOR | Only Manhattan, only demand-side pickup intensity. Not NYC-wide, and not waiting time or hail success. |

FATAL: 0; MAJOR: 2.
