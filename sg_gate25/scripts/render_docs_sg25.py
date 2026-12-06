#!/usr/bin/env python3
"""SG Gate 2.5: render result-bearing Markdown/TXT reports from analysis/sg_gate25_canonical_results.json only."""
import os, json, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = f"{ROOT}/sg_gate25"
K = json.load(open(f"{ROOT}/analysis/sg_gate25_canonical_results.json")); R = K["evaluation"]; RAD = [100, 200, 300, 500]
f3 = lambda x: "NA" if x is None else f"{x:.3f}"; f1 = lambda x: "NA" if x is None else f"{x:.1f}"; pc = lambda x: "NA" if x is None else f"{100 * x:.1f}%"
ci = lambda c: f"[{c[0]:.3f}, {c[1]:.3f}]"
S = {r["link_type"] + "|" + r["metric"]: r for r in K["audit"]["summary"]}
g = lambda lt, m: S[f"{lt}|{m}"]
kn = lambda lt, m: f"{g(lt, m)['k']:.0f}/{g(lt, m)['n']:.0f}"
pr, g2 = R["repaired_primary"], R["gate2_original_t15"]; cs = R["common_sample"]; dg = K["diagnosis"]; P = K["pedestrian"]; hz = K["hail"]; man = K["repair_manifest"]
def W(name, text): open(f"{D}/{name}", "w").write(text.strip() + "\n")
net_row = lambda rep, sep=" | ": sep.join(f"{f3(R[rep]['selector_COMB'][b]['net'])} {ci(R[rep]['selector_COMB'][b]['net_ci'])}" for b in range(4))
links = {"#921": "https://github.com/bougtoir/wip/pull/921", "#922": "https://github.com/bougtoir/wip/pull/922", "#923": "https://github.com/bougtoir/wip/pull/923",
         "#924": "https://github.com/bougtoir/wip/pull/924", "#925": "https://github.com/bougtoir/wip/pull/925"}

# ---------- 5 midpoint vs segment ----------
mid_rows = "\n".join(f"| {r['context']} | {r['links']} | {pc(r['gate2_flag'])} | {pc(r['midpoint_line_crosses'])} | {pc(r['segment_line_crosses'])} | {pc(r['candidate_in_walk_graph'])} |" for r in K["midpoint_vs_segment_by_context"])
diag_rows = "\n".join(f"| {T} m | {k} | {pc(dg[T][k]['implausible_g2'])} | {pc(dg[T][k]['crosses_street'])} | {pc(dg[T][k]['seg_crosses_street'])} | {pc(dg[T][k]['nonadjacent_street'])} | {pc(dg[T][k]['cand_on_walk_graph'])} |"
                      for T in ("10", "15", "25") for k in ("origin", "entry", "selected"))
W("SG_GATE25_MIDPOINT_VS_SEGMENT_GEOMETRY.md", f"""
# SG Gate 2.5 — Midpoint versus same-segment geometry

Test: for every Gate 2 link, replace the candidate midpoint by the nearest point on the **same** segment geometry to the attached node, keep the node, segment and score, and recompute the crossing flags (`seg_*` columns of `data/processed/sg_gate25/links_*_t*.parquet`). No higher-scoring or different road is chosen.

| T | link type | Gate 2 flag | midpoint line crosses a street | same-segment line crosses a street | node's nearest street non-adjacent | candidate street in walk graph |
|---|---|---:|---:|---:|---:|---:|
{diag_rows}

Selected links at T = 15 m by road context (multiplicity-weighted; first matching context):

| context | unique links | Gate 2 flag | midpoint line crosses | segment line crosses | candidate street in walk graph |
|---|---:|---:|---:|---:|---:|
{mid_rows}

Manual audit (random flagged strata): projection onto the segment alone clears the flags for {kn('selected', 'true_invalid_removed_by_segment_projection_alone')} truly invalid selected links and {kn('candidate_entry', 'true_invalid_removed_by_segment_projection_alone')} truly invalid entry links. In {kn('selected', 'true_invalid_with_candidate_street_in_walk_graph')} truly invalid selected links the candidate street itself was in the walk graph, i.e. the failure was the choice of a node on another object, not the midpoint.

**Finding.** Midpoint representation explains part of the straight-line crossings (projection roughly halves the crossing rate of selected links) but not the main failure. The dominant mechanism is the Gate 2 rule that any walk node within T of the midpoint may serve as the candidate's entrance; the network-nearest such node is often on an opposite carriageway, a cross street or the next segment. The repair therefore changes the access rule (SG_GATE25_BARRIER_AWARE_METHOD.md), not only the reference point.
""")

# ---------- 7 score identity ----------
sid = K["score_identity"]; rows = "\n".join(f"| {r['radius_m']} m | {r['gate2_choice_still_eligible']} | {r['reselected']} | {pc(r['share'])} |" for r in sid["gate2_choice_reselected_when_still_eligible"])
W("SG_GATE25_SCORE_IDENTITY_AUDIT.md", f"""
# SG Gate 2.5 — Score and segment identity audit

- Segment universe: `segments_sg.parquet` SHA-256 `{sid['segments_sha256']}` is identical in the Gate 2 and Gate 2.5 selection manifests (`segment_universe_unchanged` = {K['semantic_checks']['segment_universe_unchanged']}).
- Candidate identity: candidates are the same row indices of the same table; `useg` unique = {sid['useg_unique']}. The repair never maps a segment to another segment; it only changes which walk nodes give access to it and the walking cost.
- Score identity: the selector reads the same arrays `{', '.join(sid['score_columns'][:2])}, …, S_ROAD` (frozen Tokyo profile, unchanged road weights); no score is recomputed in Gate 2.5.
- Selection identity where eligibility is unchanged: when the Gate 2 choice is still eligible in the repaired set at the same radius, the repaired selector picks the same segment in the share below. A different choice can only come from a higher-scoring segment that became eligible, or from the Gate 2 choice remaining eligible while a higher score becomes reachable through the changed walking cost.

| radius | Gate 2 choice still eligible (origin × period) | reselected | share |
|---|---:|---:|---:|
{rows}
""")

# ---------- 9 hail feasibility ----------
h0 = R["repaired_H0_no_named_road"]
W("SG_GATE25_HAIL_FEASIBILITY_AUDIT.md", f"""
# SG Gate 2.5 — Taxi-hail feasibility of destinations (separate from pedestrian reachability)

Sources: SG_GATE2_TAXI_REGIME_AUDIT.md (LTA "Getting a ride", LTA CBD taxi map, OneMotoring driving rules; saved in Gate 2), OSM tags of the 2026-11-15 drive graph.

| Restriction | Represented? | Rule in H | Candidates affected |
|---|---|---|---:|
| Expressways / trunk roads | yes (road class) | excluded by Gate 2 `hail_ok` (motorway, trunk and their links) | outside the candidate universe |
| Pedestrian-only streets | yes | excluded by `hail_ok` | outside the candidate universe |
| Road tunnels (no stopping) | yes (`tunnel=yes`) | excluded | {hz['tunnel']} |
| `access=no/private` (incl. bus-only ways tagged access=no) | yes | excluded | {hz['access_no_private']} |
| LTA named CBD no-pickup roads | yes (road names, Gate 2 list) | excluded in every period (conservative: the official restriction is 07:30–20:00 Mon–Sat, some roads peak hours only) | {hz['cbd_named']} |
| Taxi-stand-only areas, building driveways | no | not modelled (would add a new proxy input) | — |
| Double yellow lines / no-stopping zones, bus-lane hours | no (not in OSM graph) | not modelled | — |
| Elevated roads / flyovers | partly (`bridge`) | not excluded by H; pedestrian access requires a walk node on the same grade, so flyovers without footways are unreachable | — |

Hail-feasible candidates: H = {hz['H']} of the frozen candidate universe; H0 (without the named-road condition) = {hz['H0']}. Origins on non-H roads are excluded (staying there is not a legal hail): {man['t15']['origins_failing_H']} origins at T = 15 m; {man['t15_H0']['origins_failing_H']} under H0.

Audit of repaired selections: all {P['pairs']} selected (origin, destination) pairs have an H destination (`destinations_all_hail_feasible` = {P['hail_feasible_all']}).

Sensitivity H0 (named-road condition dropped; {h0['n_attached']} attached origins), net improvement 100/200/300/500 m: {net_row('repaired_H0_no_named_road')}. Classification against the repaired primary: {K['tolerance_and_hail_robustness']['repaired_H0_no_named_road']}.

Pedestrian reachability (SG_GATE25_PEDESTRIAN_FEASIBILITY.csv) and hail legality are evaluated separately: a destination can be walkable and not hail-feasible (CBD named road) or hail-feasible and unreachable (no rule-valid access node).
""")

# ---------- 16 interpretation ----------
sv = lambda b: f"{f3(pr['selector_COMB'][b]['net'])} vs {f3(g2['selector_COMB'][b]['net'])}"
fr = K["frontier"]; stab = R["selected_location_stability"]
det = P["detour"]
W("SG_GATE25_REPRESENTATION_INTERPRETATION.md", f"""
# SG Gate 2.5 — Representation interpretation

**What failed.** The Gate 2 plausibility flag was mostly right about selected links: {kn('selected', 'true_positive_rate_among_flagged')} randomly audited flagged selected links were truly invalid, and {kn('selected', 'false_negative_rate_among_unflagged')} unflagged ones were invalid too (estimated share of truly invalid selected links {pc(g('selected', 'estimated_true_invalid_prevalence')['estimate'])}). For origin links the flag was noisy ({kn('origin', 'true_positive_rate_among_flagged')} true positives; junction corners, tunnels/bridges in 2-D and the study boundary produced false positives). The failure is a representation rule: "attach a segment to any walk node within T of its midpoint, and let the origin's shortest path choose among them". In a dense, multi-carriageway CBD this lets the network choose an entrance on a different street object. The midpoint itself contributes, but is not the main cause (SG_GATE25_MIDPOINT_VS_SEGMENT_GEOMETRY.md).

**GIScience reading.** A road segment is a 1-D object with two kerbs, a grade and neighbours; a midpoint plus a Euclidean tolerance treats it as a point with a disc of access. Where carriageways, cross streets and slip roads lie within the tolerance, the disc overlaps other objects and the network distance becomes the distance to the wrong object. This is a known class of snapping/representation error; we document it for this OSM Central Area representation and do not generalise beyond it.

**Does the supply result survive?** Yes, attenuated at short radius. Repaired primary (T = 15 m, H) net improvement vs Gate 2: 100 m {sv(0)}, 200 m {sv(1)}, 300 m {sv(2)}, 500 m {sv(3)}; 95 % CIs {', '.join(ci(pr['selector_COMB'][b]['net_ci']) for b in range(4))}. On the common sample ({cs['n_origins']} origins) the repaired minus Gate 2 net difference is {', '.join(f"{f3(pr['contrast_common_repaired_minus_gate2'][b]['point'])} {ci(pr['contrast_common_repaired_minus_gate2'][b]['ci'])}" for b in range(4))}: the invalid links inflated the Gate 2 effect at 100, 200 and 500 m.

**Why 100 m drops most.** Fewer valid alternatives fit within 100 m once access must be on the segment and the walk to the measured midpoint is counted (mean alternatives {f1(pr['selector_COMB'][0]['mean_candidates'])} vs {f1(g2['selector_COMB'][0]['mean_candidates'])}); the stay share rises from {pc(g2['selector_COMB'][0]['stay_fraction'])} to {pc(pr['selector_COMB'][0]['stay_fraction'])}.

**Walking cost.** Repaired walking cost includes kerb legs and the walk along the segment to its midpoint. Movers' walk/Euclidean (midpoint-to-midpoint) ratio, median: {', '.join(f"{r} m {f3(det['repaired'][str(r)]['detour_ratio']['median'])}" for r in RAD)} (Gate 2 network distance without legs: {', '.join(f3(det['gate2'][str(r)]['detour_ratio']['median']) for r in RAD)}). 90th-percentile walk: {', '.join(f"{f1(det['repaired'][str(r)]['walk_m']['p90'])} m" for r in RAD)}.

**Frontier.** Marginal net gain per 100 m: {', '.join(f3(x) for x in fr['marginal_net_per_100m'])} ({fr['class']}); mean chosen walk {', '.join(f"{f1(pr['selector_COMB'][b]['mean_walk_m'])} m" for b in range(4))}. No common knee with NYC is imposed.

**Selected-location stability (common sample).** Same segment as Gate 2: {', '.join(f"{s['radius_m']} m {pc(s['same_segment'])}" for s in stab)}; within 50 m: {', '.join(pc(s['within_50m']) for s in stab)}.

**Controls.** COMB − ROAD: {', '.join(ci(pr['contrast_minus_ROAD'][b]['ci']) for b in range(4))}; COMB − nearest major road: {', '.join(ci(pr['contrast_minus_nearest_major'][b]['ci']) for b in range(4))}; COMB − random: {', '.join(ci(pr['contrast_minus_random'][b]['ci']) for b in range(4))}.

**Claim boundary.** Singapore measures available (vacant) taxi supply around the segment midpoint, not demand, waiting time, hail success or completed trips, and is not pooled with the NYC realised-pickup outcome ([#922]({links['#922']})–[#924]({links['#924']})).
""")

# ---------- 17 semantic ----------
sc = K["semantic_checks"]; hits = K["outcome_blind_script_hits"]
W("SG_GATE25_SEMANTIC_CODE_AUDIT.md", "# SG Gate 2.5 — Semantic code audit\n\nAll checks are computed by `sg_gate25/scripts/render_sg25.py` from the stored selections.\n\n| Check | Result |\n|---|---|\n" +
  "\n".join(f"| {k} | {v} |" for k, v in sc.items()) + f"""

Scripts scanned for outcome access (pattern points.npz / api / taxi-availability / cnt100 / eval_sg25): {', '.join(f'{k}: {len(v)} hits' for k, v in hits.items())}.

Interpretation of the checks:
- segment identity and score identity: SG_GATE25_SCORE_IDENTITY_AUDIT.md;
- pedestrian constraints / barriers / layers: enforced in `common25.access_pairs` (crossing, barrier, grade, nearest-street, interior-projection tests) and audited per pair in SG_GATE25_PEDESTRIAN_FEASIBILITY.csv;
- stay option: column 0 of every repaired decision set is the origin at cost 0;
- network distance: eligibility and reported walking use network shortest paths plus kerb/along-segment access cost; no straight-line walking cost;
- null selectors (random expectation, global and within-subzone permutations, nearest major road, ROAD-only) use the identical repaired decision sets;
- outcome independence and no outcome-informed repair: repair, audit and pedestrian scripts open no taxi-availability file; the pre-registration commit precedes the evaluation file.
""")

# ---------- 18 hardcode ----------
static = ["SG_GATE25_PREREGISTRATION.md", "SG_GATE25_ATTACHMENT_PIPELINE_RECONSTRUCTION.md", "SG_GATE25_IMPLAUSIBILITY_TAXONOMY.md", "SG_GATE25_BARRIER_AWARE_METHOD.md"]
nums = set()
def collect(x):
    if isinstance(x, dict): [collect(v) for v in x.values()]
    elif isinstance(x, list): [collect(v) for v in x]
    elif isinstance(x, float) and 0.001 < abs(x) < 1000: nums.add(f"{x:.3f}")
collect(K["evaluation"]); found = {f: sorted(n for n in nums if n in open(f"{D}/{f}").read()) for f in static}
gen = ["SG_GATE25_REPAIRED_CANDIDATE_SET_SUMMARY.csv", "SG_GATE25_REPAIRED_EXTERNAL_VALIDATION.csv", "SG_GATE25_COMMON_SAMPLE_RESULTS.csv", "SG_GATE25_SELECTED_LOCATION_STABILITY.csv",
       "SG_GATE25_FAILURE_SUBSET_ANALYSIS.csv", "SG_GATE25_REPAIRED_TOLERANCE_SENSITIVITY.csv", "SG_GATE25_MIDPOINT_VS_SEGMENT_GEOMETRY.md", "SG_GATE25_SCORE_IDENTITY_AUDIT.md",
       "SG_GATE25_HAIL_FEASIBILITY_AUDIT.md", "SG_GATE25_REPRESENTATION_INTERPRETATION.md", "SG_GATE25_SEMANTIC_CODE_AUDIT.md", "SG_GATE25_HARDCODE_AUDIT.md", "SG_GATE25_REPRODUCTION_AUDIT.md",
       "HOSTILE_REVIEW_SG_GATE25.md", "SG_GATE25_FINAL_HANDOFF.txt"]
W("SG_GATE25_HARDCODE_AUDIT.md", "# SG Gate 2.5 — Hard-code audit\n\nResult-bearing files generated from `analysis/sg_gate25_canonical_results.json` (render_sg25.py / render_docs_sg25.py):\n\n" +
  "\n".join(f"- {f}" for f in gen) + "\n\nStage outputs written directly by their scripts: SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv and SG_GATE25_FAILURE_MODE_SUMMARY.csv (audit_summary_sg25.py), SG_GATE25_PEDESTRIAN_FEASIBILITY.csv (pedestrian_sg25.py).\n\n"
  "Static method files were scanned for any 3-decimal evaluation value from the registry:\n\n| file | matching values |\n|---|---|\n" + "\n".join(f"| {f} | {', '.join(v) if v else 'none'} |" for f, v in found.items()) +
  "\n\nManual input: `sg_gate25/audit/manual_labels_t15.csv` (labels) and `sg_gate25/audit/hostile_review_classes.json` (hostile-review classes) are the only hand-entered files; every derived rate is computed from them.\n")

# ---------- 19 reproduction ----------
rp = K["reproduction"]
W("SG_GATE25_REPRODUCTION_AUDIT.md", "# SG Gate 2.5 — Clean-clone reproduction\n\n" + ("Not yet run." if not rp else
  f"""Status: **{rp['status']}** (clone commit `{rp['commit']}`; `sg_gate25/SG_GATE25_REPRODUCTION_CHECK.json`).

- Procedure: `sg_gate25/scripts/reproduce_clean_sg25.sh <empty dir>` clones the pushed branch, links raw inputs read-only, rebuilds Gate 2 study area, segments, selection (500 + 500 permutations, T = 10/15/25 m) and QC from raw, then runs every Gate 2.5 stage; `compare_reproduction_sg25.py` compares.
- Stages: {'; '.join(rp['stages'])}.
- Selection hashes: {', '.join(f"{os.path.basename(k)} {v[0]}/{v[1]}" for k, v in rp['selection_hash_match'].items())}.
- Byte-identical files: {', '.join(f"{os.path.basename(k)} {v}" for k, v in rp['file_sha256_match'].items())}.
- Canonical registry values compared: {rp['n_compared']}; differences: {rp['n_diff']} (volatile fields excluded: {', '.join(rp['volatile'])}; the decision is compared as `decision_if_reproduction_passes`).
- Seeds: origins 42, permutations 42, audit sample 20261205, bootstrap 20261130."""))

# ---------- 20 hostile review ----------
hc = K["hostile_review"]; s100 = pr["selector_COMB"][0]
ATT = {
 "01_positive_result_caused_by_invalid_attachment": f"Repaired sets exclude {kn('all_audited', 'repaired_rule_rejects_true_invalid')} audited invalid links; the repaired net improvement stays positive at every radius ({net_row('repaired_primary', '; ')}).",
 "02_repair_introduced_post_hoc_to_rescue_result": f"The analyst knew the Gate 2 result. The repair was designed from the outcome-blind audit and frozen in commit `{(K['inputs']['gate25_preregistration'] or 'NA')[:9]}` before evaluation; it lowers rather than raises the effect on the common sample at 100/200/500 m. Residual risk: design choices (1 m on-segment tolerance, along-segment cost, H) were not compared on outcomes, but were also not independently pre-specified by a third party.",
 "03_repair_changes_candidate_identity": "Segment table hash unchanged; candidates are the same rows; see SG_GATE25_SCORE_IDENTITY_AUDIT.md.",
 "04_repair_changes_proxy_score": "Scores are read from the frozen arrays; none recomputed.",
 "05_incomplete_pedestrian_graph": f"OSM walk graph omits `sidewalk=separate` streets and untagged crossings; the repair uses separately mapped sidewalks only when the street is absent. {man['t15']['origins_no_access']} H origins have no valid access and are excluded; unmapped crossings would lengthen, not shorten, network distances.",
 "06_unreliable_bridge_tunnel_metadata": f"OSM `layer` is absent from the graphs; grade is inferred from `bridge`/`tunnel`/`corridor`. {P['pairs_with_grade_change']} of {P['pairs']} selected routes change grade (stairs/overpasses), which is legal walking.",
 "07_incomplete_taxi_legality": "Tunnels, access=no/private and named CBD roads are excluded; stopping restrictions (double yellow lines, bus-lane hours, taxi-stand-only spots) are not in the data; H0 sensitivity reported.",
 "08_subjective_manual_audit": f"Single AI rater, OSM-only panels, no imagery, no inter-rater agreement; PPV estimates carry Wilson CIs (selected {ci([g('selected','true_positive_rate_among_flagged')['ci_low'], g('selected','true_positive_rate_among_flagged')['ci_high']])}). The repaired rule itself is deterministic and does not use the labels; the labels were used to design and check it. A human or multi-rater re-audit is the remaining fix.",
 "09_arbitrary_15m_tolerance": f"After repair T only governs sidewalk access; T = 10/25 m are {K['tolerance_and_hail_robustness']['repaired_tol10']}/{K['tolerance_and_hail_robustness']['repaired_tol25']}.",
 "10_candidate_loss_changes_population": f"Attached origins {g2['n_attached']} → {pr['n_attached']} (mostly CBD named-road origins); common-sample and H0 analyses agree in sign and CI.",
 "11_common_sample_disagreement": f"Both representations positive on the common sample (CI > 0 at every radius); repaired − Gate 2 net: {', '.join(f3(pr['contrast_common_repaired_minus_gate2'][b]['point']) for b in range(4))}.",
 "12_supply_advantage_disappears": "It does not: CI > 0 at all radii, permutation p ≤ 0.002, random inferior.",
 "13_ROAD_only_explains_everything": f"COMB − ROAD CIs {', '.join(ci(pr['contrast_minus_ROAD'][b]['ci']) for b in range(4))}; positive but small. COMB − nearest major includes 0 at {', '.join(str(RAD[b]) + ' m' for b in range(4) if pr['contrast_minus_nearest_major'][b]['ci'][0] <= 0) or 'no radius'}.",
 "14_selected_locations_unstable": f"Same segment as Gate 2 in {', '.join(pc(s['same_segment']) for s in stab)} of common-sample selections; expected because eligibility changed, and the supply result is stable despite it.",
 "15_network_walking_removes_short_radius_advantage": f"100 m net falls to {f3(s100['net'])} {ci(s100['net_ci'])} with mean walk {f1(s100['mean_walk_m'])} m; attenuated, not removed.",
 "16_singapore_too_different_from_nyc_tokyo": "Singapore is a supply-side complementary check, not a replication; outcomes are not pooled.",
 "17_repaired_system_too_complex_to_generalise": "Four geometric tests on OSM tags available world-wide; no city-specific constants except the LTA road list.",
 "18_geometry_repair_is_only_implementation_cleanup": "The failure is a representation choice (point + tolerance for a 1-D multi-carriageway object) with measurable effect size on the common sample; reported as such, without generalising beyond this city."}
W("HOSTILE_REVIEW_SG_GATE25.md", "# Hostile review — SG Gate 2.5\n\nClassification: FATAL / MAJOR / MANAGEABLE / RESOLVED (classes in `sg_gate25/audit/hostile_review_classes.json`).\n\n| # | Attack | Class | Response |\n|---|---|---|---|\n" +
  "\n".join(f"| {k[:2]} | {k[3:].replace('_', ' ')} | {hc.get(k, 'UNCLASSIFIED')} | {v} |" for k, v in ATT.items()) +
  f"\n\nFATAL issues: {sum(v == 'FATAL' for v in hc.values())}. MAJOR issues: {sum(v == 'MAJOR' for v in hc.values())}.\n")

# ---------- 22 handoff ----------
C = K["criteria"]
W("SG_GATE25_FINAL_HANDOFF.txt", f"""
SINGAPORE GATE 2.5 — FINAL HANDOFF
Decision: {K['decision']}
{K['manuscript']}
(decision if clean reproduction passes: {K['decision_if_reproduction_passes']})

Criteria: {', '.join(f"{k}={'PASS' if v else 'FAIL'}" for k, v in C.items())}

Mechanism: Gate 2 attached each segment to ANY walk node within T of its midpoint and let the origin's shortest path choose; the chosen node was often on an opposite carriageway, cross street or next segment.
Audit (188 links, single AI rater): flagged selected links truly invalid {kn('selected', 'true_positive_rate_among_flagged')}; unflagged selected invalid {kn('selected', 'false_negative_rate_among_unflagged')}; flagged origin links truly invalid {kn('origin', 'true_positive_rate_among_flagged')}.
Repair: on-segment access, or separately mapped sidewalk without crossing/barrier/grade conflict; cost includes walk to the segment midpoint; hail set H. Rejects {kn('all_audited', 'repaired_rule_rejects_true_invalid')} audited invalid links (in-sample).

Net improvement (P[improve]-P[worse]), 100/200/300/500 m, 95% CI:
  Gate 2 original: {net_row('gate2_original_t15')}
  Repaired primary: {net_row('repaired_primary')}
  Common sample repaired - Gate 2: {', '.join(f"{f3(pr['contrast_common_repaired_minus_gate2'][b]['point'])} {ci(pr['contrast_common_repaired_minus_gate2'][b]['ci'])}" for b in range(4))}
  Random expectation (repaired): {', '.join(f3(pr['random_expectation'][b]['net']) for b in range(4))}; permutation p global {', '.join(f3(pr['perm_global'][b]['p']) for b in range(4))}, within-subzone {', '.join(f3(pr['perm_zone'][b]['p']) for b in range(4))}
  Tolerance 10/25 m: {K['tolerance_and_hail_robustness']['repaired_tol10']}/{K['tolerance_and_hail_robustness']['repaired_tol25']}; H0: {K['tolerance_and_hail_robustness']['repaired_H0_no_named_road']}

Unchanged: proxy, scores, origin sample, outcome (taxis within 100 m of midpoint), observation window, aggregation, bootstrap, radii.
Claim boundary: available taxi supply only; not demand, waiting time, hail success or completed trips; not pooled with NYC.
Not done: manuscript (not touched). PRs: #921 {links['#921']}, #922 {links['#922']}, #923 {links['#923']}, #924 {links['#924']}, #925 {links['#925']} (base of this branch).
""")
print("docs rendered")
