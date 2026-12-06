# NYC Gate 1 — Analytical search-space null

If the origin and its k candidates were exchangeable with respect to the selector's score, the origin would be the maximum with probability 1/(k+1), so a selector would 'improve' its own score with prevalence k/(k+1) whatever it measures. This is a reference for **proxy self-improvement** only. It is not a test of the external outcome, and k_eff = p/(1−p) is reported as a descriptive transform, not a validated estimator.

| r (m) | mean k | median k | k/(k+1) | proxy self-improve (COMB) | permuted-score self-improve | k_eff (descriptive) | external P[ΔY>0] | external P[ΔY<0] | random candidate P[ΔY>0] / P[ΔY<0] | permutation net improvement (global / band) | observed net improvement |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 | 6.06 | 6 | 0.748 | 0.781 | 0.748 | 3.57 | 0.488 | 0.272 | 0.337 / 0.331 | 0.006 / 0.007 | 0.215 [0.187, 0.243] |
| 200 | 18.46 | 17 | 0.930 | 0.966 | 0.930 | 28.37 | 0.638 | 0.309 | 0.449 / 0.432 | 0.018 / 0.017 | 0.328 [0.297, 0.359] |
| 300 | 39.18 | 39 | 0.968 | 0.987 | 0.969 | 78.37 | 0.677 | 0.295 | 0.469 / 0.460 | 0.011 / 0.009 | 0.382 [0.352, 0.413] |
| 500 | 98.85 | 96 | 0.988 | 0.994 | 0.988 | 161.60 | 0.713 | 0.274 | 0.480 / 0.477 | 0.008 / 0.007 | 0.439 [0.410, 0.469] |

Reading: proxy self-improvement tracks k/(k+1) closely, as in Tokyo, so the score gain is mostly search-space gain. The external outcome behaves differently. Outcome-blind selection (random candidates, permuted scores) produces almost as many deteriorations as improvements, so on the observed surface the search space by itself buys essentially no net improvement in Y. The net improvement of the frozen selector is therefore the part of the external effect that the search space does not explain.
Spatial structure: 8-NN Moran's I of Y 0.270–0.434; of the COMB score 0.398–0.534. Neighbouring candidates are correlated, so exchangeability is violated. That is why the permutation and random-candidate benchmarks, not k/(k+1), are used for inference.
