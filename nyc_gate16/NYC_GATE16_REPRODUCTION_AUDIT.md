# NYC Gate 1.6 — Reproduction audit

**Procedure**
- `scripts/reproduce_clean16.sh` clones the pushed branch into an empty directory. It refuses a non-empty target.
- It links the raw OSM/TLC snapshots and the archived TLC documentation read-only.
- It copies the Gate 1 frozen inputs (`segments_nyc.parquet`, `segments_nyc_geom.geojson`, `counts_2016-06.parquet`, `pickups_2016-06.parquet`) and the two Gate 1.5 arrays used only for the equality audit.
- It deletes every Gate 1.6 array, then reruns stage B (all 7 tolerances, 500 permutations), stage C, stage D, the supplements and the audits.
- `scripts/compare_reproduction16.py` compares the clone with the working copy.

**Results**
- Scope: full stage B (all 7 tolerances, 500 permutations), R1/R2 decision, stage D evaluation and audits rerun in an empty clone.
- Clone outputs regenerated: True. Check bound to the current registry: True.
- Clone head 5fde64417d4053f9d44cfdd35a627609b4309797, working head 5fde64417d4053f9d44cfdd35a627609b4309797.
- Selection files SHA-256 identical: **True** (14 files). Representation metrics identical: True. T1/T2 decision identical: True.
- Clone selections match the pre-registration commit: True.
- Canonical registry values differing (excluding `_provenance` and runtimes): **0**. Runtime fields differing: 7.
- **Reproduction: PASS**
