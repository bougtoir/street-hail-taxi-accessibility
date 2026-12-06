# NYC Gate 1.6 — Hardcode audit

- `scripts/render_docs16.py` generates every report in `nyc_gate16/` from `analysis/nyc_gate16_canonical_results.json`, the stage-C decision JSON and the reproduction-check JSON. The exception is `NYC_GATE16_PREREGISTRATION.md`, which contains rules and thresholds only.
- The CSVs are written by `scripts/evaluate_gate16.py` (sensitivity, common sample) and `scripts/supplement_gate16.py` (coverage, overlap, stability).
- Numeric literals in the renderer: [0, 0.01, 0.05, 0.8, 0.95, 1, 2, 4, 10, 12, 15, 25, 35, 50, 75, 100, 200, 300, 500]. These are radii used as keys, indices, the pre-registered 0.05 / 0.8 classification thresholds, and formatting constants. None is an analytical result.
- Analysis constants are defined once, in `common16.py`, the stage-B script and the stage-D script. They are recorded in the selection manifest and the registry provenance. The constants are: seed 42, 2,000 origins, radii, tolerances, 500 m cutoff, 10 m spacing, 500 permutations, 5,000 bootstrap replicates and 75 m/min walking speed.
