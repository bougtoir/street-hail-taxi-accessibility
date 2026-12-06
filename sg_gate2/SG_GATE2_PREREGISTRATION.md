# SG Gate 2 — Pre-registration

Committed before bulk acquisition of the primary period and before any Singapore validation result is calculated. Commit SHA, timestamp and branch are recorded in `SG_GATE2_PREREGISTRATION_CHRONOLOGY_AUDIT.md` and in `SG_GATE2_FINAL_HANDOFF.txt` (a file cannot contain its own commit SHA).

Question: do locations chosen by the frozen Tokyo selector have higher independently observed available-taxi supply than the origin? Singapore availability data are OUTCOME ONLY.

Frozen files (this commit): SG_GATE2_PREREGISTRATION.md, SG_GATE2_ROLE_AND_CLAIM_BOUNDARY.md, SG_GATE2_HISTORICAL_API_FEASIBILITY.md, SG_GATE2_TEMPORAL_DESIGN.md, SG_GATE2_SNAPSHOT_SCHEDULE.csv, SG_GATE2_CALENDAR_CLASSIFICATION.csv, SG_GATE2_COMPLETENESS_RULE.md, SG_GATE2_BOOTSTRAP_SPECIFICATION.md, SG_GATE2_OUTCOME_DEFINITION.md, SG_GATE2_OUTCOME_BUFFER_PRE_SPECIFICATION.md, SG_GATE2_INFERENCE_STRUCTURE.md, SG_GATE2_STUDY_AREA_DECISION.md, SG_GATE2_TAXI_REGIME_AUDIT.md, SG_GATE2_FROZEN_PROXY_PORT.md, scripts/*.py.

## Data and period
- data.gov.sg `/v1/transport/taxi-availability?date_time=` (LTA feed; taxis available for hire, "Hired"/"Busy" excluded), no API key, ≥ 1 s between requests, up to 8 retries with back-off.
- Primary period 2026-11-01 … 2026-11-30, Asia/Singapore; anchor hours 08/13/17/21/23; 12 requests per hour at 5-min steps; 1,800 planned requests (`SG_GATE2_SNAPSHOT_SCHEDULE.csv`). No 2016 data in the primary pass.
- Calendar: 20 WEEKDAY, 8 WEEKEND, 2 PUBLIC_HOLIDAY (excluded from both strata; holiday sensitivity only).
- Completeness, technical validity and anomaly flags: `SG_GATE2_COMPLETENESS_RULE.md` (block complete iff ≥ 9/12 valid snapshots; anomaly candidates retained).
- Rainfall: NEA `/v1/environment/rainfall?date=` per day, for the context audit and the heavy-rain sensitivity only.

## Study area, network and proxy
- URA MP2019 Central Area (`SG_GATE2_STUDY_AREA_DECISION.md`); OSM attic 2026-11-15; frozen proxy port (`SG_GATE2_FROZEN_PROXY_PORT.md`).
- Hail feasibility: frozen Tokyo rule (primary). Sensitivity R: also exclude, in every period, all segments whose OSM name is in `CBD_NO_PICKUP` (scripts/common_sg.py, from the LTA CBD map). Origins on such roads are treated as illegal origins and dropped in R.

## Selection (outcome-blind)
- 2,000 origins (uniform over hail-feasible segments, `default_rng(42)`), stay option `J_r(o) = {o} ∪ C_r(o)`, radii 100/200/300/500 m, 500 m Dijkstra cutoff, walk graph densified ≤ 10 m, selector COMB (A_C) for the matching period.
- Attachment: **primary T = 15 m** (NYC Gate 1.6 primary), sensitivity 10 and 25 m. The NYC T1/T2 geometric criteria are computed and reported as representation diagnostics; they do not move the primary T in Singapore, so the primary is identical across cities and is not chosen per city. Origins farther than T from the walk graph are excluded and counted.
- Selections and 500 global + 500 within-subzone permutations are hashed in `data/processed/sg_gate2/selection_manifest_sg.json` and committed before evaluation.

## Outcome
- Primary: mean (over valid snapshots of each complete block, then over blocks of the period) count of available taxis within 100 m of the segment midpoint (EPSG:3414). Sensitivity buffers 50/200 m. Median aggregation = sensitivity.
- ΔA = A(j*, p) − A(o, p); |ΔA| < 1e-9 counts as zero. Endpoint P[ΔA > 0]; also P[ΔA < 0], zero share, net = P+ − P−, mean, median, stay fraction, mean chosen distance and walking time (75 m/min).
- Secondary: nearest-available-taxi distance (median per block; improvement = decrease); edge-attached density (points ≤ 15 m from a drive edge, per hour per 100 m).

## Inference and nulls
- Crossed day × origin bootstrap (`SG_GATE2_BOOTSTRAP_SPECIFICATION.md`), B = 2,000, seed 20261130.
- Nulls/benchmarks on identical candidate sets and surfaces: stay; random member of J_r(o) (exact expectation); 500 global and 500 within-subzone score permutations; nearest major road; ROAD selector (S_ROAD).
- Supply-preserving null: the within-subzone permutation keeps each subzone's set of candidate scores (and so the coarse supply–score alignment) and breaks only the within-zone alignment; no further null.

## Robustness classes
STABLE: same sign at every radius and CI > 0 wherever the primary CI > 0. MODERATELY SENSITIVE: same sign everywhere, CI > 0 lost at ≥ 1 radius. UNSTABLE: sign flips at ≥ 1 radius. Applied to buffers (50/200 m), attachment (10/25 m), R, median aggregation, heavy rain (island-mean daily rainfall ≥ 20 mm excluded), completeness 6/12 and 12/12, anomaly-flag exclusion, secondary outcomes.

## Gate rules
- SUPPLY EXTERNAL VALIDATION SUPPORTED: net CI > 0 at all four radii; the proxy net exceeds the random expectation net and both permutation nulls (p < 0.05) at ≥ 3 radii; buffer and attachment sensitivities both STABLE.
- NOT SUPPORTED: no permutation null is beaten at any radius, or net CI > 0 at no radius.
- PARTIAL: otherwise.
- SUPPORTED → SINGAPORE GATE 2 GO; PARTIAL → PARTIAL GO; NOT SUPPORTED → NO-GO. DATA COLLECTION REQUIRED only if fewer than 15 weekday or fewer than 6 weekend days have ≥ 4 of 5 complete blocks.
- Distance frontier: no knee imposed; marginal net gain per added 100 m reported; "diminishing returns" if it decreases monotonically, "non-monotone" otherwise.
- A negative or null Singapore result is an equally valid answer (`CROSS_CITY_NYC_SG_TRIANGULATION.md` categories).

## Chronology note
A first bulk acquisition was started before the mandatory addendum arrived. It ran ~3 min (120 snapshots: 2026-11-01 complete and part of 2026-11-02) and was stopped. The files were moved unopened to `data/raw/sg_gate2/api/pre_prereg_quarantine/`. They were never parsed, summarised or used, and are only compared by hash with the post-commit re-acquisition (immutability check).
