# Preregistration: independent blinded human geometry audit (Singapore attachment cases)

Status: frozen before any human rating. The freeze commit SHA and time are recorded in the section "Freeze record" below,
added in the commit that immediately follows the freeze commit.

## Purpose

The Singapore geometry audit (sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv, 188 cases) was performed by a single AI rater
(Devin) on OSM-only panels. This audit obtains an independent human reference classification of the same 188 cases, blinded to
the earlier labels, the automated plausibility flags, the sampling strata and all outcome values.

## Fixed design

| Item | Value |
|---|---|
| Cases | 188, the exact Gate 2.5 audit sample (case IDs A000-A187), same candidate segment, midpoint and attachment node |
| Panels | 50 m window drawn with the Gate 2.5 panel code (label-bearing title removed) plus a 200 m context window; scale bar, north arrow |
| Presentation order | `numpy.random.default_rng(20261206).permutation(188)`; fixed, identical in every session |
| Judgment | VALID / INVALID / UNCERTAIN |
| INVALID categories | CROSS_BARRIER, OPPOSITE_CARRIAGEWAY, GRADE_SEPARATED, NON_PEDESTRIAN, NON_HAIL_FEASIBLE, EXCESSIVE_OFFSET, OTHER (OTHER needs text) |
| Feedback during rating | only 「188件中 X件完了」 (X of 188 completed) |
| Storage | SQLite append-only history; final response = latest revision per case |
| Unblinding | only `analysis/compare_human_vs_devin_geometry_audit.py`, which refuses to run before 188 final judgments, locks the app, waits 2 s, re-reads the responses and stops if they changed, then opens the earlier labels |
| Access | loopback addresses only; saves need the app's session cookie and are rejected when the browser reports a cross-site request |

The reviewer sees the app in Japanese. The binding wording is the Japanese text shown in the app (human_geometry_audit_app/app.py: `QUESTION_JA`, `JUDGMENT_TEXT_JA`, `CATEGORY_TEXT_JA`); `CATEGORY_TEXT` and the English section of HUMAN_AUDIT_APP_README.md are the reference translation. Judgment and category codes are shown in English and are the values analysed. A test checks that the README and handoff repeat the app wording exactly.

## Terminology

Human labels are called the "independent human reference classification". They come from one human rater and are not ground truth.
The earlier labels are the "Devin manual label" (`true_invalid`, `category`) and the "automated Gate 2 flag" (`gate2_flagged`).

## UNCERTAIN handling (pre-specified)

- Primary: human UNCERTAIN cases are excluded from the binary VALID/INVALID agreement, Cohen's kappa and diagnostic metrics.
- Secondary: UNCERTAIN is a third category (3-category raw agreement, counted as disagreement because Devin labels are binary; 3-category Cohen's kappa).
- Both are reported. UNCERTAIN is never recoded after unblinding, in particular not on the basis of the Devin label.

## Comparison metrics (pre-specified)

1. Raw agreement, human vs Devin manual label (binary, UNCERTAIN excluded), with Wilson 95% interval.
2. Cohen's kappa, binary VALID/INVALID (asymptotic 95% interval from the large-sample non-null standard error of Fleiss, Cohen & Everitt, 1969).
3. Agreement with UNCERTAIN as a third category (raw and 3-category kappa).
4. Category-level agreement for cases both raters call INVALID (below).
5. Confusion matrices: human x Devin manual label; human x automated Gate 2 flag.
6.-9. Sensitivity, specificity, PPV and NPV of the automated Gate 2 INVALID flag, with the human reference classification as reference
   (Wilson 95% intervals). The same four metrics are also reported for the Devin manual label and for the repaired-rule rejection.
10. Disagreement count (binary).
11. Exact disagreement case IDs (canonical and blinded), plus the list of human UNCERTAIN cases.

Secondary, descriptive: counts by sampling stratum; human consistency on the three pairs of source cases that share an identical
segment, midpoint and attachment (identical panels; A006/A021, A014/A032, A015/A037), which the source sample contains as separate cases.

The 188 cases are a stratified, flag-enriched sample. All diagnostic metrics describe this sample and are not prevalence-weighted.

## Failure-category agreement (pre-specified)

Only for cases both the human and Devin classify INVALID: exact agreement after the mapping below, the confusion matrix across
mapped categories and the confusion matrix against Devin's native categories. Category agreement is not folded into the binary kappa.

| Devin native category | Human category |
|---|---|
| CROSS_CARRIAGEWAY | OPPOSITE_CARRIAGEWAY |
| CROSS_STREET | CROSS_BARRIER |
| CROSS_BARRIER | CROSS_BARRIER |
| WRONG_STREET | EXCESSIVE_OFFSET |
| ADJACENT_SEGMENT_SHORTCUT | EXCESSIVE_OFFSET |
| GRADE_SEPARATED | GRADE_SEPARATED |
| INDOOR_NODE | GRADE_SEPARATED |
| NONPED_LINK | NON_PEDESTRIAN |

Devin's VALID-type categories (OK, BOUNDARY_ONLY, JUNCTION_CORNER, SEPARATE_SIDEWALK, MIDPOINT_ONLY, GRADE_2D_ARTEFACT,
CLASSIFIER_ARTEFACT) have no failure category.

## Frozen artifacts

Committed together in the freeze commit: the app (human_geometry_audit_app/), cases.json and the 376 panels, HUMAN_AUDIT_CASE_MANIFEST.csv
(SHA-256 of every panel, the geometry and the source files), HUMAN_AUDIT_RANDOMIZATION.csv, category definitions, this UNCERTAIN handling
and analysis plan, analysis/compare_human_vs_devin_geometry_audit.py and tests/test_human_geometry_audit_app.py.

## Known limits of the blinding

- The study team (Devin) built the app knowing the earlier labels. The reviewer must not.
- The panels necessarily show the geometry that was rated earlier; a reviewer could form the same judgment for the same reason, which is the point.
- The repository contains the labels (sg_gate25/) and the blinded-to-canonical mapping (this folder). The app does not serve them; the reviewer must use only the browser.

## No ratings before freeze

At the freeze commit no human rating exists: the app database (state/, git-ignored) holds no response (history 0 rows),
and outputs/ contains header-only files with `n_completed = 0`. Responses written by the automated tests go to temporary directories only.

## Freeze record

| Item | Value |
|---|---|
| First freeze commit (superseded) | 7a7d73172f46680dc3ac3d59ad7f131951fa822c, 2026-12-05T09:26:58Z |
| Reason for re-freeze | code review before any rating: cross-origin save protection, loopback-only host, UTF-8 outputs, lock/re-read order in the comparison, kappa standard error |
| Second freeze commit (superseded) | 5d1cf2cd8bfd5ad75371a22243a9d2bea74740ac, 2026-12-05T09:33:02Z |
| Third freeze commit (superseded) | abb0c24829124405d0906abaad34d5de0ac60ec9, 2026-12-05T09:43:48Z |
| Reason for third freeze | reviewer-facing text translated to Japanese at the author's request; the Japanese wording became binding and the README/handoff were aligned with it (codes, cases, panels, order and metrics unchanged) |
| Fourth freeze commit (current) | 6197b85f175a21ebdec512f0312929fa67c4556c, 2026-12-05T09:46:53Z |
| Post-lock change (after all 188 ratings and the comparison) | review fix: at start-up the app no longer rewrites outputs/ once AUDIT_LOCKED.json exists (a save already committed to the database is still exported), so a fresh checkout cannot replace the final responses with an empty export; no response, case or metric changed |
| Reason for fourth freeze | code review: the OPPOSITE_CARRIAGEWAY definition was narrower than the earlier taxonomy it is mapped from (CROSS_CARRIAGEWAY: another carriageway of the same or a parallel road, including slip and frontage roads); the Japanese and English definitions were widened to that scope |
| Human ratings before the current freeze | none (history 0 rows) |
| Branch | devin/1796462359-sg-human-audit-app |
| Fixed seed | 20261206 (unchanged) |
| Cases, panels, manifest, randomization | 188; unchanged across all freezes |
| Tests at freeze | 17/17 passed (tests/test_human_geometry_audit_app.py) |
| Integrity audit at freeze | PASS |
| UI blinding audit at freeze | PASS |
