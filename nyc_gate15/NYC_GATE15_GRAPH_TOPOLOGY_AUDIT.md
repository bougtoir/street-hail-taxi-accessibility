# NYC Gate 1.5 — Graph topology audit

| representation | walk nodes | path max abs diff vs literal (m) | reachability sym. diff | audit pairs | candidate-ever-eligible |
|---|---|---|---|---|---|
| literal | 7241 | 0.0 | 0 | 10395 | 0.218 |
| 5 m | 173392 | 1.4779288903810084e-12 | 0 | 10395 | 1.000 |
| 10 m | 87194 | 8.526512829121202e-13 | 0 | 10395 | 1.000 |
| 20 m | 44105 | 3.979039320256561e-13 | 0 | 10395 | 1.000 |
| 25 m | 36128 | 3.410605131648481e-13 | 0 | 10395 | 1.000 |
| 50 m | 19104 | 2.2737367544323206e-13 | 0 | 10395 | 1.000 |

- Densification only inserts degree-2 nodes on existing walk edges. Path lengths and reachability between original nodes are unchanged.
- Independent shortest-path spot check of stored candidate distances: literal max error 0.0 m over 194 pairs, 10 m max error 0.0 m over 199 pairs.

**Overlap with the primary (10 m) stay-inclusive sets: candidate-set Jaccard / same COMB choice / mean k**

| representation | 100 m | 200 m | 300 m | 500 m |
|---|---|---|---|---|
| literal | 0.376 / 0.301 / 2.0 | 0.242 / 0.173 / 4.8 | 0.217 / 0.153 / 9.2 | 0.207 / 0.114 / 22.1 |
| 5 m | 0.970 / 0.967 / 6.2 | 0.971 / 0.957 / 18.8 | 0.981 / 0.965 / 39.6 | 0.986 / 0.953 / 99.6 |
| 10 m | 1.000 / 1.000 / 6.1 | 1.000 / 1.000 / 18.5 | 1.000 / 1.000 / 39.2 | 1.000 / 1.000 / 98.9 |
| 20 m | 0.931 / 0.919 / 5.7 | 0.950 / 0.928 / 18.0 | 0.962 / 0.926 / 38.3 | 0.976 / 0.935 / 97.5 |
| 25 m | 0.910 / 0.902 / 5.6 | 0.942 / 0.920 / 18.0 | 0.957 / 0.920 / 38.2 | 0.971 / 0.915 / 97.5 |
| 50 m | 0.837 / 0.825 / 5.0 | 0.880 / 0.819 / 16.4 | 0.897 / 0.790 / 35.6 | 0.936 / 0.838 / 93.7 |
