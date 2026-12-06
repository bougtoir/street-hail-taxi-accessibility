# NYC Gate 1.5 — Primary implementation decision (rule R2, outcome-blind, committed before evaluation)

- Reasonable under R1: 5 m, 10 m, 20 m, 25 m, 50 m. Not reasonable: literal.
- Qualifying under R2 (Jaccard and same-choice ≥ 0.90 vs 5 m at every radius): 5 m, 10 m, 20 m.
- **Primary: J_r(o) = {o} ∪ C_r(o) on the 10 m densified walk graph** (the Gate 1 canonical spacing, which qualifies).

| representation | 100 m Jaccard / same choice vs 5 m | 200 m Jaccard / same choice vs 5 m | 300 m Jaccard / same choice vs 5 m | 500 m Jaccard / same choice vs 5 m |
|---|---|---|---|---|
| literal | 0.372 / 0.298 | 0.239 / 0.170 | 0.216 / 0.149 | 0.206 / 0.112 |
| 5 m | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| 10 m | 0.970 / 0.967 | 0.971 / 0.957 | 0.981 / 0.965 | 0.986 / 0.953 |
| 20 m | 0.924 / 0.917 | 0.940 / 0.912 | 0.958 / 0.911 | 0.971 / 0.914 |
| 25 m | 0.903 / 0.899 | 0.936 / 0.905 | 0.955 / 0.919 | 0.970 / 0.901 |
| 50 m | 0.824 / 0.814 | 0.868 / 0.807 | 0.891 / 0.778 | 0.931 / 0.821 |

The choice was made from representation accuracy alone. No outcome value enters `decide_primary_gate15.py`.
