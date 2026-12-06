# SG Gate 2 — Historical API feasibility

Script `scripts/api_feasibility.py`; 100 queries, all HTTP 200, no API key; raw responses in `data/raw/sg_gate2/api/feasibility/`, ledger `data/raw/sg_gate2/api/feasibility_ledger.csv` (requested time, URL, status, returned timestamp, taxi count, coordinate count, SHA-256, bytes, UTC acquisition time).

| Test | Result |
|---|---|
| Depth | every tested date returned data: 2026-12-04 (recent), −7 d, −30 d, −182 d, −365 d, 2024-06-05, 2019-06-05, 2016-06-01, 2016-04-15, 2016-03-01 (08:00 and 23:00 each) |
| Exact vs nearest | the returned snapshot is the latest at or before the requested time (lags 0–53 s at 08:00/23:00; never later than requested) |
| Cadence | 2026: new snapshot about every 30 s; 2019: about 30 s; 2016: about 60 s. Occasional skipped updates (same snapshot for two 30-s requests) |
| Gaps | no gap > 2 min in the 3 dense 10-min windows; larger gaps are handled by the pre-registered 10-min staleness rule |
| Immutability | 20/20 repeated requests returned byte-identical responses (same SHA-256) |
| Internal consistency | `taxi_count` = number of coordinates in all 20 tested snapshots (checked again for every snapshot in the acquisition ledger) |
| Volatility | consecutive snapshots can differ by 10–25 % in count (e.g. 2,040 → 1,757 within 30 s on 2026-11-10 13:00), so a single snapshot is not a stable outcome; the design averages 12 snapshots per hour |

The `timestamp` field is the snapshot time of the feed, not a vehicle-level observation time; it is treated as scrape time.

**Classification: HISTORICAL ACCESS SUFFICIENT.** The pre-specified month (November 2026) is retrievable retrospectively with immutable, timestamped snapshots, so prospective collection is not needed.
