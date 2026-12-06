# SG Gate 2 — Completeness and technical-validity rule (fixed before acquisition)

Unit of completeness: one day × anchor-hour block (12 planned requests hh:00 … hh:55, Asia/Singapore).

A snapshot is **technically valid** unless at least one objective condition holds (these are the only exclusion criteria):
1. HTTP status ≠ 200 after 8 retries, or the body is not parseable JSON;
2. GeoJSON malformed: no feature, geometry not MultiPoint, or a coordinate outside lon 103.5–104.2 / lat 1.1–1.5;
3. `taxi_count` ≠ number of coordinates (payload inconsistent with its metadata);
4. returned timestamp later than the requested time, or more than 300 s earlier (stale: it would duplicate the previous 5-min slot);
5. returned timestamp identical to that of an earlier valid snapshot in the same block (duplicate; the first is kept).

A block is **COMPLETE** if it has ≥ 9 of 12 technically valid snapshots; otherwise **INCOMPLETE** and it does not enter the primary analysis. No imputation from neighbouring snapshots. Sensitivity: threshold ≥ 6 and = 12.

Feasibility basis: the 3 dense windows had a new snapshot every 30–60 s and no gap > 2 min, so a 300 s staleness bound and 9/12 are technically achievable; failures above that indicate an API problem, not normal operation.

**Anomaly candidates (retained, flagged in SG_GATE2_SNAPSHOT_QC.csv; never excluded on their own):**
- A1 |relative total-count change vs the previous valid snapshot of the same block| > 0.25;
- A2 Spearman correlation of 500 m grid-cell counts (Central Area + 2 km bounding box) vs the previous valid snapshot < 0.6;
- A3 share of previously occupied 500 m cells (island-wide) that remain occupied < 0.8;
- A4 identical coordinate-set hash to the previous snapshot while the returned timestamp differs (frozen payload).
Sensitivity: primary analysis repeated after excluding A1–A4 flagged snapshots (blocks re-checked against 9/12).
Count-shock diagnostic (SG_GATE2_API_COMPLETENESS_AUDIT.md): for A1 snapshots, classify the change as spatially diffuse, concentrated (one URA region carries > 50 % of the absolute change), or near-uniform (all 5 URA regions change in the same direction by ±10 % of each other). The proxy score is not used.
