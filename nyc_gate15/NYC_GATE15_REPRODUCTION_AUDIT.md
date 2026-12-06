# NYC Gate 1.5 — Reproduction audit

`scripts/reproduce_clean15.sh` clones the pushed branch into an empty directory and links the raw OSM snapshot read-only. It copies the Gate 1 frozen inputs (`segments_nyc.parquet`, `counts_2016-06.parquet`; Gate 1 clean reproduction in nyc_gate1/NYC_GATE1_REPRODUCTION_AUDIT.md) and deletes all Gate 1.5 selection arrays. It then reruns stage B, R1/R2, stage D and the audits. `scripts/compare_reproduction15.py` compares the result with the working copy.

- Scope: full stage B (all 6 representations, 500 permutations), R1/R2 decision, stage D evaluation and audits rerun in an empty clone. Clone outputs regenerated (not the committed files): True. Check bound to the current registry (SHA-256 match): True.
- Clone head 9aa643833fabf6ed2576e236f6bf3941c6aea171, working head 9aa643833fabf6ed2576e236f6bf3941c6aea171.
- Selection files SHA-256 identical: **True** (12 files). Representation metrics identical: True. R2 decision identical: True.
- Clone selections match the pre-registration commit: True.
- Canonical registry values differing (excluding `_provenance` and wall-clock runtimes): **0**; runtime fields differing: 6.
- Seeds: origins 42 (Gate 1), permutations 42, bootstrap 42, distance spot check 7.
- Pre-registration commit: 7a92c81058b3e3cc1e65092205bad9a04c8a4098 2026-12-05T02:38:17Z.
