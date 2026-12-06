# NYC Gate 1.6 — Tolerance pre-specification and geometric rationale

The tolerance set, the T1/T2 rules, the invariance criteria and the gate rules were committed in `NYC_GATE16_PREREGISTRATION.md` ("Gate 1.6 pre-registration lock"), together with the hashed outcome-blind selections and before any TLC evaluation. This document gives the geometric rationale. It adds no rule.

**Tolerances**
- Reasonable range: [10, 15, 25, 35, 50] m.
- Boundary sensitivities: [5, 75] m.

| T | Geometric meaning in Manhattan (Commissioners' Plan: streets ≈ 60 ft ≈ 18 m and avenues ≈ 100 ft ≈ 30 m right-of-way; short blocks ≈ 200 ft ≈ 61 m) |
|---|---|
| 5 m | Below OSM centre-line placement uncertainty for most streets; tests strict snapping |
| 10 m | About half a street right-of-way: a kerb-side pedestrian reaches the centre line of their own street |
| 15 m | About half an avenue right-of-way: the same for avenues and two-way wide streets |
| 25 m | Exceeds a full street width; a link can reach the far side of a cross street at intersections (frozen Gate 1.5 value) |
| 35 m | Exceeds an avenue width; links can cross divided carriageways |
| 50 m | Approaches a short block; links can reach a parallel street or the far side of an intersection |
| 75 m | Exceeds a short block (implausible upper bound) |

**Data quality**
- TLC coordinates are stored at float32 precision (step ≤ 0.6 m).
- TLC documents the field as the location "where the meter was engaged" and gives no accuracy figure (see the positional uncertainty audit).
- OSM geometry is a centre-line representation (2016-06-15 snapshot).
