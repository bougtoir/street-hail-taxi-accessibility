# NYC Gate 1 — Hardcode / provenance audit

Registry: `analysis/nyc_gate1_canonical_results.json`, written only by `nyc_gate1/scripts/evaluate_nyc.py`. It holds the results, cleaning counts, selection metadata, proxy inputs, the environment and the provenance hashes.

| Output | Producer | Numbers typed by hand? |
|---|---|---|
| `NYC_GATE1_DISTANCE_FRONTIER.csv` | `evaluate_nyc.py` | no |
| `NYC_GATE1_ANALYTICAL_NULL.md`, `NYC_GATE1_SIMULATION_NEED_DECISION.md`, `HOSTILE_REVIEW_NYC_GATE1.md`, `NYC_GATE1_FINAL_HANDOFF.txt` | `render_docs.py` (f-strings from the registry) | no; the decision is derived by rule |
| `NYC_GATE1_DATA_LEDGER.csv` | `build_data_ledger.py` (file inventory + SHA-256 against the acquisition ledger) | descriptors only (licence, role) |
| `NYC_GATE1_LEAKAGE_CHECK.json`, `NYC_GATE1_SYNTHETIC_NULL_CHECK.json`, `NYC_GATE1_OSM_ATTIC_CHECK.json` | the corresponding scripts | no |
| Hand-written documents (SPEC, ROLE, TEMPORAL, STUDY_AREA, OUTCOME_DEFINITION, TLC_CLEANING, LEAKAGE, DESTINATION, SEMANTIC, this file, REPRODUCTION) | analyst | they contain only design constants (radii, seeds, σ, thresholds, dates) and pointers to registry keys, no result values |

Design constants that appear in code by necessity: the frozen Tokyo constants (`HOURS6_5`, `COUNTS`, `CLASS_W`, kernel weights, σ, radii, seed, N_ORIGINS) and the pre-specified outcome constants (snapping 50/25 m, 25 m length floor, cleaning bounds, B = 5,000, B_day = 200, n_perm = 500). No result-derived number is used as an input anywhere.

Check: `grep` of the hand-written `.md` files for decimals with ≥ 3 significant digits finds only design constants and the dates of the OSM / TLC objects.
