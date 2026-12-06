# SG Gate 2 — Hardcode / canonical registry audit

- All reported numbers are formatted from `analysis/sg_gate2_canonical_results.json` (created 2026-12-05T05:21:56+00:00) and the hashed selection manifest by `render_docs_sg.py`.
- Decimal literals with ≥ 3 digits in the renderer outside comments: 0.
- Fixed constants (pre-registered, `common_sg.py` / `evaluate_sg.py`): radii [100, 200, 300, 500], buffers [50, 100, 200], tolerances [10, 15, 25], primary T 15 m, B 2000, completeness ≥ 9 / 12, heavy rain 20 mm, pre-registration SHA `fdb9aa8070d712c0cda66c4259f4a09462f8a93a`.
- The decision is computed in `evaluate_sg.py` from the pre-registered rule, not typed.
