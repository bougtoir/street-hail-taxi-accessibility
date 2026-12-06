# SG Gate 2 — Pre-registration chronology audit (from Git history)

| Event | Evidence |
|---|---|
| Pre-registration lock | commit `fdb9aa8070d712c0cda66c4259f4a09462f8a93a` at 2026-12-05T04:21:58Z, branch `devin/1796443835-street-hail-sg-gate2` |
| Files frozen | 26 files: `SG_GATE2_BOOTSTRAP_SPECIFICATION.md`, `SG_GATE2_CALENDAR_CLASSIFICATION.csv`, `SG_GATE2_COMPLETENESS_RULE.md`, `SG_GATE2_FEASIBILITY_LEDGER.csv`, `SG_GATE2_FROZEN_PROXY_PORT.md`, `SG_GATE2_HISTORICAL_API_FEASIBILITY.md`, `SG_GATE2_INFERENCE_STRUCTURE.md`, `SG_GATE2_OUTCOME_BUFFER_PRE_SPECIFICATION.md`, `SG_GATE2_OUTCOME_DEFINITION.md`, `SG_GATE2_PREREGISTRATION.md`, `SG_GATE2_ROLE_AND_CLAIM_BOUNDARY.md`, `SG_GATE2_SNAPSHOT_SCHEDULE.csv`, `SG_GATE2_SOURCE_LEDGER.csv`, `SG_GATE2_STUDY_AREA_DECISION.md`, `SG_GATE2_TAXI_REGIME_AUDIT.md`, `SG_GATE2_TEMPORAL_DESIGN.md`, `acquire_sg.py`, `api_feasibility.py`, `build_acquisition_ledger.py`, `build_segments_sg.py`, `build_source_ledger.py`, `build_study_area_sg.py`, `common_sg.py`, `download_osm_sg.py`, `make_schedule_sg.py`, `select_sg.py` |
| First primary-period request after the lock | 2026-12-05T04:22:05+00:00 (acquisition log) |
| Outcome-blind selections hashed | commit `74cd4368a7973d4073790b1c39ad04c6bbccd4c8` at 2026-12-05T04:29:19Z |
| First commit of the canonical results | 868432d864ace1ca9e3fa4ef94b53f45c87d0156 2026-12-05T05:11:12Z |
| Validation files in the pre-registration tree | 0 |

Outcome-blindness: no Singapore effect estimate, radius-specific result, selector ranking, tuned buffer, tuned tolerance or day/hour selection exists in or before the lock. Pre-lock content was limited to API feasibility (availability, depth, timestamps, total counts) and outcome-blind network/selection diagnostics.

Deviation: a first bulk acquisition started before the addendum arrived (120 snapshots, ~3 min). It was stopped, quarantined unopened and never used. The post-lock re-acquisition reproduced those responses byte-for-byte: 120 identical, 0 different.
