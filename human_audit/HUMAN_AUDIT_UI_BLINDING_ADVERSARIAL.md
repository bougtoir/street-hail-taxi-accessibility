# Human audit UI blinding: adversarial audit

Result: **PASS**. **NO PRIOR LABEL AVAILABLE TO NORMAL REVIEWER UI**

Method: every page and response a browser can reach (all 188 case pages with headers, redirects, exports, static files, the
completion page and attempted paths to internal files) was fetched through the app and scanned for 230 forbidden
terms: stratum codes, Devin's native category names that are not human categories, label and flag field names, outcome, proxy and
result words, and all 188 canonical case IDs. Responses scanned: 387.

| Channel | Finding |
|---|---|
| Filenames | panels named `case_NNN_local/context.png` by display order only: True |
| URLs | only /case/N, /next-unanswered, /panel/N/context, /panel/N/local, /static/form.js, /static/style.css |
| DOM text | forbidden-term hits: none |
| Hidden form values | 0 hidden inputs |
| Image alt text | 地図パネル（200 m 範囲）; 地図パネル（50 m 範囲） |
| Static JSON | `cases.json` is not served (HTTP 404); it holds only display order, neutral label, panel file names and artifact revision |
| Network responses | case pages differ only in case number, image URLs and the reviewer's own saved answer; exports contain only human fields |
| Cookies | audit_session (random session identifier) |
| Sort order | seeded permutation; independent of stratum (p = 0.927), Devin label (p = 0.247) and flag (p = 0.582) |
| CSS classes | btn, cat, jbtn, judgment, legend, nav, panels, progress (none case-specific) |
| Image metadata | PNG chunk types IDAT, IEND, IHDR, pHYs; no text chunks |
| Internal paths | /cases/cases.json -> 404, /state/human_audit.sqlite3 -> 404, /HUMAN_AUDIT_RANDOMIZATION.csv -> 404, /static/../app.py -> 404, /panel/1/../../cases.json -> 404 |
| App source and data | label terms found in the app directory: none |

Leaks removed during construction: the original panel titles (audit ID, stratum, highway, road name, flag letters, node highway) and
the legend term "Gate 2 link" were dropped; the export metadata string no longer names the gate.
