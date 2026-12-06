# Human audit blinding audit

Result: **PASS**.

| Information | Shown to the reviewer? | How it is kept out |
|---|---|---|
| Devin manual label (VALID/INVALID, category, confidence, note) | No | not in `cases.json`, templates or API; the app never opens `sg_gate25/` |
| Automated Gate 2 plausibility flag and flag letters | No | original panel titles (which printed the flags) are not used; panels are redrawn without titles |
| Sampling stratum (O-IMP, S-IMP, S-LEG, S-BAR, S-OK, E-IMP) and link kind | No | not stored in the app; display order is a seeded permutation |
| Whether a case was selected as a known failure | No | as above; order is unrelated to stratum (Kruskal-Wallis p = 0.927) |
| Canonical case ID (A000-A187) | No | neutral labels Case 001-188; mapping only in `HUMAN_AUDIT_RANDOMIZATION.csv`, not served |
| Taxi-availability outcome, net improvement, proxy score, random/permutation results, manuscript conclusion | No | none of these files are read by the build or the app |
| Road names and OSM highway class | No | panels have no text except scale bar and north arrow |
| Aggregate counts, percentages, agreement | No | only 「188件中 X件完了」 (X of 188 completed) |
| Map geometry (roads, walkways, barriers, buildings, water, rail, grade) | Yes | required for the judgment |

Panel file names encode only the display order (`case_NNN_local.png`, `case_NNN_context.png`). Panel PNGs carry no text chunks
(chunk types: IDAT, IEND, IHDR, pHYs).

Display order versus earlier labels (computed by the study team, not visible in the app): Mann-Whitney p = 0.247
for the Devin manual label and p = 0.582 for the automated flag.

Residual limits: the study team knows the labels; the repository holds the labels and the mapping, so the reviewer must use only the browser.
