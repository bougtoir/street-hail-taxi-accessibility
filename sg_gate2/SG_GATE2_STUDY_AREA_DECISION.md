# SG Gate 2 — Study area decision

Decision (before outcome analysis): **URA Master Plan 2019 Central Area** — the 11 planning areas with `CA_IND = Y` (Downtown Core, Marina East, Marina South, Museum, Newton, Orchard, Outram, River Valley, Rochor, Singapore River, Straits View); 18.9 km², 50 subzones.

| Criterion | Entire island | Central Area (chosen) | Ad-hoc urban core |
|---|---|---|---|
| Street-hail relevance | low in industrial/expressway/water areas | highest taxi use; includes CBD rules | depends on drawing |
| Taxi-density support | sparse in many areas → zero-inflated outcome | dense | dense |
| Comparability to Tokyo wards / Manhattan | not comparable (728 km², mixed land use) | dense CBD + mixed core, 19 km² vs Manhattan 59 km² | — |
| Network completeness (OSM) | good but large | good | good |
| Pedestrian relocation | many origins far from hail roads | walkable grid | walkable |
| Researcher degrees of freedom | none | none (official government boundary) | high |

The Central Area is the government-defined urban core, so it involves no tuning. The boundary was fixed before any surface was computed. It contains the CBD, where pickup is restricted on named roads; that is handled by sensitivity R, not by moving the boundary.
