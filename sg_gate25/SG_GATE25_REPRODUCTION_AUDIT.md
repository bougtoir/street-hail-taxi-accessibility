# SG Gate 2.5 — Clean-clone reproduction

Status: **PASS** (clone commit `5bb4232d09463bccd8106a4d28bc218b441d180f`; `sg_gate25/SG_GATE25_REPRODUCTION_CHECK.json`).

- Procedure: `sg_gate25/scripts/reproduce_clean_sg25.sh <empty dir>` clones the pushed branch, links raw inputs read-only, rebuilds Gate 2 study area, segments, selection (500 + 500 permutations, T = 10/15/25 m) and QC from raw, then runs every Gate 2.5 stage; `compare_reproduction_sg25.py` compares.
- Stages: sg_gate2: build_study_area_sg, build_segments_sg, select_sg (T = 10/15/25, 500 + 500 permutations), qc_sg; sg_gate25: diagnose_sg25, audit_sample_sg25, repair_sg25 (T = 10/15/25 + H0, 500 + 500 permutations), audit_summary_sg25, pedestrian_sg25, evaluate_sg25 (B = 2000), render_sg25.
- Selection hashes: selection_manifest_sg.json 9/9, selection_manifest_sg25.json 10/10.
- Byte-identical files: SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv True, SG_GATE25_FAILURE_MODE_SUMMARY.csv True, SG_GATE25_PEDESTRIAN_FEASIBILITY.csv True, audit_sample_t15.csv True.
- Canonical registry values compared: 2790; differences: 0 (volatile fields excluded: created_utc, runtime_s, seconds, acquired_utc, reproduction, commit, decision, manuscript, C8_clean_reproduction, selection_manifest_sha256; the decision is compared as `decision_if_reproduction_passes`).
- Seeds: origins 42, permutations 42, audit sample 20261205, bootstrap 20261130.
