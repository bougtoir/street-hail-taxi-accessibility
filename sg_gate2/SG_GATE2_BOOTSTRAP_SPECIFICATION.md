# SG Gate 2 — Bootstrap specification (fixed before outcome analysis)

Hierarchy: RAW 5-min snapshots → LEVEL 1 day × anchor-hour mean surface (complete blocks only) → LEVEL 2 period surface (weekday/weekend × hour = mean of its LEVEL-1 blocks over days) → LEVEL 3 origin × period ΔA summaries.

Crossed two-stage bootstrap, `numpy.random.default_rng(20261130)`, B = 2,000 replicates, 95 % percentile interval (2.5th and 97.5th percentiles).
1. Days: resample days with replacement **within stratum** (20 weekdays, 8 weekend days; holidays are not in the primary). A drawn day keeps all of its complete blocks. Duplicated days enter with their multiplicity (weights). A period with no complete block in a replicate is dropped for that replicate and the count of such cases is reported.
2. Origins: resample the attached origins with replacement; an origin keeps all its periods and radii; duplicates enter with multiplicity.
3. The statistic is recomputed on the resampled day × origin structure: surfaces are rebuilt from the drawn days, selections stay fixed (they are outcome-blind).
Snapshots are never resampled. The same replicate draws are used for P[ΔA > 0], P[ΔA < 0], net improvement, mean ΔA, the selector-minus-heuristic contrasts (random expectation, nearest major road, ROAD) and every sensitivity, so contrasts are paired.

Permutation nulls use the observed surface; p = (1 + #{null net ≥ observed net}) / 501.
Support reported as calendar days and complete blocks, not API calls.
