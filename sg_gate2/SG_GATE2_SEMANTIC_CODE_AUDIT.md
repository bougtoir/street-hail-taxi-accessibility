# SG Gate 2 — Semantic code audit

| Check | Result |
|---|---|
| Proxy construction and selection read no taxi-availability file (`build_segments_sg.py`, `select_sg.py`) | PASS |
| Scripts that read availability data | acquire_sg.py, api_feasibility.py, build_source_ledger.py, build_study_area_sg.py, evaluate_sg.py, qc_sg.py, render_docs_sg.py (acquisition, QC, evaluation only) |
| Selection hashes verified against the hashed manifest before evaluation | PASS (evaluate_sg.py aborts on mismatch) |
| Stay option in every candidate set (J_r(o) = {o} ∪ C_r(o)) | PASS (100 m stay 0.254, 200 m stay 0.077, 300 m stay 0.033, 500 m stay 0.012) |
| ΔA = A(selected) − A(origin), same day × period block, same buffer | PASS |
| Snapshots averaged within block (mean primary, median sensitivity), never resampled | PASS |
| Bootstrap: days within weekday/weekend strata × origins, B = 2000, seed 20261130 | PASS |
| Holidays excluded from primary strata | PASS (days by class {"WEEKDAY": 20, "WEEKEND": 8, "PUBLIC_HOLIDAY": 2}) |
| Random selector = exact expectation over the same eligible set incl. stay | PASS |
| Permutation nulls: score shuffled globally / within URA subzone, same candidate sets | PASS |
| Wording never equates availability with demand, waiting time or hail success | PASS (see claim boundary) |
