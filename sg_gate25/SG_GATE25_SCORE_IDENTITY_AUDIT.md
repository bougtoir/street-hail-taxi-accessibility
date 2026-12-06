# SG Gate 2.5 — Score and segment identity audit

- Segment universe: `segments_sg.parquet` SHA-256 `18f4eecd304f8f4f511d4ed8077775add9b0a2fe1407706388cc2af4437e0ec6` is identical in the Gate 2 and Gate 2.5 selection manifests (`segment_universe_unchanged` = True).
- Candidate identity: candidates are the same row indices of the same table; `useg` unique = False. The repair never maps a segment to another segment; it only changes which walk nodes give access to it and the walking cost.
- Score identity: the selector reads the same arrays `A_C_weekday_08, A_C_weekday_13, …, S_ROAD` (frozen Tokyo profile, unchanged road weights); no score is recomputed in Gate 2.5.
- Selection identity where eligibility is unchanged: when the Gate 2 choice is still eligible in the repaired set at the same radius, the repaired selector picks the same segment in the share below. A different choice can only come from a higher-scoring segment that became eligible, or from the Gate 2 choice remaining eligible while a higher score becomes reachable through the changed walking cost.

| radius | Gate 2 choice still eligible (origin × period) | reselected | share |
|---|---:|---:|---:|
| 100 m | 10797 | 10378 | 96.1% |
| 200 m | 9792 | 9192 | 93.9% |
| 300 m | 8687 | 8228 | 94.7% |
| 500 m | 7269 | 6926 | 95.3% |
