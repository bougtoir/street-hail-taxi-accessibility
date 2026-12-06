# NYC Gate 1 — Reproduction audit

## Archive

| Item | Where |
|---|---|
| Source URLs, UTC acquisition times, query parameters (Socrata `$where` per hour window; Overpass query + `[date:]`), byte counts, SHA-256, completeness, terms | `data/raw/nyc_gate1/acquisition_ledger.jsonl` (per file); `nyc_gate1/NYC_GATE1_DATA_LEDGER.csv` (per source, verified on disk) |
| OSM snapshot date | 2016-06-15T00:00:00Z (Overpass attic, maps.mail.ru) |
| TLC file IDs | NYC Open Data uacg-pexx (2016 Yellow Taxi Trip Data); one file per (date, hour) under `data/raw/nyc_gate1/tlc/socrata_hours/` |
| Filtering decisions | `NYC_GATE1_TLC_CLEANING_AUDIT.md`; counts per rule in the registry |
| Environment | Python 3.10.12, numpy 2.2.6, pandas 2.3.3, scipy 1.15.3, osmnx 2.0.7, geopandas 1.1.4 |
| Random seeds | origins/permutations 42; origin bootstrap 42; day bootstrap 42 + 7; synthetic check 1 |
| Lock | pre-registration 9eb015c8539b2ccb51dde3338e510234a56471e7 2026-12-05T00:35:53Z; selection SHA-256 manifest `data/processed/nyc_gate1/selection_manifest.json` |
| Raw-data ledger hash at evaluation | fb3dbe036b65a02aad17c15168e5200f1b068d9553527f64340397918486f1df |

## Clean reproduction

`nyc_gate1/scripts/reproduce_clean.sh` clones the pushed branch into an empty directory, links the raw snapshots read-only (data/raw is not in git: licence and size), deletes the committed selection manifest, and reruns stages A–D (study area → proxy port → both selections → outcome surface → evaluation). `compare_reproduction.py` compares the result with the working copy.

- Scope of this check: stage D re-evaluation of the clean clone at the review-fix commit; its stage A-C outputs were restored from the commit. A full rerun of stages A-D in an empty clone at 37d6d2de7 gave identical selection hashes (7 files) and differed only in 2 creation timestamps (selection/created_utc, selection/literal/created_utc).
- Selection files (origins, selections, transfers, 500 + 500 permutation choices, reach sets): SHA-256 identical: **True** (7 files).
- Canonical registry values differing (excluding `_provenance` and creation timestamps): **0**; creation-timestamp fields differing: 0.
- Clone HEAD 493ff977f9090f0159cc125418d268614c24514b vs working HEAD 493ff977f9090f0159cc125418d268614c24514b.

Not reproducible from the public internet alone: re-querying Socrata/Overpass today may return different bytes (portal re-exports, Overpass server versions). The archived raw snapshots are the reference. A re-acquisition should be compared through the ledger checksums and treated as a new version, not as an exact reproduction.
