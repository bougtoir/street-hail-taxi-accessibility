# NYC Gate 1.5 — Semantic code audit (automated checks in `scripts/audit_gate15.py`; values from the registry)

| check | result |
|---|---|
| stay option always exists (every origin-period-radius, every representation) | True |
| stay score equals origin score | True |
| stay ⇒ ΔY = 0 (P_zero ≥ stay share) | True |
| no forced move: min proxy gain of the stay-inclusive choice | 0.0 |
| stay chosen whenever no alternative scores higher | True |
| chosen walk distance ≤ r | True |
| network distances (independent shortest paths) | literal max err 0.0 m; 10 m max err 0.0 m |
| densification leaves road eligibility unchanged (all chosen hail_ok) | True |
| permutation choices lie in the identical decision set | True |
| random selector: exact expectation over the identical set (code: `evaluate_gate15.py`) | by construction |
| nearest-major-road choice lies in the identical set and is major | True |
| outcome never enters selector code (AST scan of stage-B scripts) | True |
| Gate 1 selections reproduced exactly by the no-stay arm (10 m and literal) | verified during development (identical COMB choices) |
| all automated checks pass | True |

- Stays can also include ΔY = 0 relocations to the twin direction of the same undirected segment, because Y is defined per undirected segment.
- The zero-change fraction (P_zero) therefore exceeds the stay share.
