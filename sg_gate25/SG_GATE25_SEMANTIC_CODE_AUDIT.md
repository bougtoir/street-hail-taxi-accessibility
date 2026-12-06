# SG Gate 2.5 — Semantic code audit

All checks are computed by `sg_gate25/scripts/render_sg25.py` from the stored selections.

| Check | Result |
|---|---|
| stay_column_is_origin | True |
| decision_sets_hail_feasible | True |
| selected_within_decision_set | True |
| selected_within_radius | True |
| nearest_major_within_decision_set | True |
| permutation_nulls_use_identical_sets | True |
| unattached_have_no_selection | True |
| segment_universe_unchanged | True |
| pedestrian_route_all_exist | True |
| destinations_all_hail_feasible | True |
| outcome_blind_scripts_do_not_read_outcome | False |
| preregistration_commit | 55905b9186ab710d1a3f61665da212f42acc0e77 2026-12-05T06:55:02Z |
| preregistration_before_evaluation | True |
| selection_hash_verified_in_evaluation | True |

Scripts scanned for outcome access (pattern points.npz / api / taxi-availability / cnt100 / eval_sg25): common25.py: 0 hits, diagnose_sg25.py: 0 hits, audit_sample_sg25.py: 1 hits, audit_summary_sg25.py: 0 hits, repair_sg25.py: 0 hits, pedestrian_sg25.py: 0 hits, download_barriers_sg25.py: 1 hits, build_water_sg25.py: 1 hits.

Interpretation of the checks:
- segment identity and score identity: SG_GATE25_SCORE_IDENTITY_AUDIT.md;
- pedestrian constraints / barriers / layers: enforced in `common25.access_pairs` (crossing, barrier, grade, nearest-street, interior-projection tests) and audited per pair in SG_GATE25_PEDESTRIAN_FEASIBILITY.csv;
- stay option: column 0 of every repaired decision set is the origin at cost 0;
- network distance: eligibility and reported walking use network shortest paths plus kerb/along-segment access cost; no straight-line walking cost;
- null selectors (random expectation, global and within-subzone permutations, nearest major road, ROAD-only) use the identical repaired decision sets;
- outcome independence and no outcome-informed repair: repair, audit and pedestrian scripts open no taxi-availability file; the pre-registration commit precedes the evaluation file.
