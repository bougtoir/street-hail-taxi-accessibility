# SG Gate 2.5 — Midpoint versus same-segment geometry

Test: for every Gate 2 link, replace the candidate midpoint by the nearest point on the **same** segment geometry to the attached node, keep the node, segment and score, and recompute the crossing flags (`seg_*` columns of `data/processed/sg_gate25/links_*_t*.parquet`). No higher-scoring or different road is chosen.

| T | link type | Gate 2 flag | midpoint line crosses a street | same-segment line crosses a street | node's nearest street non-adjacent | candidate street in walk graph |
|---|---|---:|---:|---:|---:|---:|
| 10 m | origin | 1.2% | 0.8% | 0.5% | 0.3% | 79.8% |
| 10 m | entry | 10.3% | 8.0% | 4.7% | 3.9% | 81.7% |
| 10 m | selected | 7.6% | 5.6% | 4.8% | 4.0% | 64.7% |
| 15 m | origin | 2.0% | 1.4% | 0.9% | 0.6% | 75.9% |
| 15 m | entry | 20.3% | 17.2% | 8.1% | 7.4% | 77.6% |
| 15 m | selected | 14.4% | 10.9% | 5.9% | 6.5% | 59.6% |
| 25 m | origin | 2.5% | 1.9% | 1.2% | 0.7% | 75.1% |
| 25 m | entry | 34.7% | 31.1% | 17.6% | 16.0% | 76.6% |
| 25 m | selected | 32.4% | 27.9% | 16.7% | 16.1% | 57.6% |

Selected links at T = 15 m by road context (multiplicity-weighted; first matching context):

| context | unique links | Gate 2 flag | midpoint line crosses | segment line crosses | candidate street in walk graph |
|---|---:|---:|---:|---:|---:|
| complex junction (>= 2 crossings) | 8 | 100.0% | 100.0% | 29.6% | 100.0% |
| dual carriageway / divided | 93 | 100.0% | 100.0% | 81.6% | 70.1% |
| elevated/underground segment | 8 | 4.7% | 0.0% | 0.0% | 51.4% |
| long segment (>= 100 m) | 394 | 4.8% | 0.0% | 0.0% | 55.5% |
| other | 874 | 12.9% | 9.9% | 3.3% | 61.0% |
| ramp/slip link | 1 | 0.0% | 0.0% | 0.0% | 100.0% |

Manual audit (random flagged strata): projection onto the segment alone clears the flags for 18/45 truly invalid selected links and 10/22 truly invalid entry links. In 33/45 truly invalid selected links the candidate street itself was in the walk graph, i.e. the failure was the choice of a node on another object, not the midpoint.

**Finding.** Midpoint representation explains part of the straight-line crossings (projection roughly halves the crossing rate of selected links) but not the main failure. The dominant mechanism is the Gate 2 rule that any walk node within T of the midpoint may serve as the candidate's entrance; the network-nearest such node is often on an opposite carriageway, a cross street or the next segment. The repair therefore changes the access rule (SG_GATE25_BARRIER_AWARE_METHOD.md), not only the reference point.
