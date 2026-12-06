# SG Gate 2.5 — Barrier-aware attachment (frozen before outcome evaluation)

Implementation: `sg_gate25/scripts/common25.py::access_pairs`, `sg_gate25/scripts/repair_sg25.py`. Taxi availability is not read by either.

**Design basis.** The rule was designed after the outcome-blind manual audit (SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv) and before any repaired supply outcome was computed. It follows the audit diagnosis: almost all true invalid links arise because Gate 2 accepted *any* walk node within T of the midpoint, so the network-closest node could lie on another carriageway, a cross street or the next segment. The rule therefore ties the access node to the candidate's own geometry. It is the simplest rule found that removes the diagnosed mechanisms; it was not compared on outcomes with any alternative.

**Access set A(c) of candidate segment c (metric frame, T = 15 m primary; 10/25 m sensitivity):**

1. *On-segment access (mode 0).* All densified walk nodes within 1 m of the candidate's own drive geometry. When the street itself is in the walk graph this places the traveller on the street; nodes at the segment's end nodes (junctions) are included. Leg = node-to-geometry distance (≤ 1 m).
2. *Sidewalk access (mode 1),* only when no on-segment node lies in the segment interior (> 1 m from both ends), i.e. the street is not in the walk graph (osmnx excludes `sidewalk=separate` ways). A walk node n within T of the segment geometry is accepted iff
   - its projection onto the segment lies ≥ 0.5 m inside both ends (no access across a junction);
   - the straight access line from the projection point to n intersects no other drive edge (no carriageway, cross street or slip road between kerb and node) and no water polygon, waterway, at-grade rail or mapped barrier (fence, wall, guard rail, retaining wall, hedge, jersey barrier);
   - n is on the same grade as the candidate (surface/bridge/underground from OSM `bridge`/`tunnel=yes`/`corridor`; a node joining two grades, e.g. a stair foot, is compatible with both; `tunnel=building_passage` is at grade);
   - the candidate is one of n's nearest drive edges.
   Leg = length of the access line (≤ T).

**Access cost of a pair (c, n).** kerb leg (above) + distance along c's geometry between the projection of n and c's midpoint. The midpoint is kept as the hailing location because the outcome (taxis within 100 m) is measured there; a traveller who reaches a long segment at one end still has to walk to the measured location.

**Origin.** The traveller starts at the origin segment's midpoint and enters the network at the rule-valid access node of the origin segment with the smallest access cost (ties: lowest node index). Origins with an empty access set are unattached.

**Walking cost.** origin access cost + network shortest path (densified walk graph, 500 m cutoff) + candidate access cost, minimised over n ∈ A(c). Eligibility: cost ≤ r. Stay option: the origin itself at cost 0, always column 0 when the origin is attached.

**Hail-feasible destinations H** (SG_GATE25_HAIL_FEASIBILITY_AUDIT.md): Gate 2 `hail_ok` and not `tunnel=yes` and `access` not in {no, private} and not on an LTA named no-pickup road (Gate 2 list `CBD_NO_PICKUP`, applied in every period). Origins on a non-H road are excluded (Gate 2 sensitivity R precedent), because staying there is not a legal hail. Sensitivity H0 drops the named-road condition.

**What is unchanged.** Candidate identity (`useg`), frozen proxy scores `A_C_*` and `S_ROAD`, the origin sample, the outcome (taxis within 100 m of the segment midpoint, 5-minute snapshots, hourly means), the 28-day primary window, radii, tolerances, permutation counts and seeds, bootstrap design.
