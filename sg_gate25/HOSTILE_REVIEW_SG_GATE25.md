# Hostile review — SG Gate 2.5

Classification: FATAL / MAJOR / MANAGEABLE / RESOLVED (classes in `sg_gate25/audit/hostile_review_classes.json`).

| # | Attack | Class | Response |
|---|---|---|---|
| 01 | positive result caused by invalid attachment | RESOLVED | Repaired sets exclude 121/122 audited invalid links; the repaired net improvement stays positive at every radius (0.116 [0.086, 0.140]; 0.262 [0.215, 0.284]; 0.367 [0.314, 0.390]; 0.374 [0.330, 0.406]). |
| 02 | repair introduced post hoc to rescue result | MANAGEABLE | The analyst knew the Gate 2 result. The repair was designed from the outcome-blind audit and frozen in commit `55905b918` before evaluation; it lowers rather than raises the effect on the common sample at 100/200/500 m. Residual risk: design choices (1 m on-segment tolerance, along-segment cost, H) were not compared on outcomes, but were also not independently pre-specified by a third party. |
| 03 | repair changes candidate identity | RESOLVED | Segment table hash unchanged; candidates are the same rows; see SG_GATE25_SCORE_IDENTITY_AUDIT.md. |
| 04 | repair changes proxy score | RESOLVED | Scores are read from the frozen arrays; none recomputed. |
| 05 | incomplete pedestrian graph | MANAGEABLE | OSM walk graph omits `sidewalk=separate` streets and untagged crossings; the repair uses separately mapped sidewalks only when the street is absent. 73 H origins have no valid access and are excluded; unmapped crossings would lengthen, not shorten, network distances. |
| 06 | unreliable bridge tunnel metadata | MANAGEABLE | OSM `layer` is absent from the graphs; grade is inferred from `bridge`/`tunnel`/`corridor`. 300 of 5863 selected routes change grade (stairs/overpasses), which is legal walking. |
| 07 | incomplete taxi legality | MANAGEABLE | Tunnels, access=no/private and named CBD roads are excluded; stopping restrictions (double yellow lines, bus-lane hours, taxi-stand-only spots) are not in the data; H0 sensitivity reported. |
| 08 | subjective manual audit | MAJOR | Single AI rater, OSM-only panels, no imagery, no inter-rater agreement; PPV estimates carry Wilson CIs (selected [0.786, 0.957]). The repaired rule itself is deterministic and does not use the labels; the labels were used to design and check it. A human or multi-rater re-audit is the remaining fix. |
| 09 | arbitrary 15m tolerance | RESOLVED | After repair T only governs sidewalk access; T = 10/25 m are STABLE/STABLE. |
| 10 | candidate loss changes population | MANAGEABLE | Attached origins 1930 → 1620 (mostly CBD named-road origins); common-sample and H0 analyses agree in sign and CI. |
| 11 | common sample disagreement | MANAGEABLE | Both representations positive on the common sample (CI > 0 at every radius); repaired − Gate 2 net: -0.090, -0.031, 0.010, -0.068. |
| 12 | supply advantage disappears | RESOLVED | It does not: CI > 0 at all radii, permutation p ≤ 0.002, random inferior. |
| 13 | ROAD only explains everything | MANAGEABLE | COMB − ROAD CIs [0.001, 0.046], [0.020, 0.078], [0.012, 0.074], [0.023, 0.087]; positive but small. COMB − nearest major includes 0 at 100 m, 200 m. |
| 14 | selected locations unstable | MANAGEABLE | Same segment as Gate 2 in 64.8%, 57.4%, 51.4%, 43.3% of common-sample selections; expected because eligibility changed, and the supply result is stable despite it. |
| 15 | network walking removes short radius advantage | MANAGEABLE | 100 m net falls to 0.116 [0.086, 0.140] with mean walk 41.8 m; attenuated, not removed. |
| 16 | singapore too different from nyc tokyo | MANAGEABLE | Singapore is a supply-side complementary check, not a replication; outcomes are not pooled. |
| 17 | repaired system too complex to generalise | MANAGEABLE | Four geometric tests on OSM tags available world-wide; no city-specific constants except the LTA road list. |
| 18 | geometry repair is only implementation cleanup | MANAGEABLE | The failure is a representation choice (point + tolerance for a 1-D multi-carriageway object) with measurable effect size on the common sample; reported as such, without generalising beyond this city. |

FATAL issues: 0. MAJOR issues: 1.
