# NYC Gate 1 — Leakage audit

**NO TLC OUTCOME INFORMATION USED IN PRIMARY PROXY CONSTRUCTION**

The statement is checked mechanically by `nyc_gate1/scripts/leakage_check.py`, with output in `NYC_GATE1_LEAKAGE_CHECK.json`. The statement field is emitted only if all checks pass.

| Pathway | Control | Evidence |
|---|---|---|
| Feature choice / weights | All weights, transforms, kernel σ and road classes are copied from the frozen Tokyo code; nothing was chosen in NYC | `NYC_GATE1_FROZEN_PROXY_SPEC.md`; `build_segments_nyc.py` |
| Temporal profile | Frozen Tokyo hourly histogram (+3 h night shift, ×1.4 weekend nightlife); no NYC pickup timing is used | constants in `build_segments_nyc.py` |
| Stage A/B code reading TLC | Proxy and selection scripts contain no reference to trip files, counts, kernels or outcome files. The only TLC files read are the taxi-zone geometry and lookup, used to define the study area | `NYC_GATE1_LEAKAGE_CHECK.json → stage_scripts` |
| Study area | Defined by the TLC regulatory zone class (Manhattan Yellow Zone), not by pickup density | `NYC_GATE1_STUDY_AREA_DECISION.md` |
| Origins / candidate rule | Seed 42, uniform over hail-feasible segments. The 10 m densification was decided from walk-graph geometry alone (eligibility share), before outcomes | `select_nyc.py`, `selection_manifest.json` |
| Selections post hoc | Selections, permutation choices and origins are hashed in `selection_manifest.json`. `evaluate_nyc.py` refuses to run if any hash changed | `selection_unchanged` |
| Decision rule post hoc | Outcome definition and classification rule were committed (pre-registration lock) before any TLC outcome was evaluated. Amendment A1 was triggered by a synthetic, TLC-free check and committed before evaluation | commit timestamps vs `canonical → _provenance.generated_utc` |
| TLC cleaning | Rules use only TLC fields and the study polygon; no proxy score enters | `outcome_nyc.py` |
| Outcome-informed sensitivity | None in the primary run. An NYC-local temporal profile would be a labelled outcome-informed sensitivity; it was not needed for Gate 1 and was not run | — |

Residual risk: the analyst knew Manhattan's taxi geography in general terms (e.g. Midtown is busy). That knowledge did not enter any parameter, because every parameter is frozen from Tokyo.
