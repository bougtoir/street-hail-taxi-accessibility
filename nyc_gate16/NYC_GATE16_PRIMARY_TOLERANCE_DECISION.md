# NYC Gate 1.6 — Primary tolerance decision (rule T2, outcome-blind)

| T (m) | origin attach | candidate coverage | implausible links | implausible selected | Jaccard vs 10 m at 200 m | reasonable (T1) | primary-eligible (T2) |
|---|---|---|---|---|---|---|---|
| 5 | 0.998 | 0.997 | 0.4% | 0.6% | 0.961 | no | no |
| 10 | 1.000 | 1.000 | 1.4% | 1.7% | — | yes | yes |
| 15 | 1.000 | 1.000 | 4.2% | 3.7% | 0.965 | yes | yes |
| 25 | 1.000 | 1.000 | 10.9% | 11.2% | 0.893 | yes | no |
| 35 | 1.000 | 1.000 | 15.1% | 15.4% | 0.806 | yes | no |
| 50 | 1.000 | 1.000 | 34.5% | 38.0% | 0.679 | yes | no |
| 75 | 1.000 | 1.000 | 51.8% | 55.1% | 0.543 | no | no |

**Decision: primary tolerance = 15 m.** 25 m retained: no.

**Criteria**
1. **Geometric plausibility:** 25 m fails the pre-registered 5% implausible-link threshold. 15 m passes.
2. **Attachment completeness:** origins and candidates are completely attached from 10 m upwards. The coverage gain beyond 15 m is nil.
3. **Historical data quality:** 15 m is about half an avenue right-of-way. That is the expected kerb-to-centre-line offset, and it is well above float32 rounding.
4. **Candidate-representation stability:** 15 m is close to 10 m (Jaccard in the table) and to 25 m (Jaccard 0.926 at 200 m).

**Independence from outcome performance**
- Rule T2 reads only stage-B metrics. It was committed with the hashed selections before evaluation.
- At 100 m the chosen 15 m gives a *lower* net improvement (0.176) than the frozen 25 m (0.213).
- 25 m reproduces the Gate 1.5 primary exactly (audit). It is reported as the continuity sensitivity.
