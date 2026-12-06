# SG Gate 2.5 — Implausibility taxonomy and manual-audit rubric

Fixed before any Gate 2.5 outcome computation. A link is the pair (drive segment, walk node) that Gate 2 used to connect a segment to the pedestrian network. A link is **truly invalid** if a pedestrian standing at the attached walk node is not standing at (the kerb of) the linked segment, i.e. reaching the segment from the node requires an action the network does not represent.

| Code | Category | Definition | Valid? |
|---|---|---|---|
| CROSS_CARRIAGEWAY | opposite carriageway | node on, or beyond, another carriageway of the same or a parallel road (dual carriageway, slip road, frontage road) | invalid |
| CROSS_STREET | cross-street | the link crosses another street (typically at a junction) to reach a footway or road on the far side | invalid |
| WRONG_STREET | non-adjacent street | node is on a different street than the candidate, without a carriageway in between (cross street beyond the junction, side road, service road, parallel pedestrian mall behind a building frontage) | invalid |
| ADJACENT_SEGMENT_SHORTCUT | next segment | candidate street is itself walkable but the chosen node is on the same street past the next junction (the traveller hails at the neighbouring segment) | invalid |
| CROSS_BARRIER | cross-barrier | link crosses a mapped barrier (fence, wall, guard rail), water, or at-grade rail | invalid |
| GRADE_SEPARATED | grade-separated | candidate and node on different grades (bridge/viaduct vs at-grade, or underground) | invalid |
| INDOOR_NODE | non-street pedestrian link | node on an indoor/through-building footway | invalid |
| NONPED_LINK | non-pedestrian link | node on a carriageway that is not a pedestrian facility (e.g. trunk inside a large junction) | invalid |
| non-hail-feasible road | taxi-hail infeasible | handled separately (SG_GATE25_HAIL_FEASIBILITY_AUDIT.md); not a geometric category | — |
| excessive offset | excessive offset | by construction every Gate 2 link is ≤ T; offset alone is never sufficient for invalidity | — |
| OK | valid | node on the candidate street or on its adjacent footway | valid |
| SEPARATE_SIDEWALK | valid (false positive) | candidate street not in the walk graph; node on its separately mapped sidewalk | valid |
| JUNCTION_CORNER | valid (false positive) | node at, or within a few metres of, the candidate's own junction | valid |
| MIDPOINT_ONLY | valid (false positive) | node at the candidate's own end; only the midpoint line crosses something | valid |
| GRADE_2D_ARTEFACT | valid (false positive) | flagged crossing is an overhead bridge or a tunnel below (2-D crossing, no conflict) | valid |
| BOUNDARY_ONLY | valid (false positive) | only the leaves-study-area flag fired | valid |
| CLASSIFIER_ARTEFACT | valid (false positive) | other classifier artefacts (curved geometry, area-closed barrier ways) | valid |

Audit procedure: 188 links, T = 15 m, drawn by `sg_gate25/scripts/audit_sample_sg25.py` (seed 20261205) from geometry only: all 38 Gate-2-flagged origin links (fewer than 50 exist), 50 random flagged selected links, 25 selected links with the largest leg, 25 with the largest barrier score, 25 random unflagged selected links (false-negative control), 25 random flagged candidate-entry links. Each link was rendered on a 50 m OSM panel (`sg_gate25/audit_panels/`) and labelled once with category, validity and confidence (high/medium/low). The rater is the AI agent that wrote the code (single rater, no inter-rater reliability, OSM-only context without imagery); this limitation is carried into the hostile review.
