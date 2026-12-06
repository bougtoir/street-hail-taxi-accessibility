# NYC Gate 1.6 — Pre-registered rules (fixed before the Gate 1.6 outcome stage is run)

Stages B and C (`scripts/select_gate16.py`, `scripts/decide_primary_gate16.py`) open no TLC file. Their outputs are hashed in `data/processed/nyc_gate16/selection_manifest_gate16.json`. These rules are committed with them, before `scripts/evaluate_gate16.py` reads any TLC surface. The thresholds in `decide_primary_gate16.py` were written before any stage-B plausibility metric was inspected.

## Frozen
Study area, June 2016 TLC period and cleaning, frozen COMB proxy (weights, temporal profile), the 2,000 Gate 1 origins × 10 periods, seed 42, radii 100/200/300/500 m, 500 m Dijkstra cutoff, 10 m walk-graph densification (Gate 1.5 primary), stay-inclusive J_r(o) = {o} ∪ C_r(o), nearest-major-road benchmark, 500 global score permutations, exact random-selector expectation, origin-clustered bootstrap (5,000), outcome definition (pickups per hour per 100 m on the nearest undirected drive edge, ≤ 50 m).

## Varied: candidate/origin attachment tolerance T
T ∈ {5, 10, 15, 25, 35, 50, 75} m (Euclidean, local metric frame). 10–50 m is the pre-specified reasonable range; 5 and 75 m are boundary sensitivities.
- Origin attached iff its nearest walk node is ≤ T. Unattached origins are excluded for that T and counted. They are not resampled.
- A candidate is in C_r(o) iff a walk node within T of its midpoint is reachable within r.

## T1 Reasonable tolerance (invariance range)
T is in 10–50 m, the origin attachment rate is ≥ 0.99, and the candidate-ever-eligible share is ≥ 0.95.

## T2 Primary tolerance (outcome-blind)
- T is primary-eligible if it is reasonable and, among decision-set links and among selected relocation links, the share of implausible attachment links is ≤ 0.05.
- A link is implausible if it crosses another drive edge, leaves the study polygon, or attaches through a walk node whose nearest drive edge is neither the candidate nor adjacent to it.
- Primary: 25 m (frozen) if eligible. Otherwise the eligible T closest to 25 m, with ties going to the smaller T.

## Common sample
Origins that are attached and have ≥ 1 alternative within 100 m under every reasonable T.

## Outcome-attachment factorial
Candidate T_c ∈ {15, 25, 35} × outcome T_y ∈ {15, 25, 35, 50, 75}.
- T_y ≤ 50: the stored nearest-edge snaps are thresholded.
- T_y = 75: only the pickups that were unmatched at 50 m are re-snapped, with the identical sjoin_nearest rule (EPSG:32618).

## Invariance (stay-inclusive, all reasonable T, T_y = 50)
| Dimension | STABLE | MODERATELY SENSITIVE | UNSTABLE |
|---|---|---|---|
| 1 net external improvement positive | net > 0 at every T × radius | net > 0 for r ≥ 200 m at every T, not at 100 m | otherwise |
| 2 95% CI above zero | CI lower > 0 at every T × radius | CI lower > 0 at ≥ 3 radii for every T | otherwise |
| 3 proxy beats random / permuted | perm p < 0.05 and net > random net in every cell | failures in ≤ 10% of cells | otherwise |
| 4 heuristic conclusion | same verdict (CI > 0 / ∋ 0 / < 0) per radius at every T | differs at one radius, never "worse" | otherwise |
| 5 frontier | knee = 200 m at every T (STABLE AT 200 m) | knees defined and within 100 m (SHIFTED BUT SIMILAR) | otherwise (UNSTABLE) |
| 6 no single tolerance creates the effect | dim 1 not UNSTABLE and max–min net across T ≤ 0.10 at every radius | dim 1 not UNSTABLE, range > 0.10 | dim 1 UNSTABLE |
| 7 common sample agrees | common-sample CI lower > 0 and \|common − full\| ≤ 0.05 in every cell | all common-sample nets > 0 | otherwise |

The knee is defined as in Gate 1.5 R3: the smallest r_k ∈ {200, 300} where the marginal net gain per 100 m from r_k to the next radius is < 50% of the 100→200 m gain.

## Gate
- **NYC GATE 1.6 GO**: dimensions 1, 2, 3, 6 and 7 are STABLE, dimension 5 is not UNSTABLE, a primary tolerance exists, the clean reproduction passes, and no hostile item is FATAL.
- **NO-GO**: dimension 1 or 3 is UNSTABLE, no primary tolerance exists, or any hostile item is FATAL.
- **PARTIAL GO**: otherwise.

## Singapore
- SINGAPORE GATE 2 — GO if Gate 1.6 is GO.
- SINGAPORE GATE 2 — GO also if Gate 1.6 is PARTIAL GO with dimensions 1–3 STABLE.
- Otherwise HOLD.
