# NYC Gate 1.5 — Search-space null with the stay option (primary 10 m)

k/(k+1) is a self-optimization property of exchangeable proxy scores. It is not a null for external TLC improvement.

| radius | A P(proxy relocates) | C k/(k+1) | proxy self-improvement | B P(TLC improves) | random selector P(improve) | permuted selector net (mean) |
|---|---|---|---|---|---|---|
| 100 m | 0.781 | 0.748 | 0.781 | 0.484 | 0.337 | 0.006 |
| 200 m | 0.966 | 0.930 | 0.966 | 0.636 | 0.449 | 0.018 |
| 300 m | 0.987 | 0.968 | 0.987 | 0.676 | 0.469 | 0.011 |
| 500 m | 0.994 | 0.988 | 0.994 | 0.712 | 0.480 | 0.008 |

**Candidate-count stratification** (primary, per radius: P[ΔY>0] of the proxy vs the random selector by quartile of k; slope of ΔY on log(k+1))

| radius | Q1 | Q2 | Q3 | Q4 | slope |
|---|---|---|---|---|---|
| 100 m | 0.196 vs 0.143 (k≈1) | 0.575 vs 0.396 (k≈4) | 0.583 vs 0.397 (k≈7) | 0.543 vs 0.384 (k≈12) | 0.158 |
| 200 m | 0.716 vs 0.520 (k≈7) | 0.553 vs 0.391 (k≈14) | 0.627 vs 0.448 (k≈20) | 0.650 vs 0.435 (k≈31) | -1.124 |
| 300 m | 0.687 vs 0.513 (k≈18) | 0.672 vs 0.475 (k≈32) | 0.645 vs 0.442 (k≈44) | 0.701 vs 0.449 (k≈61) | -0.439 |
| 500 m | 0.712 vs 0.527 (k≈54) | 0.689 vs 0.477 (k≈80) | 0.720 vs 0.471 (k≈109) | 0.727 vs 0.449 (k≈150) | 0.062 |

- Selectors that ignore the proxy (random, permuted) gain essentially nothing on the same decision sets.
- The proxy beats the random selector in every k quartile at every radius: True. External improvement does not rise systematically with k (slopes of mixed sign); only the smallest-k quartile at 100 m is low, because staying dominates there. Larger candidate sets alone do not produce the effect.
