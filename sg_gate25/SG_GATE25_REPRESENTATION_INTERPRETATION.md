# SG Gate 2.5 — Representation interpretation

**What failed.** The Gate 2 plausibility flag was mostly right about selected links: 45/50 randomly audited flagged selected links were truly invalid, and 4/25 unflagged ones were invalid too (estimated share of truly invalid selected links 26.7%). For origin links the flag was noisy (21/38 true positives; junction corners, tunnels/bridges in 2-D and the study boundary produced false positives). The failure is a representation rule: "attach a segment to any walk node within T of its midpoint, and let the origin's shortest path choose among them". In a dense, multi-carriageway CBD this lets the network choose an entrance on a different street object. The midpoint itself contributes, but is not the main cause (SG_GATE25_MIDPOINT_VS_SEGMENT_GEOMETRY.md).

**GIScience reading.** A road segment is a 1-D object with two kerbs, a grade and neighbours; a midpoint plus a Euclidean tolerance treats it as a point with a disc of access. Where carriageways, cross streets and slip roads lie within the tolerance, the disc overlaps other objects and the network distance becomes the distance to the wrong object. This is a known class of snapping/representation error; we document it for this OSM Central Area representation and do not generalise beyond it.

**Does the supply result survive?** Yes, attenuated at short radius. Repaired primary (T = 15 m, H) net improvement vs Gate 2: 100 m 0.116 vs 0.191, 200 m 0.262 vs 0.269, 300 m 0.367 vs 0.324, 500 m 0.374 vs 0.408; 95 % CIs [0.086, 0.140], [0.215, 0.284], [0.314, 0.390], [0.330, 0.406]. On the common sample (1601 origins) the repaired minus Gate 2 net difference is -0.090 [-0.111, -0.062], -0.031 [-0.057, -0.006], 0.010 [-0.020, 0.033], -0.068 [-0.098, -0.038]: the invalid links inflated the Gate 2 effect at 100, 200 and 500 m.

**Why 100 m drops most.** Fewer valid alternatives fit within 100 m once access must be on the segment and the walk to the measured midpoint is counted (mean alternatives 5.0 vs 6.5); the stay share rises from 25.4% to 38.1%.

**Walking cost.** Repaired walking cost includes kerb legs and the walk along the segment to its midpoint. Movers' walk/Euclidean (midpoint-to-midpoint) ratio, median: 100 m 1.205, 200 m 1.230, 300 m 1.263, 500 m 1.312 (Gate 2 network distance without legs: 0.923, 1.075, 1.154, 1.216). 90th-percentile walk: 95.3 m, 191.8 m, 288.6 m, 483.1 m.

**Frontier.** Marginal net gain per 100 m: 0.146, 0.106, 0.003 (diminishing returns); mean chosen walk 41.8 m, 120.9 m, 198.7 m, 355.0 m. No common knee with NYC is imposed.

**Selected-location stability (common sample).** Same segment as Gate 2: 100 m 64.8%, 200 m 57.4%, 300 m 51.4%, 500 m 43.3%; within 50 m: 73.9%, 63.5%, 56.9%, 47.7%.

**Controls.** COMB − ROAD: [0.001, 0.046], [0.020, 0.078], [0.012, 0.074], [0.023, 0.087]; COMB − nearest major road: [-0.006, 0.076], [-0.004, 0.085], [0.035, 0.118], [0.056, 0.140]; COMB − random: [0.080, 0.128], [0.202, 0.258], [0.302, 0.363], [0.317, 0.380].

**Claim boundary.** Singapore measures available (vacant) taxi supply around the segment midpoint, not demand, waiting time, hail success or completed trips, and is not pooled with the NYC realised-pickup outcome ([#922](https://github.com/bougtoir/wip/pull/922)–[#924](https://github.com/bougtoir/wip/pull/924)).
