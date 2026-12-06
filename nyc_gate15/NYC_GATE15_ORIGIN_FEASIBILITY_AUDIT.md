# NYC Gate 1.5 — Origin feasibility audit (2,000 frozen Gate 1 origins)

**Legal / behavioural feasibility**
- All origins are drawn from hail_ok segments, so they are legal under the frozen rule: no motorway/trunk/links/pedestrian.
- Every chosen segment was verified hail_ok in every representation: True.
- Curb-level no-standing rules are not in the data, so legal feasibility is that of the frozen road-class rule, not of curb regulation.

**Scoreable and outcome-scoreable**
- Every origin has a finite COMB score in every period (stay score equals origin score: True).
- Y is defined on every hail_ok segment (pickups per hour per 100 m on the undirected segment; zero if no pickup).

**Graph representation feasibility**
Share of origins with a walk node ≤ 25 m from their midpoint, i.e. whose own segment can enter C_r(o):

| representation | representable share | mean attach (m) | p90 attach (m) |
|---|---|---|---|
| literal | 0.231 | 44.8 | 83.4 |
| 5 m | 1.000 | 1.1 | 2.5 |
| 10 m | 1.000 | 2.0 | 4.8 |
| 20 m | 1.000 | 3.9 | 9.3 |
| 25 m | 1.000 | 4.3 | 11.9 |
| 50 m | 1.000 | 6.4 | 21.7 |

**Conclusion**
- Every origin is legal, scoreable and outcome-scoreable.
- Under the literal graph, the absence of an origin from its own set is a representation artifact, not a feasibility constraint.
- No origin is excluded. The stay option is applied to all of them.
