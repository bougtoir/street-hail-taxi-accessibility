# Hostile review — SG Gate 2

Result under review: **SINGAPORE GATE 2 GO** (SUPPLY EXTERNAL VALIDATION SUPPORTED); net CI > 0 at all radii: True; non-STABLE sensitivities: 1/12.

| # | Attack | Class | Response |
|---|---|---|---|
| 1 | Available taxi points are not necessarily hireable | MANAGEABLE | LTA defines them as available for hire (not Hired/Busy); a vacant cab may still be committed to an e-hail job or legally unable to stop. Claim limited to reported availability. |
| 2 | API timestamp is scrape time, not vehicle time | MANAGEABLE | Returned timestamps lag the request by ≤ 300 s by rule; 0 snapshots were technically excluded. 5-min-scale misalignment is small relative to 1-h block averaging. |
| 3 | Historical retrieval may be unreliable | RESOLVED | Repeated requests are byte-identical; the post-lock re-acquisition reproduced the quarantined responses (see chronology audit). 1800/1800 HTTP 200. |
| 4 | Snapshots are highly autocorrelated | RESOLVED | Averaged within block; days and origins resampled; see the temporal autocorrelation audit for design effects. |
| 5 | Same taxis appear repeatedly | RESOLVED | No vehicle ID; snapshots are never treated as independent draws. |
| 6 | Singapore regime differs from Tokyo/NYC | MAJOR | E-hail, taxi stands, CBD bus-lane rules. The test is of supply co-location, not street-hail transfer; LTA named-road restriction sensitivity: STABLE. |
| 7 | Supply density is mechanically tied to road hierarchy | MAJOR | COMB − ROAD CI lower bound > 0 at radii: 100, 500; COMB − nearest major: 100, 200, 500. |
| 8 | Frozen proxy is not semantically portable | MAJOR | Tokyo temporal profile, weights and kernels are unchanged; Singapore stations/POIs come from OSM. Portability is exactly what is tested; a null would not be repaired. |
| 9 | Study area chosen post hoc | RESOLVED | URA Central Area (CA_IND = Y) fixed in the pre-registration commit before acquisition. |
| 10 | Buffer size determines the result | RESOLVED | 50 m: STABLE, 200 m: STABLE. |
| 11 | Attachment geometry determines the result | MANAGEABLE | T = 10 m: STABLE, 25 m: STABLE; implausible-link shares exceed the NYC threshold at every T (representation doc). |
| 12 | Pseudoreplication of origins/times | MANAGEABLE | Crossed day × origin bootstrap; see design effects. The bootstrap does not resample segments: many origins share the same destination segments, so segment-level variation is captured only by the permutation nulls, which are part of the decision rule. |
| 13 | Supply may respond to demand | MAJOR | Vacant taxis cruise or queue where they expect passengers; high availability can mean high demand or oversupply. Not separable here. |
| 14 | Supply validation ≠ shorter waits | MAJOR | Not claimed. No waiting-time or hail-success data. |
| 15 | E-hail alters spatial availability | MAJOR | Booked cabs leave the available pool; the remaining pool is shaped by dispatch. Disclosed. |
| 16 | Street-hail restrictions invalidate candidates | MANAGEABLE | Named-road restriction sensitivity reported; bus-stop 9 m and bus-lane-hour rules are not segment-resolved. |
| 17 | Singapore adds nothing beyond NYC | MANAGEABLE | Different outcome side (supply vs realized pickups) and different regime; see triangulation. |
| 18 | Three-city narrative overstates generalizability | MAJOR | Two external cities, one central area each, one month in Singapore. No generalization claim beyond these settings. |

FATAL: 0; MAJOR: 7.
