# Singapore deep dive

Role: C external validation on the supply side (vacant taxi positions). No destinations.

Data architecture (verified 2026-12-04 UTC)
- `https://api.data.gov.sg/v1/transport/taxi-availability?date_time=...` returns GeoJSON MultiPoint coordinates of taxis available for hire. LTA DataMall states that hired or busy taxis are excluded. Historical back-queries returned data for 2016-06-01 08:00 (4,195 taxis), 2019-03-01 08:00 (3,349), 2024-03-01 08:00 (1,784) and live 2026-12-05 (2,248). Snapshots are about 1 min apart (07:59:44 and 08:00:44).
- Licence: Singapore Open Data Licence. Use, copy, distribute and modify are allowed, including commercially. No key for data.gov.sg; DataMall needs an AccountKey.
- Proxy inputs: OSM as in Tokyo. Taxi stands are available from LTA DataMall (key required).
Resolution: GPS point / about 1 min, finer than Tokyo's survey anchor. Spatial: island-wide.
Substitutions: temporal anchor from vacant counts by hour (semantic change: supply rather than use), or keep the Tokyo histogram. The study area is the Central Area.
Deviations: hail rules in the CBD were not verified live. Period-specific `hail_ok` may be needed.
Expected scientific gain: tests whether proxy-optimal relocation targets coincide with where vacant taxis actually are (DIRECT taxi vacancy and density; DERIVABLE idle/cruising from repeated snapshots, with no vehicle ID). It says nothing about hail success or waiting time.
Reproducibility: HIGH while the API back-query persists. The API is a government service with no archival guarantee, so the snapshots used must be archived (redistribution is permitted).
Engineering burden: MODERATE (thousands of API calls for a month at a 5-min cadence; rate limits not documented on the captured pages).
Replication risk: LOW-MODERATE.
Recommendation: SECONDARY second city.
