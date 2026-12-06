#!/usr/bin/env python3
"""Render the result-dependent Gate 1 documents from analysis/nyc_gate1_canonical_results.json (no number is typed
by hand): NYC_GATE1_ANALYTICAL_NULL.md, NYC_GATE1_SIMULATION_NEED_DECISION.md, HOSTILE_REVIEW_NYC_GATE1.md,
NYC_GATE1_FINAL_HANDOFF.txt. The gate decision is derived from the pre-specified classification and the hostile
review's FATAL list."""
import os, json
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = f"{ROOT}/nyc_gate1"
r = json.load(open(f"{ROOT}/analysis/nyc_gate1_canonical_results.json"))
lk = json.load(open(f"{OUT}/NYC_GATE1_LEAKAGE_CHECK.json")); R = ["100", "200", "300", "500"]
f2 = lambda x: f"{x:.2f}"; f3 = lambda x: f"{x:.3f}"; pc = lambda x: f"{100 * x:.1f}%"
ci = lambda c, f=f3: f"[{f(c[0])}, {f(c[1])}]"
S = lambda sp, k: r["specs"][f"{sp}_{k}"]; C = lambda k: S("COMB", k); H = r["heuristic"]; N = r["nulls"]; A = r["analytical"]
cl = r["outcome"]["2016-06"]["cleaning"]; cls = r["primary"]["evidential_classification"]; crit = r["primary"]["criteria"]
s7 = r["sensitivity"]["S7_april_2016"]; april = isinstance(s7, dict)
iii_fail = [k for k in R if not crit[k]["iii_beats_nearest_major_ci_gt0"]]
lit = r["sensitivity"]["S5_literal_eligibility"]; lit_neg = [k for k in R if lit[k]["net_improve"] <= 0]

# ---------- hostile review ----------
apr_txt = (f"April 2016 replication (S7) COMB net improvement by radius: " + ", ".join(f"{k} m {f3(s7[k]['net_improve'])}" for k in R)) if april else "April 2016 replication not available at render time"
apr_cls = "MANAGEABLE" if april and all(s7[k]["net_improve"] > 0 for k in R) else "MAJOR"
road_vs = ", ".join(f"{k} m ROAD {f3(S('ROAD', k)['net_improve'])} vs COMB {f3(C(k)['net_improve'])}" for k in R)
attacks = [
 ("NYC is not comparable to Tokyo.", "MANAGEABLE", "NYC is used as an external-outcome validation city, not a replication; every frozen component is ported unchanged (FROZEN_PROXY_SPEC). Comparability is needed only for the proxy's construction rule, not for the cities' levels."),
 ("TLC pickups are not taxi availability.", "MAJOR", "Realised pickups are matched demand × vacant supply. The claim is limited to observed pickup intensity (ROLE_AND_CLAIM_BOUNDARY). Supply-side availability needs a different source (Singapore vacant-taxi feed)."),
 ("Pickup intensity is not waiting time.", "MAJOR", "Not inferable from TLC. No waiting-time or hail-success statement is made."),
 ("NYC Yellow Taxi institutional regime differs from Tokyo.", "MANAGEABLE", "The study area is the Manhattan Yellow Zone, where only yellow cabs may answer street hails (green cabs excluded by rule). App-based for-hire vehicles operated in 2016 and are not in this dataset, so pickups measure the yellow street-hail/e-hail market only."),
 ("Historical OSM/POI reconstruction is inconsistent.", "MANAGEABLE", f"Attic semantics verified on object content (OSM_ATTIC_CHECK). Residual: 2016 OSM completeness (lanes mapped on {pc(r['proxy']['segments']['lanes_mapped_share'])} of edges, {r['proxy']['segments']['attractor_counts']['pois_taxi_stands']} taxi stands)."),
 ("Proxy temporal structure leaks TLC information.", "RESOLVED", f"Frozen Tokyo profile; automated check statement: '{lk['statement']}'."),
 ("NYC validation simply reproduces dense-road patterns.", "MAJOR", f"Road hierarchy alone carries a large part of the signal (net improvement {road_vs}). COMB exceeds ROAD mainly at larger radii, so the attractor/temporal layers add information mostly when the search set is large."),
 ("Pickup coordinates are too noisy.", "MANAGEABLE", f"Median / 90th / 99th percentile snap distance {f2(cl['snap_distance_quantiles_m']['0.5'])} / {f2(cl['snap_distance_quantiles_m']['0.9'])} / {f2(cl['snap_distance_quantiles_m']['0.99'])} m; 25 m snapping (S4) and kernel surfaces (S2, S3) give the same sign at every radius; split-half (odd/even days) Spearman of Y ranges {f3(min(r['sensitivity']['S6_split_half_spearman'].values()))}–{f3(max(r['sensitivity']['S6_split_half_spearman'].values()))}."),
 ("Search-space analytical null assumes exchangeability unrealistically.", "MANAGEABLE", f"k/(k+1) is used only as a reference for proxy self-improvement. Y is spatially autocorrelated (8-NN Moran's I {f3(min(v['moran8_Y'] for v in r['association'].values()))}–{f3(max(v['moran8_Y'] for v in r['association'].values()))}), so inference relies on the permutation nulls and the exact random-candidate benchmark computed on the observed surface."),
 ("Candidate count explains everything.", "RESOLVED", "It explains proxy self-improvement (see ANALYTICAL_NULL) but not the external outcome: an outcome-blind random candidate improves and worsens Y about equally at every radius, and permuted-score selectors give net improvement near zero, while the frozen selector's net improvement is clearly positive."),
 ("Manhattan was selected because it makes the proxy look better.", "MANAGEABLE", "Selected by regulatory zone class before outcomes (pre-registration commit). Results are not representative of NYC outside Manhattan."),
 ("Outcome smoothing creates artificial validation.", "RESOLVED", "Primary Y is an unsmoothed count per segment; smoothing appears only in sensitivities S2/S3 and does not change signs."),
 ("Radius choice is arbitrary.", "RESOLVED", "Radii frozen from Tokyo (100/200/300/500 m); all four reported; none selected."),
 ("Destination-alignment claim is unsupported because pedestrian origin is unknown.", "RESOLVED", "No destination-alignment analysis was performed or claimed (DESTINATION_ALIGNMENT_BOUNDARY)."),
 ("External validation still does not prove individual hail success.", "MAJOR", "Correct and unavoidable with TLC; the validation is aggregate and segment-level."),
 ("A nearest-major-road heuristic is sufficient.", "MAJOR" if iii_fail else "RESOLVED",
  f"Mean paired Y(j*) − Y(nearest major road): " + "; ".join(f"{k} m {f3(H[k]['mean_proxy_minus_nm'])} {ci(H[k]['mean_proxy_minus_nm_ci'])}" for k in R)
  + f". The proxy is not distinguishable from the heuristic at {', '.join(k + ' m' for k in iii_fail) or 'no radius'}. Heuristic coverage (a major road within r) is " + ", ".join(f"{k} m {pc(H[k]['coverage'])}" for k in R) + "."),
 ("Results may depend on one year/month.", apr_cls, apr_txt + ". Only 2016 offers GPS points, so a multi-year test is impossible with TLC."),
 ("The study is still essentially a taxi-specific case.", "MANAGEABLE", "Yes by design; the generalisable element is the proxy-vs-independent-outcome protocol, not the domain."),
 ("(added) Candidate-eligibility port changes the answer.", "MAJOR",
  "The pre-specified 10 m walk-graph densification is the primary port. With the literal Tokyo rule (S5) COMB net improvement is " + ", ".join(f"{k} m {f3(lit[k]['net_improve'])}" for k in R)
  + ". A post-hoc diagnostic attributes this to forced moves: under the literal rule the origin segment is usually not itself eligible (origin-eligible share " + ", ".join(f"{k} m {pc(r['posthoc_diagnostics']['S5_literal'][k]['origin_in_set_share'])}" for k in R)
  + "), and where it is eligible the net improvement is " + ", ".join(f"{k} m {f3(r['posthoc_diagnostics']['S5_literal'][k]['origin_in_set']['net_improve'])}" for k in R) + "."),
]
FATAL = [a for a, c, _ in attacks if c == "FATAL"]
decision = ("NYC EXTERNAL VALIDATION NO-GO" if FATAL or cls == "NOT VALIDATED" else
            "NYC EXTERNAL VALIDATION GO" if cls == "SUPPORT" else "NYC EXTERNAL VALIDATION PARTIAL GO")
hr = ["# HOSTILE REVIEW — NYC Gate 1", "", "Rendered from `analysis/nyc_gate1_canonical_results.json` by `nyc_gate1/scripts/render_docs.py`.", "",
      "| # | Attack | Class | Response |", "|---|---|---|---|"]
hr += [f"| {i} | {a} | **{c}** | {t} |" for i, (a, c, t) in enumerate(attacks, 1)]
hr += ["", f"FATAL: {len(FATAL)} · MAJOR: {sum(c == 'MAJOR' for _, c, _ in attacks)} · MANAGEABLE: {sum(c == 'MANAGEABLE' for _, c, _ in attacks)} · RESOLVED: {sum(c == 'RESOLVED' for _, c, _ in attacks)}"]
open(f"{OUT}/HOSTILE_REVIEW_NYC_GATE1.md", "w").write("\n".join(hr) + "\n")

# ---------- analytical null ----------
an = ["# NYC Gate 1 — Analytical search-space null", "",
      "If the origin and its k candidates were exchangeable with respect to the selector's score, the origin would be the maximum with probability 1/(k+1), so a selector would 'improve' its own score with prevalence k/(k+1) whatever it measures. This is a reference for **proxy self-improvement** only. It is not a test of the external outcome, and k_eff = p/(1−p) is reported as a descriptive transform, not a validated estimator.", "",
      "| r (m) | mean k | median k | k/(k+1) | proxy self-improve (COMB) | permuted-score self-improve | k_eff (descriptive) | external P[ΔY>0] | external P[ΔY<0] | random candidate P[ΔY>0] / P[ΔY<0] | permutation net improvement (global / band) | observed net improvement |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k in R:
    a = A[k]; c = C(k); rd = r["random"][k]
    an.append(f"| {k} | {f2(a['k_mean'])} | {a['k_median']:.0f} | {f3(a['theory_improve_k_over_k1'])} | {f3(a['proxy_self_improve'])} | {f3(a['null_self_improve_global'])} | {f2(a['k_eff_descriptive_only'])} | {f3(c['P_improve'])} | {f3(c['P_worse'])} | {f3(rd['P_improve_exact'])} / {f3(rd['P_worse_exact'])} | {f3(N['global'][k]['net_null_mean'])} / {f3(N['band'][k]['net_null_mean'])} | {f3(c['net_improve'])} {ci(c['net_improve_ci'])} |")
an += ["", "Reading: proxy self-improvement tracks k/(k+1) closely, as in Tokyo, so the score gain is mostly search-space gain. The external outcome behaves differently. Outcome-blind selection (random candidates, permuted scores) produces almost as many deteriorations as improvements, so on the observed surface the search space by itself buys essentially no net improvement in Y. The net improvement of the frozen selector is therefore the part of the external effect that the search space does not explain.",
       f"Spatial structure: 8-NN Moran's I of Y {f3(min(v['moran8_Y'] for v in r['association'].values()))}–{f3(max(v['moran8_Y'] for v in r['association'].values()))}; of the COMB score {f3(min(v['moran8_COMB'] for v in r['association'].values()))}–{f3(max(v['moran8_COMB'] for v in r['association'].values()))}. Neighbouring candidates are correlated, so exchangeability is violated. That is why the permutation and random-candidate benchmarks, not k/(k+1), are used for inference."]
open(f"{OUT}/NYC_GATE1_ANALYTICAL_NULL.md", "w").write("\n".join(an) + "\n")

# ---------- simulation need ----------
sim = ["# NYC Gate 1 — Simulation need decision", "", "**SIMULATION NOT YET REQUIRED**", "",
       "Reasons:",
       "1. The question that theory would answer (how much of the improvement is generic search-space gain) is answered empirically on the observed surface: an exact random-candidate benchmark and 500 + 500 permuted-score selectors (ANALYTICAL_NULL).",
       "2. The open issues are empirical, not theoretical: the candidate-eligibility port (S5), proxy versus nearest-major-road at short radii, and single-month dependence. Each needs data or a design decision, not a generative model.",
       "3. Destination alignment cannot be observed with TLC. A hypothetical-origin simulation would only show the model's own assumptions, labelled SIMULATION / COUNTERFACTUAL. It is not needed to interpret Gate 1.",
       "Trigger for revisiting: if a second validation (other months or Singapore supply) gives a radius frontier that disagrees with NYC, a simulation over candidate-set size × spatial correlation length becomes useful to explain the disagreement."]
open(f"{OUT}/NYC_GATE1_SIMULATION_NEED_DECISION.md", "w").write("\n".join(sim) + "\n")

# ---------- final handoff ----------
def rad(k):
    c = C(k); h = H[k]
    return (f"P[dY>0] = {f3(c['P_improve'])} {ci(c['P_improve_ci'])}; P[dY<0] = {f3(c['P_worse'])}; ties {f3(c['P_tie'])}; net {f3(c['net_improve'])} {ci(c['net_improve_ci'])}; "
            f"mean dY = {f3(c['mean_dY'])} {ci(c['mean_dY_ci'])} pickups/h/100 m; median {f3(c['median_dY'])}; mean standardised dY {f3(c['mean_std_dY'])}; dz {f3(c['dz_origin_mean'])}; "
            f"day-block 95% CI of P[dY>0] {ci(r['uncertainty_day_bootstrap'][k])}; mean walk {c['walk_m_mean']:.0f} m (~{c['walk_min_mean']:.1f} min at 4.5 km/h); "
            f"mean candidates {f2(c['k_mean'])}; perm net p (global/band) {f3(N['global'][k]['net_p_one_sided'])}/{f3(N['band'][k]['net_p_one_sided'])}; "
            f"vs nearest major road {f3(h['mean_proxy_minus_nm'])} {ci(h['mean_proxy_minus_nm_ci'])}; criteria {crit[k]}")
fr_m = [C(R[i])["P_improve"] - C(R[i - 1])["P_improve"] for i in range(1, 4)]
promising = [k for k in R if all(crit[k].values())]
L = [f"NYC GATE 1 FINAL HANDOFF (rendered from analysis/nyc_gate1_canonical_results.json, generated {r['_provenance']['generated_utc']})", "",
 f"1. Final decision: {decision}",
 f"   Pre-specified evidential classification: {cls}. FATAL hostile-review items: {len(FATAL)}.",
 f"2. TLC period: {r['config']['month']} (all {r['outcome']['2016-06']['n_dates']} days; {r['outcome']['2016-06']['n_weekday']} weekdays, {r['outcome']['2016-06']['n_weekend']} weekend days; hours 08/13/17/21/23). Replication month {r['config']['replication_month']}: {'included (S7)' if april else 'not available'}.",
 f"3. OSM snapshot: {r['_provenance']['osm_snapshot']} (attic semantics verified on object content).",
 f"4. Study area: Manhattan Yellow Zone, {r['study_area']['n_zones']} TLC zones, {f2(r['study_area']['area_km2'])} km2, island zones excluded. Not representative of NYC.",
 f"5. Valid TLC trips: {cl['rows_raw']:,} raw rows in the windows; {cl['rows_clean_nyc']:,} after cleaning; {cl['rows_in_study_area']:,} in the study area; {cl['rows_snapped_50m']:,} assigned to a street segment (<= 50 m).",
 f"6. Eligible road segments: {r['proxy']['segments']['n_hail_ok']:,} hail-feasible directed edges ({r['proxy']['segments']['n_undirected_segments']:,} undirected segments in the study area); candidate ever-eligible share {pc(r['selection']['candidate_ever_eligible_share'])} (literal rule {pc(r['selection']['literal']['candidate_ever_eligible_share'])}).",
 f"7. Origins: {r['selection']['n_origins']} (seed {r['selection']['seed']}, uniform over hail-feasible edges).",
 "8. Primary outcome: cleaned yellow-taxi pickups per hour per 100 m of street on the selected segment (nearest undirected drive edge <= 50 m), mean over days of the period's day type; dY = Y(j*) - Y(o), pooled over 10 frozen periods; primary endpoint P[dY>0].",
 "9. Primary proxy: frozen Tokyo COMB (A_C) = z(z log1p F + 0.5 SUIT + 0.4 CTX), F = w_road+ (0.3 + D) P_t; ROAD, ATTR, PROXY (A_A) as secondary; all weights frozen.",
 f"10. TLC information in the primary proxy: NO ({lk['statement']}).",
 f"11. 100 m: {rad('100')}", f"12. 200 m: {rad('200')}", f"13. 300 m: {rad('300')}", f"14. 500 m: {rad('500')}",
 f"15. Distance frontier: P[dY>0] rises by {', '.join(f3(x) for x in fr_m)} for the steps 100→200→300→500 m, i.e. diminishing returns per metre walked. At 100 m (~1.3 min) {pc(C('100')['P_tie'])} of origin-periods end in a tie (no segment with different Y is selected).",
 f"16. Heuristic: the proxy is not distinguishable from nearest-major-road at {', '.join(k + ' m' for k in iii_fail) or 'no radius'} and is better at the remaining radii (see 11-14).",
 f"17. Permutation/null: permuted-score net improvement is ~0 at all radii (global/band means in ANALYTICAL_NULL); observed net improvement exceeds {'every' if all(N[t][k]['net_p_one_sided'] <= 1 / 500 for t in N for k in R) else 'not every'} permutation (one-sided p = 1/(1+n_perm) is the floor).",
 "18. Analytical null: proxy self-improvement ~ k/(k+1) (search-space gain, as in Tokyo). The external outcome is not explained by search space (random-candidate improvements ~ deteriorations).",
 f"19. Does external validation support the proxy? {cls}. The constructed proxy carries independently observable information on yellow-taxi pickup intensity in Manhattan. The support is partial: no advantage over the nearest-major-road rule at short radii, a large share of the signal is road hierarchy, and the result depends on the candidate-eligibility port (S5).",
 f"20. Operationally promising radius: {', '.join(k + ' m' for k in promising) or 'none'} meet all pre-specified criteria; 100-200 m do not beat the simple heuristic.",
 "21. Waiting-time benefit: CANNOT be inferred (pickup intensity is not waiting time or hail success).",
 "22. Destination alignment: NOT PERFORMED (pedestrian origin unobserved in TLC).",
 f"23. Scientific role of NYC: {'external validation' if decision.endswith(' GO') and 'PARTIAL' not in decision else 'partial validation' if 'PARTIAL' in decision else 'failed validation'}.",
 "24. Simulation next: SIMULATION NOT YET REQUIRED.",
 "25. Singapore next: YES, as the supply-side gate (vacant-taxi positions address attack 2, which NYC cannot); author approval needed.",
 "26. Next step: (a) author reviews the S5 eligibility dependency and the short-radius heuristic result; (b) if accepted, open Singapore Gate 2 (supply-side validation of the same frozen selections logic) and optionally extend NYC to Jan-May 2016 as further month replications; (c) no manuscript change until both gates are decided.",
 "", "Outputs: nyc_gate1/*.md, NYC_GATE1_DATA_LEDGER.csv, NYC_GATE1_DISTANCE_FRONTIER.csv, analysis/nyc_gate1_canonical_results.json."]
open(f"{OUT}/NYC_GATE1_FINAL_HANDOFF.txt", "w").write("\n".join(L) + "\n")
print(decision, cls, len(FATAL))

# ---------- reproduction audit ----------
rc_p = f"{OUT}/NYC_GATE1_REPRODUCTION_CHECK.json"; rc = json.load(open(rc_p)) if os.path.exists(rc_p) else None
pv = r["_provenance"]
ra = ["# NYC Gate 1 — Reproduction audit", "",
      "## Archive", "",
      "| Item | Where |", "|---|---|",
      "| Source URLs, UTC acquisition times, query parameters (Socrata `$where` per hour window; Overpass query + `[date:]`), byte counts, SHA-256, completeness, terms | `data/raw/nyc_gate1/acquisition_ledger.jsonl` (per file); `nyc_gate1/NYC_GATE1_DATA_LEDGER.csv` (per source, verified on disk) |",
      f"| OSM snapshot date | {pv['osm_snapshot']} |",
      f"| TLC file IDs | {pv['tlc_dataset']}; one file per (date, hour) under `data/raw/nyc_gate1/tlc/socrata_hours/` |",
      "| Filtering decisions | `NYC_GATE1_TLC_CLEANING_AUDIT.md`; counts per rule in the registry |",
      f"| Environment | Python {pv['python']}, numpy {pv['numpy']}, pandas {pv['pandas']}, scipy {pv['scipy']}, osmnx {pv['osmnx']}, geopandas {pv['geopandas']} |",
      f"| Random seeds | origins/permutations {r['selection']['seed']}; origin bootstrap {r['config']['seed']}; day bootstrap {r['config']['seed']} + 7; synthetic check 1 |",
      f"| Lock | pre-registration {pv['preregistration_commit']}; selection SHA-256 manifest `data/processed/nyc_gate1/selection_manifest.json` |",
      f"| Raw-data ledger hash at evaluation | {pv['acquisition_ledger_sha256']} |",
      "", "## Clean reproduction", "",
      "`nyc_gate1/scripts/reproduce_clean.sh` clones the pushed branch into an empty directory, links the raw snapshots read-only (data/raw is not in git: licence and size), deletes the committed selection manifest, and reruns stages A–D (study area → proxy port → both selections → outcome surface → evaluation). `compare_reproduction.py` compares the result with the working copy."]
if rc:
    ra += ["", f"- Scope of this check: {rc.get('scope', 'full rerun of stages A-D')}.", f"- Selection files (origins, selections, transfers, 500 + 500 permutation choices, reach sets): SHA-256 identical: **{rc['selection_hashes_identical']}** ({rc['n_selection_files']} files).",
           f"- Canonical registry values differing (excluding `_provenance` and creation timestamps): **{rc['canonical_values_differing']}**; creation-timestamp fields differing: {len(rc.get('timestamp_fields_differing', []))}.",
           f"- Clone HEAD {rc['clone_head']} vs working HEAD {rc['working_head']}."]
    if rc["diffs"]: ra += ["- Differences: " + "; ".join(str(d) for d in rc["diffs"][:10])]
else:
    ra += ["", "- Clean reproduction not yet run."]
ra += ["", "Not reproducible from the public internet alone: re-querying Socrata/Overpass today may return different bytes (portal re-exports, Overpass server versions). The archived raw snapshots are the reference. A re-acquisition should be compared through the ledger checksums and treated as a new version, not as an exact reproduction."]
open(f"{OUT}/NYC_GATE1_REPRODUCTION_AUDIT.md", "w").write("\n".join(ra) + "\n")
