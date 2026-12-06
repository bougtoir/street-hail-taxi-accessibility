# SG Gate 2 — Temporal design (fixed before bulk acquisition; part of SG_GATE2_PREREGISTRATION.md)

- Primary period 2026-11-01 … 2026-11-30, Asia/Singapore. It is close to the OSM snapshot (2026-11-15). June 2016 is not used in the primary pass; a 2016 analysis may only be added later, labelled HISTORICAL REPLICATION SENSITIVITY, if a specific scientific concern requires it, and it can never replace the 2026 result.
- Anchor hours: the frozen proxy hours 08, 13, 17, 21, 23. Each hour has exactly 12 requests, hh:00 … hh:55, every 5 min → 1,800 planned requests (`SG_GATE2_SNAPSHOT_SCHEDULE.csv`). The API parameter `date_time` is given as local time without an offset (`YYYY-MM-DDTHH:MM:SS`, Asia/Singapore). The returned timestamp carries +08:00. UTC equivalents are stored.
- Calendar (`SG_GATE2_CALENDAR_CLASSIFICATION.csv`, MOM source): 20 WEEKDAY, 8 WEEKEND, 2 PUBLIC_HOLIDAY (8 Nov Deepavali, a Sunday; 9 Nov, the holiday for it). Holidays are excluded from both primary strata. A holiday sensitivity analysis reports the 2 holiday days separately (descriptive; 2 days is too few for a stratum-level CI).
- Frozen periods: weekday/weekend × anchor hour (10). Proxy period p is matched to blocks of the same stratum and hour.
- Snapshots are measurement support, not sample size. Independent temporal support is reported as days and complete blocks.
