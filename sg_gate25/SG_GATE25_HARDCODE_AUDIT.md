# SG Gate 2.5 — Hard-code audit

Result-bearing files generated from `analysis/sg_gate25_canonical_results.json` (render_sg25.py / render_docs_sg25.py):

- SG_GATE25_REPAIRED_CANDIDATE_SET_SUMMARY.csv
- SG_GATE25_REPAIRED_EXTERNAL_VALIDATION.csv
- SG_GATE25_COMMON_SAMPLE_RESULTS.csv
- SG_GATE25_SELECTED_LOCATION_STABILITY.csv
- SG_GATE25_FAILURE_SUBSET_ANALYSIS.csv
- SG_GATE25_REPAIRED_TOLERANCE_SENSITIVITY.csv
- SG_GATE25_MIDPOINT_VS_SEGMENT_GEOMETRY.md
- SG_GATE25_SCORE_IDENTITY_AUDIT.md
- SG_GATE25_HAIL_FEASIBILITY_AUDIT.md
- SG_GATE25_REPRESENTATION_INTERPRETATION.md
- SG_GATE25_SEMANTIC_CODE_AUDIT.md
- SG_GATE25_HARDCODE_AUDIT.md
- SG_GATE25_REPRODUCTION_AUDIT.md
- HOSTILE_REVIEW_SG_GATE25.md
- SG_GATE25_FINAL_HANDOFF.txt

Stage outputs written directly by their scripts: SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv and SG_GATE25_FAILURE_MODE_SUMMARY.csv (audit_summary_sg25.py), SG_GATE25_PEDESTRIAN_FEASIBILITY.csv (pedestrian_sg25.py).

Static method files were scanned for any 3-decimal evaluation value from the registry:

| file | matching values |
|---|---|
| SG_GATE25_PREREGISTRATION.md | none |
| SG_GATE25_ATTACHMENT_PIPELINE_RECONSTRUCTION.md | none |
| SG_GATE25_IMPLAUSIBILITY_TAXONOMY.md | none |
| SG_GATE25_BARRIER_AWARE_METHOD.md | none |

Manual input: `sg_gate25/audit/manual_labels_t15.csv` (labels) and `sg_gate25/audit/hostile_review_classes.json` (hostile-review classes) are the only hand-entered files; every derived rate is computed from them.
