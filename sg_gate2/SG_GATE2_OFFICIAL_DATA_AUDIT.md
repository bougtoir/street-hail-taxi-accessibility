# SG Gate 2 — Official data audit

| Item | Finding |
|---|---|
| Dataset | data.gov.sg "Taxi Availability" (`d_e25662f1a062dd046453926aa284ba64`), managed by LTA, format API, not deprecated (metadata archived) |
| Endpoint | `https://api.data.gov.sg/v1/transport/taxi-availability?date_time=YYYY-MM-DDTHH:MM:SS` (local SGT), no API key |
| Definition | LTA DataMall user guide: taxis "available for hire. Does not include 'Hired' or 'Busy' Taxis." No vehicle ID |
| Licence | Singapore Open Data Licence v1.0 (archived `open_data_licence.html`) |
| Rate limit | data.gov.sg: v2 real-time APIs, 6 calls / 10 s without a key (archived `datagovsg_api_rate_limits.html`). Our v1 calls ran sequentially with ≥ 1 s pause plus response time |
| Planned / HTTP 200 / technically valid | 1800 / 1800 / 1800 |
| Snapshot size (island) | mean 2967, range 491–5437 available taxis |
| Points near the study area | mean 531 per snapshot (Central Area bounding box + 500 m) |
| Holidays | MOM page archived; 2 public-holiday days excluded from the primary strata |
| Rain (NEA, island-mean daily total) | heavy-rain days (≥ 20 mm): 2026-11-02, 2026-11-06, 2026-11-16, 2026-11-30; used only in the pre-registered sensitivity |
| Transport disruptions / exceptional events | none used as exclusions (none pre-specified); the holiday days are the only calendar exclusion |

Archive: raw responses `data/raw/sg_gate2/api/` (gzip, SHA-256 of the uncompressed bytes), `SG_GATE2_ACQUISITION_LEDGER.csv`, `SG_GATE2_SOURCE_LEDGER.csv`.
