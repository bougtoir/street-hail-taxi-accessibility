# NYC Gate 1.6 — Candidate × outcome attachment factorial

**Design**
- Candidate/origin tolerance T_c ∈ {15, 25, 35}, crossed with TLC outcome tolerance T_y ∈ {15, 25, 35, 50, 75}.
- T_y = 50 is the frozen outcome definition. Its surface reproduces the Gate 1 `n50` counts exactly (True), and the T_y = 25 surface reproduces `n25` (True).
- T_y ≤ 50 thresholds the stored nearest-edge snaps. For T_y = 75, the 5709 pickups that were unmatched at 50 m are re-snapped with the identical rule.
- Selections are unchanged across T_y, because the proxy never sees Y.

Net improvement (95% CI) by radius:

| T_c (m) | T_y (m) | 100 m | 200 m | 300 m | 500 m |
|---|---|---|---|---|---|
| 15 | 15 | 0.175 (0.147 to 0.201) | 0.328 (0.297 to 0.359) | 0.362 (0.330 to 0.392) | 0.412 (0.382 to 0.442) |
| 15 | 25 | 0.176 (0.149 to 0.202) | 0.326 (0.294 to 0.356) | 0.367 (0.336 to 0.398) | 0.423 (0.393 to 0.453) |
| 15 | 35 | 0.176 (0.149 to 0.202) | 0.327 (0.296 to 0.358) | 0.368 (0.337 to 0.398) | 0.426 (0.396 to 0.456) |
| 15 | 50 | 0.176 (0.148 to 0.202) | 0.327 (0.296 to 0.358) | 0.369 (0.338 to 0.399) | 0.429 (0.399 to 0.458) |
| 15 | 75 | 0.175 (0.147 to 0.201) | 0.327 (0.295 to 0.358) | 0.369 (0.338 to 0.399) | 0.429 (0.399 to 0.458) |
| 25 | 15 | 0.213 (0.185 to 0.239) | 0.328 (0.297 to 0.358) | 0.374 (0.343 to 0.404) | 0.420 (0.390 to 0.450) |
| 25 | 25 | 0.215 (0.186 to 0.241) | 0.325 (0.294 to 0.356) | 0.378 (0.348 to 0.408) | 0.432 (0.402 to 0.461) |
| 25 | 35 | 0.214 (0.186 to 0.240) | 0.326 (0.295 to 0.357) | 0.379 (0.349 to 0.408) | 0.436 (0.406 to 0.465) |
| 25 | 50 | 0.213 (0.185 to 0.240) | 0.327 (0.295 to 0.358) | 0.381 (0.350 to 0.410) | 0.439 (0.409 to 0.468) |
| 25 | 75 | 0.213 (0.185 to 0.239) | 0.326 (0.294 to 0.357) | 0.382 (0.351 to 0.411) | 0.439 (0.409 to 0.468) |
| 35 | 15 | 0.221 (0.192 to 0.248) | 0.325 (0.294 to 0.356) | 0.366 (0.336 to 0.396) | 0.428 (0.399 to 0.458) |
| 35 | 25 | 0.220 (0.191 to 0.247) | 0.323 (0.292 to 0.353) | 0.372 (0.342 to 0.402) | 0.441 (0.412 to 0.471) |
| 35 | 35 | 0.220 (0.191 to 0.247) | 0.325 (0.294 to 0.355) | 0.374 (0.343 to 0.404) | 0.445 (0.416 to 0.474) |
| 35 | 50 | 0.219 (0.190 to 0.246) | 0.326 (0.295 to 0.356) | 0.376 (0.346 to 0.406) | 0.447 (0.419 to 0.477) |
| 35 | 75 | 0.218 (0.189 to 0.245) | 0.325 (0.294 to 0.355) | 0.377 (0.346 to 0.406) | 0.447 (0.418 to 0.476) |

| Outcome tolerance T_y | matched pickups | match rate | P95 snap (m) |
|---|---|---|---|
| 15 | 2083617 | 0.837 | 12.9 |
| 25 | 2347197 | 0.943 | 19.3 |
| 35 | 2448465 | 0.984 | 23.7 |
| 50 | 2482877 | 0.998 | 25.8 |
| 75 | 2487240 | 0.999 | 26.1 |

**Results**
- All 60 cells have a CI above zero: True.
- Max range of net improvement over T_y at fixed T_c, by radius: 100 m 0.003, 200 m 0.003, 300 m 0.010, 500 m 0.019.
- Max range over T_c at fixed T_y, by radius: 100 m 0.046, 200 m 0.003, 300 m 0.012, 500 m 0.018.

**Interpretation**
- The result does not depend on outcome attachment.
- Candidate attachment matters mainly at 100 m. There, a larger T_c adds alternatives and lowers the stay share.
