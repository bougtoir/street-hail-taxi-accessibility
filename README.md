# Search-space effects and external validation in street-hail relocation

Reproducibility materials for the article "Search-space effects and external validation in street-hail relocation: evidence from Tokyo, New York City and Singapore" (Onishi Tatsuki, Shiga University; ORCID 0000-0001-7261-9062).

The article asks when a spatial selector's gain represents useful information and when it only reflects searching more reachable candidates. Tokyo provides the constructed score, the search-space expectation k/(k+1) and permutation nulls; New York City tests the frozen selector against realized yellow-taxi pickups; Singapore tests it against vacant-taxi supply, with barrier-aware pedestrian access. Every number in the article is generated from one canonical registry.

## Contents

| Path | What it is |
|---|---|
| `analysis/manuscript_reconstruction_canonical_results.json` | canonical registry for the article (all numbers in text, tables and figures) |
| `reconstruction/scripts/` | registry builder, manuscript builder, figure script, semantic code audit |
| `jtg/src/`, `jtg/lit/`, `jtg/scripts/` | article sources, reference metadata, build, QC and packaging scripts |
| `jtg/build/` | built article (docx/pdf/plain text), figures (600 dpi), editable tables |
| `jtg/qc/`, `jtg/audits/` | machine-readable QC results and audit reports |
| `analysis/*.py`, `tables/`, `data/processed/`, `cache/` | Tokyo pipeline, result tables, derived arrays and archived OSM responses |
| `nyc_gate1/`, `nyc_gate15/`, `nyc_gate16/` | NYC external validation, candidate-set validity and connection-tolerance sensitivity |
| `sg_gate2/`, `sg_gate25/` | Singapore supply-side validation and repaired pedestrian-access geometry |
| `human_audit/` | preregistered blinded human geometry audit (app, cases, responses, comparison) |
| `city_selection/` | city-selection and comparability gate |
| `*_LEDGER.csv`, `data/raw/*/LEDGER.jsonl` | acquisition ledgers (source, version, retrieval time, SHA-256) |
| `LICENSE` | licences (code MIT; derived data CC BY 4.0; third-party terms) |

## Rebuild the article from the registry (minutes)

Python 3.10 with `requirements.txt` plus `python-docx`, `python-pptx` and `Pillow`; LibreOffice (`soffice`) for PDF export.

    PY=python3 bash jtg/scripts/build_jtg.sh
    python3 jtg/scripts/qc_jtg.py
    SEM_SRC_DIR=jtg/src SEM_OUT=jtg/qc/jtg_semantic_checks.json python3 reconstruction/scripts/semantic_checks.py

`jtg/scripts/public_export_clean_clone.sh` repeats this in an empty clone and compares text, value trace, figures and registry with the archived build.

## Re-running the city analyses

Each gate directory has a `scripts/` folder and a handoff file listing the commands. Raw third-party inputs (OpenStreetMap, NYC TLC trip records, Singapore taxi-availability snapshots, MLIT National Land Numerical Information) are not redistributed in full; the acquisition ledgers give their URLs, versions, retrieval times and checksums. A re-acquired OpenStreetMap or API snapshot can differ from the archived one, so such a run is a re-acquisition, not a byte-exact reproduction.

## Earlier versions

Files prefixed `CEUS_`, `IJGIS_`, `TGIS_` and the scripts `analysis/build_manuscript_*.py` belong to earlier, Tokyo-only versions of this work and are kept for provenance. They are not needed to reproduce the current article.
