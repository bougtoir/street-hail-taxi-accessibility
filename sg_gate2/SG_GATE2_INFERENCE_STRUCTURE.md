# SG Gate 2 — Inference structure

Dependence: (i) the same origin appears in 10 periods and 4 radii; (ii) the same day supplies 5 hours; (iii) 12 snapshots per hour are autocorrelated (30-s feed, same vehicles); (iv) the same vehicle appears in many snapshots (no ID).

Primary method: **crossed two-stage (day × origin) bootstrap**, specified in full in SG_GATE2_BOOTSTRAP_SPECIFICATION.md (B = 2,000, seed 20261130, days within stratum, origins with all their periods, percentile 95 % CI).

Why: days are the independent replication unit of supply (vehicles and conditions persist within a day); origins are the unit of the decision. Origin × minute is never treated as independent. Snapshots only reduce measurement noise inside a day-hour.

Permutation nulls are compared on the observed surface (a selection-side null), with p = (1 + #{null ≥ observed}) / 501.
