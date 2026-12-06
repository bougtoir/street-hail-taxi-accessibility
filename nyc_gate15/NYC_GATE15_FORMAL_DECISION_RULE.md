# NYC Gate 1.5 — Formal decision rule (pre-registered before any Gate 1.5 outcome evaluation)

## Decision problem
For origin o (a hail-feasible street segment), radius r ∈ {100, 200, 300, 500} m, period t, and frozen proxy score S_t (COMB = A_C, unchanged from Tokyo/Gate 1):

- C_r(o): hail-feasible segments whose midpoint is within 25 m of a walk-graph node reachable from o within network distance r. This is the Gate 1 / Tokyo rule.
- **Primary decision set: J_r(o) = {o} ∪ C_r(o).** The origin enters at walking distance 0.
- j*(r) = argmax_{j ∈ J_r(o)} S_t(j). Ties go to the smallest walking distance, so they resolve to o ("no relocation"). The decision set is never empty, and o is chosen whenever no alternative scores strictly higher.
- External outcome: ΔY(r) = Y_t(j*(r)) − Y_t(o). If j*(r) = o, then ΔY(r) = 0 by construction. This is the optimal "stay" decision, not a failure. Stays count in the denominator of P[ΔY>0], P[ΔY<0] and net improvement.

## Justification
- A relocation decision includes "do not relocate". In the Gate 1 / Tokyo implementation, o is in the set only if a reachable walk node lies within 25 m of o's own midpoint. That is a graph-representation property, not a behavioural or legal one.
- o is legal by construction: origins are drawn from hail-feasible segments under the frozen rule, which excludes motorway/trunk/links/pedestrian. o is scoreable (finite S_t) and outcome-scoreable (Y defined on every hail-feasible segment).
- No origin is therefore excluded on feasibility grounds.

## What is not changed
Proxy weights, temporal profile, the 2,000 origins (seed 42, Gate 1 `origin_eid.npy`, hash-checked), the TLC outcome definition (June 2016 primary), the study area, the OSM network, the 25 m snap tolerance and the radii. Only the candidate-set logic (stay option) and the walk-graph representation (sensitivity) vary.

## Status of the stay option relative to the data
- The literal-rule forced-move diagnostic was seen in Gate 1 as a POST-HOC analysis. The stay option is therefore not blind to that pattern.
- Its justification is decision-theoretic and does not depend on the outcome. It is applied identically to every representation and to every null selector (permutation, random, nearest-major-road).
- The no-stay results are reported alongside for every representation.
