# HOSTILE REVIEW — NYC Gate 1

Rendered from `analysis/nyc_gate1_canonical_results.json` by `nyc_gate1/scripts/render_docs.py`.

| # | Attack | Class | Response |
|---|---|---|---|
| 1 | NYC is not comparable to Tokyo. | **MANAGEABLE** | NYC is used as an external-outcome validation city, not a replication; every frozen component is ported unchanged (FROZEN_PROXY_SPEC). Comparability is needed only for the proxy's construction rule, not for the cities' levels. |
| 2 | TLC pickups are not taxi availability. | **MAJOR** | Realised pickups are matched demand × vacant supply. The claim is limited to observed pickup intensity (ROLE_AND_CLAIM_BOUNDARY). Supply-side availability needs a different source (Singapore vacant-taxi feed). |
| 3 | Pickup intensity is not waiting time. | **MAJOR** | Not inferable from TLC. No waiting-time or hail-success statement is made. |
| 4 | NYC Yellow Taxi institutional regime differs from Tokyo. | **MANAGEABLE** | The study area is the Manhattan Yellow Zone, where only yellow cabs may answer street hails (green cabs excluded by rule). App-based for-hire vehicles operated in 2016 and are not in this dataset, so pickups measure the yellow street-hail/e-hail market only. |
| 5 | Historical OSM/POI reconstruction is inconsistent. | **MANAGEABLE** | Attic semantics verified on object content (OSM_ATTIC_CHECK). Residual: 2016 OSM completeness (lanes mapped on 12.3% of edges, 4 taxi stands). |
| 6 | Proxy temporal structure leaks TLC information. | **RESOLVED** | Frozen Tokyo profile; automated check statement: 'NO TLC OUTCOME INFORMATION USED IN PRIMARY PROXY CONSTRUCTION'. |
| 7 | NYC validation simply reproduces dense-road patterns. | **MAJOR** | Road hierarchy alone carries a large part of the signal (net improvement 100 m ROAD 0.205 vs COMB 0.215, 200 m ROAD 0.305 vs COMB 0.328, 300 m ROAD 0.277 vs COMB 0.382, 500 m ROAD 0.253 vs COMB 0.439). COMB exceeds ROAD mainly at larger radii, so the attractor/temporal layers add information mostly when the search set is large. |
| 8 | Pickup coordinates are too noisy. | **MANAGEABLE** | Median / 90th / 99th percentile snap distance 5.94 / 19.46 / 36.55 m; 25 m snapping (S4) and kernel surfaces (S2, S3) give the same sign at every radius; split-half (odd/even days) Spearman of Y ranges 0.850–0.968. |
| 9 | Search-space analytical null assumes exchangeability unrealistically. | **MANAGEABLE** | k/(k+1) is used only as a reference for proxy self-improvement. Y is spatially autocorrelated (8-NN Moran's I 0.270–0.434), so inference relies on the permutation nulls and the exact random-candidate benchmark computed on the observed surface. |
| 10 | Candidate count explains everything. | **RESOLVED** | It explains proxy self-improvement (see ANALYTICAL_NULL) but not the external outcome: an outcome-blind random candidate improves and worsens Y about equally at every radius, and permuted-score selectors give net improvement near zero, while the frozen selector's net improvement is clearly positive. |
| 11 | Manhattan was selected because it makes the proxy look better. | **MANAGEABLE** | Selected by regulatory zone class before outcomes (pre-registration commit). Results are not representative of NYC outside Manhattan. |
| 12 | Outcome smoothing creates artificial validation. | **RESOLVED** | Primary Y is an unsmoothed count per segment; smoothing appears only in sensitivities S2/S3 and does not change signs. |
| 13 | Radius choice is arbitrary. | **RESOLVED** | Radii frozen from Tokyo (100/200/300/500 m); all four reported; none selected. |
| 14 | Destination-alignment claim is unsupported because pedestrian origin is unknown. | **RESOLVED** | No destination-alignment analysis was performed or claimed (DESTINATION_ALIGNMENT_BOUNDARY). |
| 15 | External validation still does not prove individual hail success. | **MAJOR** | Correct and unavoidable with TLC; the validation is aggregate and segment-level. |
| 16 | A nearest-major-road heuristic is sufficient. | **MAJOR** | Mean paired Y(j*) − Y(nearest major road): 100 m -0.094 [-0.277, 0.082]; 200 m 0.162 [-0.026, 0.346]; 300 m 0.326 [0.103, 0.551]; 500 m 0.745 [0.553, 0.945]. The proxy is not distinguishable from the heuristic at 100 m, 200 m. Heuristic coverage (a major road within r) is 100 m 36.2%, 200 m 51.9%, 300 m 65.0%, 500 m 82.7%. |
| 17 | Results may depend on one year/month. | **MANAGEABLE** | April 2016 replication (S7) COMB net improvement by radius: 100 m 0.210, 200 m 0.333, 300 m 0.384, 500 m 0.440. Only 2016 offers GPS points, so a multi-year test is impossible with TLC. |
| 18 | The study is still essentially a taxi-specific case. | **MANAGEABLE** | Yes by design; the generalisable element is the proxy-vs-independent-outcome protocol, not the domain. |
| 19 | (added) Candidate-eligibility port changes the answer. | **MAJOR** | The pre-specified 10 m walk-graph densification is the primary port. With the literal Tokyo rule (S5) COMB net improvement is 100 m -0.048, 200 m -0.025, 300 m 0.014, 500 m 0.089. A post-hoc diagnostic attributes this to forced moves: under the literal rule the origin segment is usually not itself eligible (origin-eligible share 100 m 40.9%, 200 m 29.6%, 300 m 25.8%, 500 m 23.6%), and where it is eligible the net improvement is 100 m 0.092, 200 m 0.133, 300 m 0.159, 500 m 0.258. |

FATAL: 0 · MAJOR: 6 · MANAGEABLE: 8 · RESOLVED: 5
