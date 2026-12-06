# New York City deep dive

Role: C external validation (realised pickups), with B contrast and E destination alignment. It is not a strict replication.

Data architecture (verified 2026-12-04 UTC)
- Proxy inputs: OSM drive/walk graphs and POIs, the same objects as Tokyo. Stations: OSM `railway=station` (the official MTA list was not audited). Taxi stands: TLC "Taxi and FHV Relief Stands" (Socrata `vqu8-xef9`).
- Outcome layer: TLC Yellow Taxi Trip Records. The 2009-2015 files carry pickup and drop-off GPS points (`pickup_longitude`/`pickup_latitude`; 2015 sample in nyc/yellow_2015_sample5.json). The 2016 Socrata file carries both lat/lon and zone-ID columns. From 2017, only the 263 taxi zones remain (`pulocationid`). Timestamps to the second.
- Regime: per the TLC user guide, yellow taxis are the only vehicles allowed to answer street hails in all five boroughs. Green taxis answer hails only above W110 St / E96 St and in the outer boroughs, and their trip_type field codes 1 = street-hail, 2 = dispatch.
- Licence: NYC Open Data Terms of Use. Public, no key, bulk PARQUET/CSV.

Schemas: see nyc/socrata_view_{2yzn-sicd,uacg-pexx,biws-g3hs,4b4i-vvec}.json.
Resolution: point / second (2009-2015), equal to or finer than Tokyo segments. Zone / second from 2017 (COARSER).
Substitutions
1. Temporal anchor: an hourly pickup profile from TLC replaces the monitor-survey histogram. This is a semantic change: fleet-realised trips instead of a user survey. Alternative: keep the Tokyo histogram for strict construct identity and use TLC only as the outcome.
2. Period mismatch: 2015 trips against a 2026 OSM network. Fix: use an OSM full-history extract dated 2015.
3. Study area: Manhattan south of W110/E96 (the yellow-only hail area), comparable in scale to the five Tokyo wards.
Deviations from the Tokyo construct: none in the proxy rule. The outcome layer is new.
Expected scientific gain: the first test of whether self-optimisation gain (Levels 1-4) relates to an observed outcome (Level 5). Pickups are realised demand-supply matches. They are not hail success, waiting time or vacant supply, and they include e-hail. Do not equate trip endpoints with vacant taxi supply. Drop-off points allow the destination-aligned metrics D_j and P_j to be computed for observed trips.
Engineering burden: MODERATE (one month of 2015 yellow trips is tens of millions of rows; plus an OSM history extract).
Replication risk: MODERATE. The 2015 point fields have known GPS noise and zero coordinates, which need a cleaning rule.
Recommendation: PRIMARY second city, as an external-validation and contrast case.
