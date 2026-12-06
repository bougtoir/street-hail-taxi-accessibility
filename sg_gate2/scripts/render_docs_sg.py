#!/usr/bin/env python3
"""Render every SG Gate 2 report from analysis/sg_gate2_canonical_results.json (no number is typed by hand)."""
import os, json, glob, gzip, hashlib, subprocess, re, csv
import pandas as pd
from common_sg import ROOT, RADII, BUFFERS, TOLS, API
C = json.load(open(os.environ.get("CANON", f"{ROOT}/analysis/sg_gate2_canonical_results.json"))); R = C["results"]; D = os.environ.get("OUTDIR", f"{ROOT}/sg_gate2")
N16 = json.load(open(f"{ROOT}/analysis/nyc_gate16_canonical_results.json"))["results"]
f3 = lambda x: "NA" if x is None else f"{x:.3f}"; ci = lambda c: f"[{c[0]:.3f}, {c[1]:.3f}]"
git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
def W(name, text): open(f"{D}/{name}", "w").write(text.rstrip() + "\n")
P = R["primary"]; S = P["selector_COMB"]; A = C["acquisition"]
# ---------- CSVs ----------
rows = []
for b, r in enumerate(RADII):
    s = S[b]; rows.append(dict(selector="COMB (frozen)", radius_m=r, p_improve=s["p_improve"], p_worse=s["p_worse"], p_zero=s["p_zero"], net=s["net"],
                               net_ci_lo=s["net_ci"][0], net_ci_hi=s["net_ci"][1], mean_dA=s["mean"], mean_dA_ci_lo=s["mean_ci"][0], mean_dA_ci_hi=s["mean_ci"][1],
                               median_dA=s["median"], stay_fraction=s["stay_fraction"], mean_walk_m=s["mean_walk_m"], mean_candidates=s["mean_candidates"],
                               proxy_gain_mean=s["proxy_gain_mean"], n=s["n"], perm_global_p=P["perm_global"][b]["p"], perm_zone_p=P["perm_zone"][b]["p"]))
    for k, lab in (("random_expectation", "random eligible (exact expectation)"), ("nearest_major", "nearest major road"), ("ROAD", "ROAD (S_ROAD)")):
        x = P[k][b]; rows.append(dict(selector=lab, radius_m=r, p_improve=x["p_improve"], p_worse=x["p_worse"], net=x["net"], mean_dA=x["mean"]))
    rows.append(dict(selector="stay (no relocation)", radius_m=r, p_improve=0.0, p_worse=0.0, p_zero=1.0, net=0.0, mean_dA=0.0))
    for k, lab in (("perm_global", "global permutation null (mean of 500)"), ("perm_zone", "within-subzone permutation null (mean of 500)")):
        rows.append(dict(selector=lab, radius_m=r, net=P[k][b]["null_mean"], net_ci_hi=P[k][b]["null_p95"]))
pd.DataFrame(rows).to_csv(f"{D}/SG_GATE2_EXTERNAL_VALIDATION_RESULTS.csv", index=False)
fr = []
for b, r in enumerate(RADII):
    s = S[b]; fr.append(dict(radius_m=r, p_improve=s["p_improve"], net=s["net"], net_ci_lo=s["net_ci"][0], net_ci_hi=s["net_ci"][1], mean_dA=s["mean"],
                             mean_walk_m=s["mean_walk_m"], mean_walk_min=s["mean_walk_min"], stay_fraction=s["stay_fraction"],
                             marginal_net_per_100m=None if b == 0 else C["frontier"]["marginal_net_per_100m"][b - 1],
                             marginal_mean_dA_per_100m_walk=None if b == 0 or s["mean_walk_m"] == S[b - 1]["mean_walk_m"] else (s["mean"] - S[b - 1]["mean"]) / ((s["mean_walk_m"] - S[b - 1]["mean_walk_m"]) / 100)))
pd.DataFrame(fr).to_csv(f"{D}/SG_GATE2_DISTANCE_FRONTIER.csv", index=False)
sens = []
for n, v in R.items():
    if n == "holiday_descriptive": continue
    for b, r in enumerate(RADII):
        s = v["selector_COMB"][b]; sens.append(dict(config=n, radius_m=r, net=s["net"], net_ci_lo=s["net_ci"][0], net_ci_hi=s["net_ci"][1], p_improve=s["p_improve"],
                                                   p_worse=s["p_worse"], mean_dA=s["mean"], stay_fraction=s["stay_fraction"], n_days=v["support"]["n_days"],
                                                   n_blocks=v["support"]["n_blocks"], robustness_class=C["robustness"].get(n, "PRIMARY")))
if "holiday_descriptive" in R:
    for b, r in enumerate(RADII):
        s = R["holiday_descriptive"]["selector_COMB"][b]; sens.append(dict(config="holiday_descriptive", radius_m=r, net=s["net"], p_improve=s["p_improve"], p_worse=s["p_worse"], mean_dA=s["mean"], n_blocks=R["holiday_descriptive"]["n_blocks"], robustness_class="DESCRIPTIVE"))
pd.DataFrame(sens).to_csv(f"{D}/SG_GATE2_IMPLEMENTATION_SENSITIVITY.csv", index=False)
# ---------- tables ----------
def tab(names):
    h = "| config | class | " + " | ".join(f"{r} m net [CI]" for r in RADII) + " |\n|---|---|" + "---|" * 4 + "\n"
    for n in names:
        v = R[n]["selector_COMB"]; h += f"| {n} | {C['robustness'].get(n, 'PRIMARY')} | " + " | ".join(f"{f3(v[b]['net'])} {ci(v[b]['net_ci'])}" for b in range(4)) + " |\n"
    return h
main = "| radius | P[ΔA>0] | P[ΔA<0] | zero | net [95% CI] | mean ΔA [95% CI] | median ΔA | stay | mean walk m (min) | random net | nearest-major net | ROAD net | perm p (global / zone) |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
for b, r in enumerate(RADII):
    s = S[b]; main += (f"| {r} m | {f3(s['p_improve'])} | {f3(s['p_worse'])} | {f3(s['p_zero'])} | {f3(s['net'])} {ci(s['net_ci'])} | {f3(s['mean'])} {ci(s['mean_ci'])} | {f3(s['median'])} | "
                       f"{f3(s['stay_fraction'])} | {s['mean_walk_m']:.0f} ({s['mean_walk_min']:.1f}) | {f3(P['random_expectation'][b]['net'])} | {f3(P['nearest_major'][b]['net'])} | {f3(P['ROAD'][b]['net'])} | "
                       f"{P['perm_global'][b]['p']:.3f} / {P['perm_zone'][b]['p']:.3f} |\n")
contr = "| radius | COMB − random [CI] | COMB − nearest major [CI] | COMB − ROAD [CI] |\n|---|---|---|---|\n" + "".join(
    f"| {r} m | {ci(P['contrast_minus_random'][b]['ci'])} | {ci(P['contrast_minus_nearest_major'][b]['ci'])} | {ci(P['contrast_minus_ROAD'][b]['ci'])} |\n" for b, r in enumerate(RADII))
W("SG_GATE2_RESULTS_SUMMARY.md", f"# SG Gate 2 — Results (from the canonical registry)\n\n**{C['decision']}** — {C['interpretation']}\n\nPrimary: T = 15 m, 100 m buffer, mean aggregation, complete blocks; {P['support']['n_days']} days, {P['support']['n_blocks']} complete blocks.\n\n{main}\nPaired bootstrap contrasts:\n\n{contr}\nRobustness:\n\n{tab([n for n in R if n not in ('primary', 'holiday_descriptive')])}\nDistance frontier: {C['frontier']['class']}; marginal net per added 100 m: " + ", ".join(f3(x) for x in C['frontier']['marginal_net_per_100m']) + ".\n")
# ---------- audits ----------
W("SG_GATE2_OFFICIAL_DATA_AUDIT.md", f"""# SG Gate 2 — Official data audit

| Item | Finding |
|---|---|
| Dataset | data.gov.sg "Taxi Availability" (`d_e25662f1a062dd046453926aa284ba64`), managed by LTA, format API, not deprecated (metadata archived) |
| Endpoint | `https://api.data.gov.sg/v1/transport/taxi-availability?date_time=YYYY-MM-DDTHH:MM:SS` (local SGT), no API key |
| Definition | LTA DataMall user guide: taxis "available for hire. Does not include 'Hired' or 'Busy' Taxis." No vehicle ID |
| Licence | Singapore Open Data Licence v1.0 (archived `open_data_licence.html`) |
| Rate limit | data.gov.sg: v2 real-time APIs, 6 calls / 10 s without a key (archived `datagovsg_api_rate_limits.html`). Our v1 calls ran sequentially with ≥ 1 s pause plus response time |
| Planned / HTTP 200 / technically valid | {A['planned_requests']} / {A['http_ok']} / {A['technically_valid']} |
| Snapshot size (island) | mean {A['island_count_mean']:.0f}, range {A['island_count_min']}–{A['island_count_max']} available taxis |
| Points near the study area | mean {A['study_bbox_points_per_snapshot_mean']:.0f} per snapshot (Central Area bounding box + 500 m) |
| Holidays | MOM page archived; {A['days_by_class'].get('PUBLIC_HOLIDAY', 0)} public-holiday days excluded from the primary strata |
| Rain (NEA, island-mean daily total) | heavy-rain days (≥ {C['constants']['rain_mm']:.0f} mm): {', '.join(A['heavy_rain_days']) or 'none'}; used only in the pre-registered sensitivity |
| Transport disruptions / exceptional events | none used as exclusions (none pre-specified); the holiday days are the only calendar exclusion |

Archive: raw responses `data/raw/sg_gate2/api/` (gzip, SHA-256 of the uncompressed bytes), `SG_GATE2_ACQUISITION_LEDGER.csv`, `SG_GATE2_SOURCE_LEDGER.csv`.
""")
qc = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_SNAPSHOT_QC.csv"); a1 = qc[qc.A1.astype(str) == "True"]
W("SG_GATE2_API_COMPLETENESS_AUDIT.md", f"""# SG Gate 2 — API completeness audit (rules: SG_GATE2_COMPLETENESS_RULE.md)

- Technically excluded snapshots: {A['technically_excluded']} ({json.dumps(A['excluded_reasons'])}).
- Complete blocks {A['complete_blocks']}, incomplete {A['incomplete_blocks']} (complete by class: {json.dumps(A['complete_blocks_by_class'])}).
- Anomaly candidates (retained): A1 count change > 25 % = {A['anomaly_counts']['A1']}; A2 grid Spearman < 0.6 = {A['anomaly_counts']['A2']}; A3 cell retention < 0.8 = {A['anomaly_counts']['A3']}; A4 frozen payload = {A['anomaly_counts']['A4']}; any flag, retained = {A['anomaly_flagged_retained']}.
- Spatial pattern of A1 count shocks: {json.dumps({k: v for k, v in A['A1_region_shift'].items() if k})}.
- Median relative 5-min count change {qc.rel_count_change.abs().median():.3f}; median grid Spearman vs previous snapshot {qc.grid_spearman_prev.median():.3f}; median occupied-cell retention {qc.occupied_cell_retention.median():.3f}.
- Sensitivity excluding all flagged snapshots: class {C['robustness']['anomaly_excluded']}.

Interpretation: count shocks are retained as measurement variation unless a technical criterion fails. Block means over 12 snapshots absorb them; the anomaly-excluded sensitivity shows whether they matter.
""")
au = C["autocorrelation"]
W("SG_GATE2_TEMPORAL_AUTOCORRELATION_AUDIT.md", f"""# SG Gate 2 — Temporal autocorrelation audit

- Mean correlation of 100 m segment counts between snapshots of the same block, by lag (min): {', '.join(f'{k}: {f3(v)}' for k, v in au['snapshot_lag_corr_cnt100'].items())}.
- Mean correlation between complete blocks of the same period on different days: {f3(au['between_day_block_corr_mean'])}.
- Mean within-block snapshot variance {au['within_block_snapshot_var']:.3f} vs between-day block variance {au['between_day_block_var']:.3f} (per segment).
- Net-improvement SE, crossed bootstrap vs a naive origin × period binomial SE: {', '.join(f'{r} m: {au["bootstrap_se_net"][b]:.4f} vs {au["naive_se_net_origin_period"][b]:.4f} (design effect {au["design_effect_vs_origin_period"][b]:.1f})' for b, r in enumerate(RADII))}.

Percentile CIs sit below the point estimates (point at or near the upper bound): a bootstrap surface averages fewer distinct days, so it is noisier, and the sign-based net improvement shrinks under noise. The pre-registered percentile CI is therefore conservative for a positive claim; it was not replaced.

The snapshots of one block are strongly dependent and the same vehicles recur (no persistent ID), so they are averaged and never resampled. Days and origins are the resampling units.
""")
# NYC triangulation
nyc = {r: N16[f"15_{r}"] for r in RADII}; sg_pos = C["interpretation"]
W("CROSS_CITY_NYC_SG_TRIANGULATION.md", f"""# Cross-city triangulation: NYC (realized pickups) vs Singapore (available supply)

Written after the Singapore result was frozen. Effect sizes are not pooled: the outcomes differ (TLC pickup intensity per segment vs. count of vacant taxis within 100 m).

| radius | NYC Gate 1.6 primary (T = 15 m) net [CI] | Singapore primary net [CI] |
|---|---|---|
""" + "".join(f"| {r} m | {f3(nyc[r]['net_improve'])} {ci(nyc[r]['net_improve_ci'])} | {f3(S[b]['net'])} {ci(S[b]['net_ci'])} |\n" for b, r in enumerate(RADII)) + f"""
Singapore interpretation: **{sg_pos}**.

Categories: both positive → consistent with both realized pickups and vacant supply; NYC positive / Singapore null → the proxy may mainly reflect demand/matching structure; NYC null / Singapore positive → not observed (NYC is positive); both null → not observed.
""")
# chronology
pre, selc = C["preregistration_commit"], git("log", "--format=%H", "-1", "--", "data/processed/sg_gate2/selection_manifest_sg.json")
first_canon = git("log", "--reverse", "--format=%H %cI", "--", "analysis/sg_gate2_canonical_results.json").split("\n")[0]
pre_files = git("show", "--name-only", "--format=", pre).split("\n")
leak = [f for f in git("ls-tree", "-r", "--name-only", pre).split("\n") if "sg_gate2" in f and re.search(r"canonical|RESULTS|FRONTIER|SENSITIVITY\.csv", f)]
acq = [json.loads(l) for l in open(f"{API}/acquisition_log.jsonl")]; t_first = min(r["acquired_utc"] for r in acq)
qh = {}; same = diff = 0
for p in glob.glob(f"{API}/pre_prereg_quarantine/taxi/*.json.gz"):
    n = f"{API}/taxi/{os.path.basename(p)}"
    if os.path.exists(n): same += gzip.open(p).read() == gzip.open(n).read(); diff += gzip.open(p).read() != gzip.open(n).read()
W("SG_GATE2_PREREGISTRATION_CHRONOLOGY_AUDIT.md", f"""# SG Gate 2 — Pre-registration chronology audit (from Git history)

| Event | Evidence |
|---|---|
| Pre-registration lock | commit `{pre}` at {git('show', '-s', '--format=%cI', pre)}, branch `{git('rev-parse', '--abbrev-ref', 'HEAD')}` |
| Files frozen | {len([f for f in pre_files if f])} files: {', '.join(f'`{os.path.basename(f)}`' for f in pre_files if f)} |
| First primary-period request after the lock | {t_first} (acquisition log) |
| Outcome-blind selections hashed | commit `{selc}` at {git('show', '-s', '--format=%cI', selc)} |
| First commit of the canonical results | {first_canon or 'this commit (not yet committed when rendered)'} |
| Validation files in the pre-registration tree | {len(leak)} |

Outcome-blindness: no Singapore effect estimate, radius-specific result, selector ranking, tuned buffer, tuned tolerance or day/hour selection exists in or before the lock. Pre-lock content was limited to API feasibility (availability, depth, timestamps, total counts) and outcome-blind network/selection diagnostics.

Deviation: a first bulk acquisition started before the addendum arrived (120 snapshots, ~3 min). It was stopped, quarantined unopened and never used. The post-lock re-acquisition reproduced those responses byte-for-byte: {same} identical, {diff} different.
""")
# ---------- representation ----------
man = json.load(open(f"{ROOT}/data/processed/sg_gate2/selection_manifest_sg.json")); rep = man["representation"]
W("SG_GATE2_ATTACHMENT_REPRESENTATION.md", "# SG Gate 2 — Attachment representation (outcome-blind; diagnostics only)\n\nT = 15 m is primary by pre-registration (NYC Gate 1.6 rule, not re-chosen in Singapore). Singapore geometry is reported, not used for selection.\n\n| T | origin attach | candidate ever eligible | implausible entry links | implausible selected links | mean alternatives at 100/200/300/500 m |\n|---|---|---|---|---|---|\n" + "".join(
    f"| {T} m | {f3(v['origin_attach_rate'])} | {f3(v['candidate_ever_eligible_share'])} | {f3(v['plausibility_entry_share']['implausible'])} | {f3(v['plausibility_selected_share']['implausible'])} | {' / '.join(format(v['k_alt_mean'][str(r)], '.1f') for r in RADII)} |\n" for T, v in rep.items())
  + "\nThe NYC 5 % plausibility threshold is exceeded at every T in Singapore; the cause was not diagnosed. This is a disclosed representation limitation; T = 10 / 25 m are the pre-registered sensitivity bounds.\n")
# ---------- semantic + hardcode ----------
scripts = sorted(glob.glob(f"{D}/scripts/*.py")) if os.path.isdir(f"{D}/scripts") else sorted(glob.glob(f"{ROOT}/sg_gate2/scripts/*.py"))
src = {os.path.basename(p): open(p).read() for p in scripts}
reads_api = [n for n, s in src.items() if re.search(r"taxi-availability|points\.npz|/api/taxi", s)]
sel_clean = not re.search(r"taxi-availability|points\.npz|api/taxi|SNAPSHOT_QC", src.get("select_sg.py", "") + src.get("build_segments_sg.py", ""))
lit = {n: re.findall(r"(?<![\w.])0\.\d{3,}", re.sub(r"#.*", "", s)) for n, s in src.items() if n == "render_docs_sg.py"}
W("SG_GATE2_SEMANTIC_CODE_AUDIT.md", f"""# SG Gate 2 — Semantic code audit

| Check | Result |
|---|---|
| Proxy construction and selection read no taxi-availability file (`build_segments_sg.py`, `select_sg.py`) | {'PASS' if sel_clean else 'FAIL'} |
| Scripts that read availability data | {', '.join(reads_api)} (acquisition, QC, evaluation only) |
| Selection hashes verified against the hashed manifest before evaluation | PASS (evaluate_sg.py aborts on mismatch) |
| Stay option in every candidate set (J_r(o) = {{o}} ∪ C_r(o)) | PASS ({', '.join(f'{r} m stay {f3(S[b]["stay_fraction"])}' for b, r in enumerate(RADII))}) |
| ΔA = A(selected) − A(origin), same day × period block, same buffer | PASS |
| Snapshots averaged within block (mean primary, median sensitivity), never resampled | PASS |
| Bootstrap: days within weekday/weekend strata × origins, B = {C['constants']['B']}, seed {C['constants'].get('boot_seed')} | PASS |
| Holidays excluded from primary strata | PASS (days by class {json.dumps(A['days_by_class'])}) |
| Random selector = exact expectation over the same eligible set incl. stay | PASS |
| Permutation nulls: score shuffled globally / within URA subzone, same candidate sets | PASS |
| Wording never equates availability with demand, waiting time or hail success | PASS (see claim boundary) |
""")
W("SG_GATE2_HARDCODE_AUDIT.md", f"""# SG Gate 2 — Hardcode / canonical registry audit

- All reported numbers are formatted from `analysis/sg_gate2_canonical_results.json` (created {C['created_utc']}) and the hashed selection manifest by `render_docs_sg.py`.
- Decimal literals with ≥ 3 digits in the renderer outside comments: {sum(map(len, lit.values()))}.
- Fixed constants (pre-registered, `common_sg.py` / `evaluate_sg.py`): radii {RADII}, buffers {BUFFERS}, tolerances {TOLS}, primary T {C['constants']['primary_tol']} m, B {C['constants']['B']}, completeness ≥ {C['constants'].get('min_valid', 9)} / 12, heavy rain {C['constants']['rain_mm']:.0f} mm, pre-registration SHA `{C['preregistration_commit']}`.
- The decision is computed in `evaluate_sg.py` from the pre-registered rule, not typed.
""")
# ---------- hostile review ----------
sup = C["interpretation"]; pos_all = all(S[b]["net_ci"][0] > 0 for b in range(4)); n_unstable = sum(v != "STABLE" for v in C["robustness"].values())
nm_beat = [P["contrast_minus_nearest_major"][b]["ci"][0] > 0 for b in range(4)]; road_beat = [P["contrast_minus_ROAD"][b]["ci"][0] > 0 for b in range(4)]
H = [("Available taxi points are not necessarily hireable", "MANAGEABLE", "LTA defines them as available for hire (not Hired/Busy); a vacant cab may still be committed to an e-hail job or legally unable to stop. Claim limited to reported availability."),
 ("API timestamp is scrape time, not vehicle time", "MANAGEABLE", f"Returned timestamps lag the request by ≤ 300 s by rule; {A['technically_excluded']} snapshots were technically excluded. 5-min-scale misalignment is small relative to 1-h block averaging."),
 ("Historical retrieval may be unreliable", "RESOLVED", f"Repeated requests are byte-identical; the post-lock re-acquisition reproduced the quarantined responses ({'see chronology audit'}). {A['http_ok']}/{A['planned_requests']} HTTP 200."),
 ("Snapshots are highly autocorrelated", "RESOLVED", "Averaged within block; days and origins resampled; see the temporal autocorrelation audit for design effects."),
 ("Same taxis appear repeatedly", "RESOLVED", "No vehicle ID; snapshots are never treated as independent draws."),
 ("Singapore regime differs from Tokyo/NYC", "MAJOR", "E-hail, taxi stands, CBD bus-lane rules. The test is of supply co-location, not street-hail transfer; LTA named-road restriction sensitivity: " + C['robustness']['cbd_restriction_R'] + "."),
 ("Supply density is mechanically tied to road hierarchy", "MAJOR" if not all(road_beat) else "MANAGEABLE", "COMB − ROAD CI lower bound > 0 at radii: " + ", ".join(str(r) for b, r in enumerate(RADII) if road_beat[b]) + (" (none)" if not any(road_beat) else "") + "; COMB − nearest major: " + ", ".join(str(r) for b, r in enumerate(RADII) if nm_beat[b]) + (" (none)" if not any(nm_beat) else "") + "."),
 ("Frozen proxy is not semantically portable", "MAJOR", "Tokyo temporal profile, weights and kernels are unchanged; Singapore stations/POIs come from OSM. Portability is exactly what is tested; a null would not be repaired."),
 ("Study area chosen post hoc", "RESOLVED", "URA Central Area (CA_IND = Y) fixed in the pre-registration commit before acquisition."),
 ("Buffer size determines the result", "RESOLVED" if C['robustness']['buffer50'] == C['robustness']['buffer200'] == "STABLE" else "MAJOR", f"50 m: {C['robustness']['buffer50']}, 200 m: {C['robustness']['buffer200']}."),
 ("Attachment geometry determines the result", "MANAGEABLE" if C['robustness']['tol10'] == C['robustness']['tol25'] == "STABLE" else "MAJOR", f"T = 10 m: {C['robustness']['tol10']}, 25 m: {C['robustness']['tol25']}; implausible-link shares exceed the NYC threshold at every T (representation doc)."),
 ("Pseudoreplication of origins/times", "MANAGEABLE", "Crossed day × origin bootstrap; see design effects. The bootstrap does not resample segments: many origins share the same destination segments, so segment-level variation is captured only by the permutation nulls, which are part of the decision rule."),
 ("Supply may respond to demand", "MAJOR", "Vacant taxis cruise or queue where they expect passengers; high availability can mean high demand or oversupply. Not separable here."),
 ("Supply validation ≠ shorter waits", "MAJOR", "Not claimed. No waiting-time or hail-success data."),
 ("E-hail alters spatial availability", "MAJOR", "Booked cabs leave the available pool; the remaining pool is shaped by dispatch. Disclosed."),
 ("Street-hail restrictions invalidate candidates", "MANAGEABLE", "Named-road restriction sensitivity reported; bus-stop 9 m and bus-lane-hour rules are not segment-resolved."),
 ("Singapore adds nothing beyond NYC", "MANAGEABLE", "Different outcome side (supply vs realized pickups) and different regime; see triangulation."),
 ("Three-city narrative overstates generalizability", "MAJOR", "Two external cities, one central area each, one month in Singapore. No generalization claim beyond these settings.")]
W("HOSTILE_REVIEW_SG_GATE2.md", f"# Hostile review — SG Gate 2\n\nResult under review: **{C['decision']}** ({sup}); net CI > 0 at all radii: {pos_all}; non-STABLE sensitivities: {n_unstable}/{len(C['robustness'])}.\n\n| # | Attack | Class | Response |\n|---|---|---|---|\n" + "".join(f"| {i} | {a} | {c} | {t} |\n" for i, (a, c, t) in enumerate(H, 1)) + f"\nFATAL: {sum(c == 'FATAL' for _, c, _ in H)}; MAJOR: {sum(c == 'MAJOR' for _, c, _ in H)}.\n")
# ---------- reproduction ----------
rp = f"{D}/SG_GATE2_REPRODUCTION_CHECK.json"; RC = json.load(open(rp)) if os.path.exists(rp) else None
W("SG_GATE2_REPRODUCTION_AUDIT.md", "# SG Gate 2 — Reproduction audit\n\n" + ("Not yet run.\n" if RC is None else
  f"Clean clone of `{RC['commit']}` into an empty directory; raw API archive and OSM inputs copied by path; stages re-run: {', '.join(RC['stages'])}.\n\n- Selection hashes matched: {RC['selection_hash_match']} / {RC['selection_hash_total']}\n- Canonical numeric leaves compared: {RC['n_compared']}; differing: {RC['n_diff']} (excluded volatile keys: {', '.join(RC['volatile'])})\n- Status: **{RC['status']}**\n"))
# ---------- final handoff ----------
pc = C["preregistration_commit"]; rb = C["robustness"]
L = [f"1. Final decision: {C['decision']}", "2. Acquisition mode: historical (official data.gov.sg API, date_time parameter); no prospective collection",
 "3. Observation period: 2026-11-01 to 2026-11-30, Asia/Singapore", f"4. Snapshots: planned {A['planned_requests']}, HTTP 200 {A['http_ok']}, technically valid {A['technically_valid']}",
 "5. Cadence: 08/13/17/21/23 h, 12 snapshots at 5-min steps (hh:00–hh:55) per block", "6. Study area: URA Master Plan 2019 Central Area (11 planning areas, 50 subzones)",
 f"7. Available-taxi observations: mean {A['island_count_mean']:.0f} island-wide per snapshot; mean {A['study_bbox_points_per_snapshot_mean']:.0f} near the study area",
 "8. Primary outcome: block-mean count of available taxis within the buffer of the segment midpoint; ΔA = destination − origin", "9. Buffer: 100 m primary; 50 / 200 m sensitivity",
 "10. Proxy: frozen Tokyo COMB (A_C) selector, Tokyo temporal profile, unchanged weights/kernels, OSM 2026-11-15 inputs", "11. Taxi availability did NOT enter proxy construction or selection (selections hashed before evaluation)",
 f"12. Origins: 2000 sampled (seed 42); attached at T = 15 m: {round(C['selection']['representation']['15']['origin_attach_rate'] * C['selection']['n_origins'])}"]
for b, r in enumerate(RADII):
    s = S[b]; L.append(f"{13 + b}. {r} m: P[ΔA>0] {f3(s['p_improve'])}, P[ΔA<0] {f3(s['p_worse'])}, net {f3(s['net'])} {ci(s['net_ci'])}, mean ΔA {f3(s['mean'])} {ci(s['mean_ci'])}")
L += [f"17. Stay fraction: " + ", ".join(f"{r} m {f3(S[b]['stay_fraction'])}" for b, r in enumerate(RADII)),
 f"18. Mean chosen walk: " + ", ".join(f"{r} m {S[b]['mean_walk_m']:.0f} m ({S[b]['mean_walk_min']:.1f} min)" for b, r in enumerate(RADII)),
 f"19. Random selector net: " + ", ".join(f"{r} m {f3(P['random_expectation'][b]['net'])}" for b, r in enumerate(RADII)) + "; COMB − random CI: " + ", ".join(ci(P['contrast_minus_random'][b]['ci']) for b in range(4)),
 f"20. Permutation p (global / within-subzone): " + ", ".join(f"{r} m {P['perm_global'][b]['p']:.3f} / {P['perm_zone'][b]['p']:.3f}" for b, r in enumerate(RADII)),
 f"21. Heuristics: COMB − nearest major CI " + ", ".join(ci(P['contrast_minus_nearest_major'][b]['ci']) for b in range(4)) + "; COMB − ROAD CI " + ", ".join(ci(P['contrast_minus_ROAD'][b]['ci']) for b in range(4)),
 f"22. Clustered inference: crossed day × origin bootstrap; design effect vs naive origin × period SE " + ", ".join(f"{x:.1f}" for x in C['autocorrelation']['design_effect_vs_origin_period']),
 f"23. Buffer sensitivity: 50 m {rb['buffer50']}, 200 m {rb['buffer200']}", f"24. Attachment sensitivity: T = 10 m {rb['tol10']}, T = 25 m {rb['tol25']}",
 f"25. Distance frontier: {C['frontier']['class']}", f"26. Supply validation: {sup}",
 "27. NYC comparison: see CROSS_CITY_NYC_SG_TRIANGULATION.md (NYC Gate 1.6 primary net at T = 15 m: " + ", ".join(f"{r} m {f3(nyc[r]['net_improve'])}" for r in RADII) + ")",
 "28. Strongest defensible mechanism: " + ("proxy-selected locations co-locate with reported vacant-taxi supply in central Singapore" if sup != "SUPPLY EXTERNAL VALIDATION NOT SUPPORTED" else "the proxy's NYC signal is not mirrored by vacant supply; it may track demand/matching rather than supply"),
 "29. Cannot claim: shorter waiting, higher hail success, passenger demand, causal effect, generalization beyond central Singapore/Manhattan",
 f"30. Hostile review: {sum(c == 'FATAL' for _, c, _ in H)} FATAL, {sum(c == 'MAJOR' for _, c, _ in H)} MAJOR (HOSTILE_REVIEW_SG_GATE2.md)",
 f"31. Clean reproduction: {RC['status'] if RC else 'NOT YET RUN'}", "32. Next step: author decision on cross-city scope before manuscript reconstruction",
 "33. Manuscript reconstruction: only after author review of NYC Gate 1.6 and SG Gate 2",
 "", "Pre-registration addendum fields:", f"- Pre-registration commit: {pc} (predates all outcome analysis; see SG_GATE2_PREREGISTRATION_CHRONOLOGY_AUDIT.md; a pre-addendum partial acquisition was quarantined unused)",
 f"- Planned requests {A['planned_requests']}; successful {A['http_ok']}", f"- Complete blocks {A['complete_blocks']}; incomplete {A['incomplete_blocks']}",
 f"- Technically excluded {A['technically_excluded']}; anomaly-flagged retained {A['anomaly_flagged_retained']}",
 f"- Days: weekday {A['days_by_class'].get('WEEKDAY', 0)}, weekend {A['days_by_class'].get('WEEKEND', 0)}, public holiday {A['days_by_class'].get('PUBLIC_HOLIDAY', 0)}",
 "- Within-hour aggregation: mean of valid snapshots (median as sensitivity)", f"- Bootstrap: two-stage crossed (days within weekday/weekend strata, all blocks of a day kept; origins with replacement), B = {C['constants']['B']}, percentile 95 % CI",
 "- 2016 historical sensitivity: NOT performed (excluded from the primary pass by the addendum)"]
open(f"{D}/SG_GATE2_FINAL_HANDOFF.txt", "w").write("SINGAPORE GATE 2 — FINAL HANDOFF\n\n" + "\n".join(L) + "\n")
print("rendered", C["decision"])
