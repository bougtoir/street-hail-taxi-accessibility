# Manuscript reconstruction QC

All checks were re-run on the reconstructed manuscript (not inherited). Machine-readable results: reconstruction/manuscript_qc_results.json, reconstruction/semantic_checks.json, reconstruction/reproduction_check.json.

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Hostile review | PASS | FATAL 0, MAJOR 3 (disclosed), MANAGEABLE 8, RESOLVED 9 |
| 2 | Semantic Code Audit | PASS | 13/13 checks |
| 3 | Hardcoded-number audit | PASS | 0 unexplained numbers |
| 4 | Canonical numerical provenance | PASS | 243 rendered values traced; input hashes match |
| 5 | Clean-clone reproduction | PASS | registry, k-counts, value trace, Crossref, QC: 0 differences; figures and plain text identical |
| 6 | Literature existence verification | PASS | 44 DOIs Crossref-verified; 7 non-DOI sources checked by URL/edition |
| 7 | Every citation resolves | PASS | max cited 51 of 51 |
| 8 | Every bibliography item cited | PASS | orphans: [] |
| 9 | Reference order/style | PASS | Vancouver, first-appearance order; no journal-specific style applied |
| 10 | Every figure cited | PASS | captions [1, 2, 3, 4, 5, 6] |
| 11 | Every table cited | PASS | captions [1, 2, 3, 4, 5] |
| 12 | Figure numbering by first citation | PASS | first-citation order [1, 2, 3, 4, 5, 6] |
| 13 | Table numbering by first citation | PASS | first-citation order [1, 2, 3, 4, 5] |
| 14 | Numerical consistency text/table/figure/abstract | PASS | all rendered from one registry; no cover letter exists |
| 15 | No p-value deletion | PASS | 8 p-value statements retained |
| 16 | Word OMML equations | PASS | 49 OMML objects |
| 17 | Times New Roman 12 pt | PASS | 411 runs checked |
| 18 | Caption/legend ~10 pt | PASS | caption sizes [10.0] |
| 19 | Visible text black | PASS |  |
| 20 | Literal Markdown asterisk audit | PASS | docx asterisks 0 |
| 21 | Manual line-break audit | PASS |  |
| 22 | Stale previous-journal artifact audit | PASS | no previous-target journal name, cover letter or resubmission language in the manuscript body |
| 23 | Public repository safety audit | PASS | no .dot files, no secret-like strings in reconstruction/; no public mirror sync performed |
| 24 | Manuscript/package manifest | PASS | reconstruction/manuscript_build_manifest.json (outputs and SHA-256); no submission ZIP created |
| 25 | Adversarial interpretation audit | PASS | no waiting-time, hail-success, causal, pooled or optimal-radius claim; outcomes named by what they measure |

Word counts: main text (Introduction to Conclusion) 6853; abstract 266. References 51. Figures 6; tables 5.

Overall: 25/25 PASS.
