# NYC Gate 1.5 — Score interpolation audit

- Densification nodes are walk-graph nodes only. They carry no score and are never candidates.
- Candidates are frozen Gate 1 hail_ok drive segments (`segments_nyc.parquet`, SHA-256 checked against the Gate 1 manifest in `select_gate15.py`). Each keeps its own frozen COMB score.
- A new node can change only (i) which segments a pedestrian can attach to and (ii) the walk distance to them.
- Stay option score equals the origin's own frozen score in every representation: True.
- No score is interpolated, averaged or reassigned.
