# SG Gate 2 — Taxi regime audit (official LTA sources)

Archived sources (`data/raw/sg_gate2/docs/`, SHA-256 in `SG_GATE2_SOURCE_LEDGER.csv`):
`lta_getting_a_ride.html` (LTA "Getting a ride"), `lta_cbd_taxi_stands_bus_lane_map.pdf` (LTA "Travelling by taxi in the CBD", map updated January 2013, still linked from the current page), `lta_datamall_api_user_guide.pdf`, `lta_datamall_dynamic.html`, `onemotoring_driving_rules.html`, `onemotoring_motorist_brochure.pdf`.

| Item | Official wording / fact | Use in this gate |
|---|---|---|
| Street hail legality | "If you are outside the Central Business District (CBD), you may hail a taxi along the road or at a designated taxi stand or taxi stop." | street hail is legal outside the CBD |
| CBD | "Within the CBD, taxis must adhere to the bus lane scheme." From 1 January 2013 taxis may pick up/drop off along CBD roads except bus-lane roads in operating hours and specific named roads (CBD map PDF). | part of the Central Area has restricted pickup |
| Bus lanes | "Taxis are not allowed to pick-up or drop-off passengers on roads with bus lanes during bus lane operation hours." | not modelled at lane level (no lane-hour data in OSM); covered by sensitivity R and hostile review |
| Bus stops | no stopping "Within 9 metres of a bus stop." | below network resolution; not modelled |
| Named roads | CBD map lists 33 roads with no pickup/drop-off 07:30–20:00 except Sundays/PH, and 8 roads with no pickup/drop-off 07:30–09:30 and 17:00–20:00 on weekdays (e.g. full-day: Anson Rd, Shenton Way, Robinson Rd, Raffles Quay, Orchard Rd sections; peak: Cecil St, Cross St, Selegie Rd); also Finlayson Green, High Street, Orchard Link, Esplanade Drive on the current page | sensitivity R removes all listed names (whole road) in every period |
| Safe pickup points | designated taxi stands, taxi stops, building driveways (CBD map lists them by code) | not used as features (would be a new proxy input) |
| E-hail | phone/app bookings exist (Common Taxi Number, company hotlines in the CBD map) | available taxis can be taken by app; availability ≠ hail opportunity |
| Available-taxi definition | DataMall: taxis "available for hire. Does not include 'Hired' or 'Busy' Taxis." | outcome = vacant hireable taxis per operator status |
| "Roof light on" | not stated in the archived official definitions | not claimed |
| Exclusions | the feed has no vehicle ID, operator, or status beyond availability; positions only | no vehicle tracking; see autocorrelation audit |

Interpretation: the Central Area combines (i) legal street hail on most roads and (ii) a CBD core with time-restricted pickup on named roads. The primary analysis keeps the frozen Tokyo hail rule; sensitivity R tests the official named-road restriction.
