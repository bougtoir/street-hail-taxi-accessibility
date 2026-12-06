# NYC Gate 1.5 — Pre-registered analysis rules (fixed before the Gate 1.5 outcome stage is run)

Stage B (`scripts/select_gate15.py`) uses no outcome data. Its outputs are hashed in `data/processed/nyc_gate15/selection_manifest_gate15.json`. The rules below are committed together with the stage B outputs, before `scripts/evaluate_gate15.py` reads any TLC surface.

## Representations
Literal OSMnx walk graph (s = 0) and densification spacings s ∈ {5, 10, 20, 25, 50} m. Each one is combined with and without the stay option. Selector: frozen COMB.

## R1 Reasonable representation (outcome-blind)
A representation is *reasonable* if:
- (a) its candidate-ever-eligible share is ≥ 0.95, i.e. a pedestrian can attach to almost every hail-feasible segment; and
- (b) path lengths between original walk nodes are preserved (path-audit max |Δ| < 0.01 m vs literal, with identical reachability).

Representations that fail are reported but are excluded from the invariance assessment.

## R2 Primary representation (outcome-blind)
- Reference: s = 5 m (finest).
- s qualifies if it is reasonable and if, at every radius, (i) the mean Jaccard overlap of J_r(o) with the 5 m sets is ≥ 0.90 and (ii) the share of origin-periods with the same COMB choice as 5 m is ≥ 0.90.
- Primary = 10 m (the Gate 1 canonical spacing) if 10 m qualifies; otherwise the coarsest qualifying spacing finer than 10 m.

## R3 Invariance dimensions (stay-inclusive, all reasonable representations)
| Dimension | STABLE | MODERATELY SENSITIVE | UNSTABLE |
|---|---|---|---|
| 1 sign of net improvement | net > 0 with 95% CI > 0 at every radius and representation | all point estimates > 0, some CI includes 0 | any point estimate ≤ 0 |
| 2 radius ordering | net improvement non-decreasing in r for every representation | violations all ≤ 0.02 | any violation > 0.02 |
| 3 proxy beats no-relocation | mean ΔY CI > 0 everywhere | all point estimates > 0 | any point estimate ≤ 0 |
| 4 proxy vs nearest-major-road | same verdict pattern (CI > 0 / CI ∋ 0 / CI < 0) by radius in every representation | patterns differ at one radius | patterns differ at ≥ 2 radii |
| 5 magnitude class (net: < 0.10 small, 0.10–0.30 moderate, ≥ 0.30 large) | same class per radius everywhere | classes differ by one step | differ by two steps |
| 6 frontier knee | same knee everywhere | knee shifts by one radius step | otherwise |

Knee: the smallest radius r_k ∈ {200, 300} after which the marginal net-improvement gain per 100 m (r_k → next radius) is < 50% of the 100→200 m gain per 100 m. "None" if neither qualifies.

## R4 Case and gate
- CASE A (ROBUST): dimensions 1 and 3 STABLE and no dimension UNSTABLE.
- CASE C (IMPLEMENTATION-DEPENDENT): dimension 1 or 3 UNSTABLE.
- CASE B (PARTIALLY ROBUST): otherwise.
- **NYC GATE 1.5 GO** = CASE A, the clean reproduction passes, null selectors share the decision sets, and no FATAL hostile item.
- **PARTIAL GO** = CASE B, or CASE A with a reproduction or review failure that is not fatal.
- **NO-GO** = CASE C or any FATAL item.

## R5 Singapore
- SINGAPORE NEXT — GO if Gate 1.5 is GO.
- SINGAPORE NEXT — GO also if Gate 1.5 is PARTIAL GO with dimension 1 STABLE.
- Otherwise HOLD.

## Inference
- Origin-clustered bootstrap: 5,000 replicates, ratio estimators, origins resampled with all their periods (as in Gate 1).
- Permutation selector: 500 global permutations of COMB applied to the identical stay-inclusive sets. Statistic: net improvement, one-sided p = (1 + #{null ≥ obs}) / (1 + n).
- Random selector: exact expectation over J_r(o), including stay.
- Nearest-major-road: nearest w_road = 1 segment in J_r(o), so o itself if o is major.
- Walking speed: 4.5 km/h, as in Gate 1.
- Candidate-count stratification: P[ΔY>0] and the proxy-minus-random contrast by quartile of k (descriptive only).
