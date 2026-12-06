# Manuscript reconstruction — plan

Scope: full scientific reconstruction of the street-hail-taxi manuscript around the distinction between search-space-generated self-improvement and independent outcome validation. No journal selection, cover letter, journal-specific formatting or submission ZIP in this step.

## Evidence roles
| City | Role | Outcome | Canonical source |
|---|---|---|---|
| Tokyo | search-space / internal-structure case | none (constructed proxy only) | `analysis/canonical_results.json`, `tables/permutation_null.json`, `reconstruction/data/tokyo_kcount.json` |
| NYC | realized-pickup external validation | 2016 TLC yellow-taxi pickup intensity | `analysis/nyc_gate1_canonical_results.json`, `nyc_gate15_…`, `nyc_gate16_…` (primary T = 15 m, 10 m densification, stay option) |
| Singapore | vacant-supply external validation | LTA/data.gov.sg available-taxi positions, Nov 2026 | `analysis/sg_gate2_canonical_results.json`, `sg_gate25_…` (primary = Gate 2.5 repaired, T = 15 m, hail set H) |

## Steps
1. Tokyo candidate counts k per origin (outcome-free rebuild from `cache/`; checked against all stored Tokyo selections) — `reconstruction/scripts/tokyo_kcount.py`.
2. Manuscript registry `analysis/manuscript_reconstruction_canonical_results.json` built by `reconstruction/scripts/build_registry.py`, which reads the frozen gate registries (with SHA-256 of each source) and copies values without recomputation.
3. Citation ecology: retain verified references that support claims; add new references found by literature search; verify every DOI against Crossref (raw responses saved under `data/raw/crossref_reconstruction/`).
4. Figures (white background, English labels) from the registry: evidence hierarchy, study architecture, Tokyo self-improvement vs theory/permutation null, NYC and Singapore external validation, distance frontier, null/heuristic contrasts, representation robustness.
5. Manuscript builder (python-docx, OMML equations, Times New Roman 12 pt, captions 10 pt, figures/tables inline after first citation); PDF via LibreOffice; plain-text export.
6. Audits: title, citation ecology, canonical provenance, semantic code audit, hostile review, 25-item QC, hardcode audit, clean-clone reproduction.
7. One reconstruction decision (GO / PARTIAL GO / NO-GO) and the final handoff.
