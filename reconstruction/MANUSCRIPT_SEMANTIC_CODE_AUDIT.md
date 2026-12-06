# Manuscript semantic code audit

Fresh checks run by reconstruction/scripts/semantic_checks.py (results: reconstruction/semantic_checks.json), plus code reading of the scripts named below. Gate-level semantic audits (nyc_gate1, nyc_gate15, nyc_gate16, sg_gate2, sg_gate25) were consulted but not inherited as passing.

| Check | Area | Result | Evidence |
|---|---|---|---|
| T1_candidate_reconstruction | Tokyo | PASS | {"rows": 317840, "eid_in_reach": 317840, "walk_match": 317840} |
| T2_search_space_expectation_matches_kcount | Tokyo | PASS | {"abs_dev": {"100": 0.0, "200": 0.0, "300": 0.0, "500": 0.0}} |
| T3_permutation_null_source | Tokyo | PASS | {"periods": ["weekday_17", "weekend_23"]} |
| T4_kcount_outcome_free | Tokyo | PASS | {"note": "k counting reads only graphs, candidates and stored selection rows"} |
| N1_S1_selection_code_outcome_free | NYC | PASS | {"files": 14, "hits": {}} |
| N2_S2_preregistration_precedes_outcomes | NYC | PASS | {"chronology": {"nyc": {"preregistration": "9eb015c85", "first_results_commit": "3ff3e560c", "prereg_precedes_results": true}, "singapore": {"preregistration": "fdb9aa807", "first_results_commit": "868432d86", "prereg_pr |
| N3_stay_option_in_random_expectation | NYC | PASS | {"registry_stay_option": true} |
| N4_outcome_definition | NYC | PASS | {"source": "nyc_gate1/scripts/outcome_nyc.py", "unit": "pickups per hour per 100 m of street"} |
| S3_crossed_day_origin_bootstrap | Singapore | PASS | {"B": 2000, "seed": 20261130} |
| S4_repaired_geometry_primary | Singapore | PASS | {"retained_primary": 1620, "retained_gate2": 1930, "hail": {"H": 1953, "H0": 2287, "tunnel": 1, "access_no_private": 2, "cbd_named": 334}} |
| X1_no_pooled_effects_in_registry | Cross-city | PASS | {"hits": []} |
| X2_no_arithmetic_across_cities | Cross-city | PASS | {"lines": []} |
| X3_no_outcome_definition_mixing_or_forbidden_claims | Cross-city | PASS | {"hits": []} |

## Code reading

- Tokyo candidate counts: reconstruction/scripts/tokyo_kcount.py rebuilds walk reach sets (Dijkstra, 500 m cutoff, 25 m attachment) from the archived OSMnx cache and counts hail-feasible candidates per origin and radius; it never reads proxy scores. All stored Tokyo selection rows fall inside the rebuilt reach sets with identical walk distances (T1).
- Tokyo search-space expectation: mean of k/(k+1) over origins with the origin included as a competitor; the registry value equals the k-count output (T2). Permutation null and proxy gain are read from the archived Tokyo registries (T3).
- NYC: selections are produced by the outcome-blind select scripts and hashed before evaluation (N1, N2); the stay option enters both the selector and the random-feasible expectation (N3); the outcome is cleaned TLC pickups per hour per 100 m (N4); permutation and random comparators use the same decision sets.
- Singapore: November 2026 schedule and crossed day-by-origin bootstrap are implemented in the evaluation scripts (S3); the repaired barrier-aware geometry is primary and removes CBD no-pickup origins (S4); availability is averaged over complete hourly blocks; the outcome is vacant taxis within 100 m of the segment midpoint.
- Cross-city: NYC and Singapore effects are stored and rendered separately; no script computes a pooled or cross-city arithmetic quantity (X1, X2); the manuscript sources contain no waiting-time, hail-success, causal, optimal-radius or pooled-effect claim (X3). Outcome data are never read by proxy construction or selection code (N1_S1).

Overall: PASS (13/13 checks).
