# SG Gate 2 — Reproduction audit

Clean clone of `1af3748e4333552b9b3ebf1c9f90511334ab328c` into an empty directory; raw API archive and OSM inputs copied by path; stages re-run: build_study_area_sg, build_segments_sg, select_sg (T = 10/15/25, 500 + 500 permutations), qc_sg, evaluate_sg (B = 2000), render_docs_sg.

- Selection hashes matched: 9 / 9
- Canonical numeric leaves compared: 2233; differing: 0 (excluded volatile keys: created_utc, runtime_s, seconds, acquired_utc)
- Status: **PASS**
