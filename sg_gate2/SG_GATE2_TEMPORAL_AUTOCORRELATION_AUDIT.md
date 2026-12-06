# SG Gate 2 — Temporal autocorrelation audit

- Mean correlation of 100 m segment counts between snapshots of the same block, by lag (min): 5: 0.487, 10: 0.438, 15: 0.411, 20: 0.394, 25: 0.378, 30: 0.369, 35: 0.361, 40: 0.352, 45: 0.342, 50: 0.335, 55: 0.322.
- Mean correlation between complete blocks of the same period on different days: 0.703.
- Mean within-block snapshot variance 1.443 vs between-day block variance 0.482 (per segment).
- Net-improvement SE, crossed bootstrap vs a naive origin × period binomial SE: 100 m: 0.0148 vs 0.0060 (design effect 6.2), 200 m: 0.0163 vs 0.0066 (design effect 6.2), 300 m: 0.0166 vs 0.0066 (design effect 6.3), 500 m: 0.0161 vs 0.0065 (design effect 6.2).

Percentile CIs sit below the point estimates (point at or near the upper bound): a bootstrap surface averages fewer distinct days, so it is noisier, and the sign-based net improvement shrinks under noise. The pre-registered percentile CI is therefore conservative for a positive claim; it was not replaced.

The snapshots of one block are strongly dependent and the same vehicles recur (no persistent ID), so they are averaged and never resampled. Days and origins are the resampling units.
