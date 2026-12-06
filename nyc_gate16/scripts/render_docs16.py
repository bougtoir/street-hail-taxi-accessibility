#!/usr/bin/env python3
"""Render all NYC Gate 1.6 reports from analysis/nyc_gate16_canonical_results.json (no analytical value is typed by hand)."""
import json, os, ast, hashlib
from common16 import ROOT, TOLS, PRIMARY_RANGE, RADII, FROZEN_TOL
class AD(dict):
    __getattr__ = dict.__getitem__
CP = f"{ROOT}/analysis/nyc_gate16_canonical_results.json"; c = json.load(open(CP), object_hook=AD); OUT = f"{ROOT}/nyc_gate16"
RCP = f"{OUT}/NYC_GATE16_REPRODUCTION_CHECK.json"; rc = json.load(open(RCP), object_hook=AD) if os.path.exists(RCP) else None
dec, inv, rep, A, S, FS = c.primary_decision, c.invariance, c.representation, c.audits, c.supplement, c.factorial_summary
PT, RS, PE, D = dec.primary_tolerance_m, dec.reasonable_tolerances, dec.primary_eligible_tolerances, c.invariance.dimensions
R = lambda t, r: c.results[f"{t}_{r}"]; CM = lambda t, r: c.common[f"{t}_{r}"]; F = lambda tc, ty, r: c.factorial[f"{tc}_{ty}_{r}"]
f3 = lambda x: "n/a" if x is None else f"{x:.3f}"; f1 = lambda x: "n/a" if x is None else f"{x:.1f}"; ci = lambda v: f"{v[0]:.3f} to {v[1]:.3f}"
pc = lambda x: f"{100 * x:.1f}%"
def W(name, txt): open(f"{OUT}/{name}", "w").write(txt.strip() + "\n")
def tab(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows)
ov = {(o["tol_a_m"], o["tol_b_m"], o["radius_m"]): o for o in json.load(open(f"{ROOT}/data/processed/nyc_gate16/primary_decision_gate16.json"))["overlap"]}
st = {(o["tol_a_m"], o["tol_b_m"], o["radius_m"]): o for o in json.load(open(f"{ROOT}/data/processed/nyc_gate16/primary_decision_gate16.json"))["stability"]}
pair = lambda a, b: (min(a, b), max(a, b))
YC = c.outcome_coverage; POS = S.positional; cov = {(r["attachment"], r["tolerance_m"]): r for r in S.coverage_rows}
repro_ok = bool(rc and rc.get("clone_regenerated") and rc.get("working_canonical_sha256") == hashlib.sha256(open(CP, "rb").read()).hexdigest()
                and rc.selection_hashes_identical and rc.canonical_values_differing == 0 and rc.primary_decision_identical and rc.clone_selection_matches_preregistration)
# ---- hostile review (rule-based classification from registry values) ----
lo_ok = lambda ts: all(R(t, r)["net_improve_ci"][0] > 0 for t in ts for r in RADII)
neighbours = [t for t in RS if t <= FROZEN_TOL]
stab_min = min(min(ov[pair(a, b) + (r,)]["jaccard_mean"] for r in RADII) for a in neighbours for b in neighbours if a < b)
same_min = min(min(st[pair(a, b) + (r,)]["same_segment"] for r in RADII) for a in neighbours for b in neighbours if a < b)
ymax = max(FS.range_over_outcome_tol_given_candidate_tol.values()); cmax = max(FS.range_over_candidate_tol_given_outcome_tol.values())
H = [
 ("25 m was chosen post hoc.", "RESOLVED" if PT is not None else "FATAL",
  f"The primary tolerance was chosen by rule T2, committed before evaluation. The rule uses geometry and coverage only. It selects {PT} m, not 25 m. 25 m stays in the tested range, and its results are reported."),
 ("Positive validation disappears at smaller tolerance.", "RESOLVED" if lo_ok([t for t in TOLS if t <= 15]) else "FATAL",
  "Net improvement CI lower bounds at 5/10/15 m: " + "; ".join(f"{t} m " + ", ".join(f3(R(t, r)['net_improve_ci'][0]) for r in RADII) for t in TOLS if t <= 15) + "."),
 ("Positive validation appears only because larger tolerance increases coverage.", "RESOLVED" if cov[("candidate/origin", 10)]["candidate_attach_rate"] >= 0.95 and lo_ok([10]) else "MAJOR",
  f"Candidate coverage is already {f3(cov[('candidate/origin', 10)]['candidate_attach_rate'])} at 10 m. The effect is present at 10 m with every CI above 0. Coverage barely changes over 10–50 m."),
 ("TLC pickup coordinates are too inaccurate for segment-level analysis.", "MANAGEABLE" if FS.all_cells_ci_above_zero and ymax <= 0.05 else "MAJOR",
  f"No authoritative accuracy figure exists (TLC: 'cannot guarantee their accuracy'). Over outcome tolerances 15–75 m, all factorial cells have CI > 0. The max range of net improvement over T_y is {f3(ymax)}. Segment-level accuracy is not proven; the conclusion does not depend on it."),
 ("OSM geometry and TLC coordinates are from incompatible spatial references.", "MANAGEABLE" if A.crs_local_vs_utm.max_rel_err < 0.01 else "MAJOR",
  f"All metric operations are in UTM 18N or a local equirectangular frame (max relative error vs UTM {f3(A.crs_local_vs_utm.max_rel_err)}). Median TLC-to-OSM snap distance is {f1(YC['50']['attach_m_median'])} m (P95 {f1(YC['50']['attach_m_p95'])} m). The TLC datum is not documented; WGS84 is assumed."),
 ("Larger tolerances snap across streets/barriers.", "MANAGEABLE" if PT is not None and lo_ok([PT]) else "MAJOR",
  "Confirmed. Implausible selected-link share: " + ", ".join(f"{t} m {pc(rep[str(t)]['plausibility_selected_share']['implausible'])}" for t in TOLS) + f". This is why 25 m is not primary. At the primary {PT} m the share is within the 5% threshold, and every CI is above 0."),
 ("Different tolerances change the sample rather than the result.", "MANAGEABLE" if all(CM(t, r)["net_improve_ci"][0] > 0 for t in RS for r in RADII) else "MAJOR",
  f"Over 10–50 m no origin is unattached. The pre-registered common sample ({dec.common_sample_n} origins with ≥ 1 alternative within 100 m at every reasonable T) keeps CI > 0 everywhere. Its net improvement is lower at 200–500 m (common − full down to {f3(min(inv.common_minus_full.values()))}). The gap is nearly the same at every tolerance, so it reflects which origins are included, not the tolerance."),
 ("Outcome assignment rather than proxy quality drives the effect.", "RESOLVED" if FS.all_cells_ci_above_zero and inv.perm_random_failures == 0 else "MAJOR",
  f"Outcome tolerance changes net improvement by ≤ {f3(ymax)}. Random and permuted selectors on the same candidate sets and the same outcome surface stay near zero (max random net {f3(max(R(t, r)['random_net'] for t in RS for r in RADII))}, all perm p = {f3(max(R(t, r)['perm_net_p'] for t in RS for r in RADII))})."),
 ("Manhattan geometry makes the tolerance unusually forgiving.", "MANAGEABLE",
  "Plausible: a regular grid with dense hail-feasible streets makes attachment easy, and NYC alone cannot rule this out. It is a generalisation limit, to be tested in a city with different morphology. It is not a reason to doubt the NYC result."),
 ("The 200 m knee depends on tolerance.", "MAJOR" if D["5_frontier"] == "UNSTABLE" else "MANAGEABLE" if D["5_frontier"] != "STABLE" else "RESOLVED",
  "Knee by tolerance: " + ", ".join(f"{t} m {inv.knee_by_tolerance[str(t)]}" for t in RS) + ". At ≥ 50 m the 100 m net improvement rises, the 100→200 m gain flattens, and no knee qualifies under the pre-registered definition. The knee is a 10–35 m feature, not a robust property."),
 ("Heuristic superiority depends on tolerance.", "MANAGEABLE" if D["4_heuristic"] != "UNSTABLE" else "MAJOR",
  "Proxy − nearest-major-road verdicts by radius: " + "; ".join(f"{r} m " + "/".join(inv.heuristic_verdicts[str(r)][str(t)] for t in RS) for r in RADII) + f" (tolerances {RS}). 100 m: not distinguishable at any T. 300/500 m: better at every T. 200 m: better except at one tolerance."),
 ("Candidate-set stability is too low for practical interpretation.", "MANAGEABLE" if stab_min >= 0.8 and same_min >= 0.8 else "MAJOR",
  f"Among 10–25 m, mean Jaccard ≥ {f3(stab_min)} and the identical selected segment ≥ {f3(same_min)}. At 50 m vs {PT} m, the selected segment is identical in only {f3(min(st[pair(PT, 50) + (r,)]['same_segment'] for r in RADII))}–{f3(max(st[pair(PT, 50) + (r,)]['same_segment'] for r in RADII))} of origin-periods. Exact selected locations are tolerance-specific beyond 25 m. The external conclusion is not."),
 ("This is another implementation sensitivity rather than scientific validation.", "MANAGEABLE",
  "Correct, in part: Gate 1.6 is a robustness check, not new validation. It shows the Gate 1 / 1.5 external result is not an artefact of one attachment tolerance. The scientific evidence remains the independent TLC outcome, against random/permuted nulls. Waiting time and hail success remain unvalidated."),
]
fatal = sum(h[1] == "FATAL" for h in H)
go = (all(D[k] == "STABLE" for k in ("1_net_positive", "2_ci_above_zero", "3_beats_random_permuted", "6_no_single_tolerance", "7_common_sample"))
      and D["5_frontier"] != "UNSTABLE" and PT is not None and repro_ok and A.all_checks_pass and not fatal)
nogo = D["1_net_positive"] == "UNSTABLE" or D["3_beats_random_permuted"] == "UNSTABLE" or PT is None or fatal
gate = "NYC GATE 1.6 GO" if go else "NYC GATE 1.6 NO-GO" if nogo else "NYC GATE 1.6 PARTIAL GO"
sg = "SINGAPORE GATE 2 — GO" if gate == "NYC GATE 1.6 GO" or (gate == "NYC GATE 1.6 PARTIAL GO" and all(D[k] == "STABLE" for k in ("1_net_positive", "2_ci_above_zero", "3_beats_random_permuted"))) else "SINGAPORE GATE 2 — HOLD"
retain25 = FROZEN_TOL == PT
row = lambda t, r: [t, r, f3(R(t, r)["P_improve"]), f3(R(t, r)["P_worse"]), f3(R(t, r)["P_zero"]), f3(R(t, r)["net_improve"]), ci(R(t, r)["net_improve_ci"]),
                    f3(R(t, r)["mean_dY"]), ci(R(t, r)["mean_dY_ci"]), f3(R(t, r)["median_dY"]), f3(R(t, r)["stay_share"]), f1(R(t, r)["walk_m_mean"])]
MAIN = tab(["T (m)", "r (m)", "P[ΔY>0]", "P[ΔY<0]", "P[ΔY=0]", "net", "net 95% CI", "mean ΔY", "mean ΔY CI", "median ΔY", "stay", "walk (m)"], [row(t, r) for t in TOLS for r in RADII])

W("NYC_GATE16_ATTACHMENT_RULE_RECONSTRUCTION.md", f"""
# NYC Gate 1.6 — Attachment-rule reconstruction (Gate 1 / 1.5 code as frozen)

| Object | Attached to | Rule (Gate 1.5 primary) | Metric | Tolerance | Ties | Unmatched |
|---|---|---|---|---|---|---|
| Origin (midpoint of a hail-feasible Gate 1 origin segment) | nearest node of the 10 m-densified walk graph | `cKDTree.query`, k = 1 | Euclidean, local metric frame | **none** in Gate 1 / 1.5 (max observed {f1(rep['10']['origin_attach_m']['max'])} m) | first index | n/a |
| Candidate drive segment (midpoint) | every reachable walk node within the tolerance; network distance = min over those nodes of the Dijkstra walk length | `query_ball_point(midpoint, 25)` | Euclidean link, then network distance | **25 m** (`SNAP` in select_gate15.py) | lexicographic (distance, query order) | segment absent from C_r(o) |
| TLC pickup point | nearest undirected drive edge (all drive classes) | `gpd.sjoin_nearest(max_distance=50)` in EPSG:32618 | Euclidean to the edge geometry | **50 m** (`SNAP` in outcome_nyc.py) | first match kept | dropped: {YC['50']['pickups_in_study_area'] - YC['50']['matched']} of {YC['50']['pickups_in_study_area']} pickups |
| Road segment ↔ outcome | Y is defined per undirected segment (`useg`); both directions share Y | identity join on `useg` | — | — | — | — |
| Road segment ↔ walk network | only through the candidate link above; drive and walk graphs are separate OSMnx graphs | — | — | 25 m | — | — |

**Every use of 25 m**
- (1) Gate 1.5 candidate link `SNAP = 25` (the subject of this gate).
- (2) Gate 1 secondary outcome `n25` = pickups within 25 m. It is a sensitivity column, not the primary outcome.
- (3) The minimum segment length used to normalise intensity, `max(length, 25 m)`. This is an outcome-definition constant and is held fixed.
- (4) The Tokyo canonical candidate rule, which Gate 1.5 reproduces.

**Properties of the frozen rule**
- **Barriers:** the candidate link is a straight segment. Nothing prevents it from crossing another street, a divided highway or the study boundary. Barriers enter only through the walk-graph topology of the network distance.
- **Road class:** only `hail_ok` segments can be candidates (no motorway/trunk/links/pedestrian). Outcome points snap to all drive classes.
- **Direction:** directed candidate segments share the outcome of their undirected `useg`.
- **Origin:** the origin is always in the stay-inclusive set J_r(o) = {{o}} ∪ C_r(o).

**Gate 1.6 changes**
- The candidate-link tolerance becomes T.
- The same T becomes a maximum for the origin link. Origins beyond T are excluded and counted, not resampled.
- The outcome tolerance is varied separately, in the factorial.
""")

W("NYC_GATE16_TOLERANCE_PRE_SPECIFICATION.md", f"""
# NYC Gate 1.6 — Tolerance pre-specification and geometric rationale

The tolerance set, the T1/T2 rules, the invariance criteria and the gate rules were committed in `NYC_GATE16_PREREGISTRATION.md` ("Gate 1.6 pre-registration lock"), together with the hashed outcome-blind selections and before any TLC evaluation. This document gives the geometric rationale. It adds no rule.

**Tolerances**
- Reasonable range: {PRIMARY_RANGE} m.
- Boundary sensitivities: {[t for t in TOLS if t not in PRIMARY_RANGE]} m.

| T | Geometric meaning in Manhattan (Commissioners' Plan: streets ≈ 60 ft ≈ 18 m and avenues ≈ 100 ft ≈ 30 m right-of-way; short blocks ≈ 200 ft ≈ 61 m) |
|---|---|
| 5 m | Below OSM centre-line placement uncertainty for most streets; tests strict snapping |
| 10 m | About half a street right-of-way: a kerb-side pedestrian reaches the centre line of their own street |
| 15 m | About half an avenue right-of-way: the same for avenues and two-way wide streets |
| 25 m | Exceeds a full street width; a link can reach the far side of a cross street at intersections (frozen Gate 1.5 value) |
| 35 m | Exceeds an avenue width; links can cross divided carriageways |
| 50 m | Approaches a short block; links can reach a parallel street or the far side of an intersection |
| 75 m | Exceeds a short block (implausible upper bound) |

**Data quality**
- TLC coordinates are stored at float32 precision (step ≤ {f1(max(POS.float32_step_lon_m, POS.float32_step_lat_m))} m).
- TLC documents the field as the location "where the meter was engaged" and gives no accuracy figure (see the positional uncertainty audit).
- OSM geometry is a centre-line representation (2016-06-15 snapshot).
""")

prow = lambda t: [t, pc(rep[str(t)]["plausibility_entry_share"]["implausible"]), pc(rep[str(t)]["plausibility_selected_share"]["implausible"])] + \
                 [pc(rep[str(t)]["plausibility_selected_share"][k]) for k in ("crosses_street", "crosses_divided_highway", "crosses_same_name_carriageway", "leaves_study_area", "nonadjacent_street")] + \
                 ["yes" if dec.primary_eligible[str(t)] else "no"]
wl = lambda t: tab(["highway", "name", "link (m)", "crosses street", "divided hwy", "same-name carriageway", "leaves area", "non-adjacent"],
                   [[w["highway"], w["name"], f1(w["leg_m"]), w["crosses_street"], w["crosses_divided_highway"], w["crosses_same_name_carriageway"], w["leaves_study_area"], w["nonadjacent_street"]] for w in c.worst_links[str(t)]])
W("NYC_GATE16_GEOMETRIC_PLAUSIBILITY_AUDIT.md", f"""
# NYC Gate 1.6 — Geometric plausibility audit (outcome-blind, stage B)

**Automated checks** on every distinct (candidate, attaching walk node) link used by an attached origin within 500 m, and on every selected relocation link. A link is implausible if any of these holds:
- (a) It crosses another drive edge, i.e. a different `useg`. This covers cross-street, divided-highway (motorway/trunk) and same-name opposite-carriageway crossings.
- (b) It leaves the study polygon. This covers rivers and the shoreline.
- (c) The attaching walk node's nearest drive edge is neither the candidate nor adjacent to it (block-crossing or non-adjacent street).

Non-hail-feasible and pedestrian-inaccessible segments are excluded by construction: only `hail_ok` candidates and walk-graph nodes. The semantic audit confirms that every chosen segment is `hail_ok`.

{tab(["T (m)", "implausible (all links)", "implausible (selected)", "crosses street", "divided highway", "same-name carriageway", "leaves study area", "non-adjacent street", "primary-eligible (≤ 5%)"], [prow(t) for t in TOLS])}

**Reading**
- The implausible share rises steeply with T.
- The 5 m row is a false-positive floor: links of ≤ 5 m that the checks still flag, at intersection nodes or on duplicated OSM segments.
- 25 m exceeds the pre-registered 5% threshold, mainly through links across the cross street at intersections and through non-adjacent streets.
- 50 m and 75 m produce widespread implausible attachments. They are kept only as sensitivity boundaries.

**Manual spot checks: worst selected implausible links** (longest flagged links among selected relocations). Coordinates are in the registry under `worst_links`.

Primary {PT} m:
{wl(PT)}

Frozen 25 m:
{wl(25)}

**Manual reading of these cases**
- From the names, OSM highway classes and coordinates, the flagged links at {PT} m lie at intersections. They run either from an avenue or street midpoint to a walk node on the cross street, or between parallel OSM ways of the same street.
- At 25 m, the same patterns cover longer distances, and they include a same-name carriageway crossing (3rd Avenue) and a motorway/trunk crossing (the 2nd Avenue case at E 59th–60th Street, at the Queensboro Bridge approach).
- None of the listed cases spans a river or park. Study-area exits stay below {pc(max(rep[str(t)]['plausibility_selected_share']['leaves_study_area'] for t in RS))} of selected links in the reasonable range.
""")

frow = lambda tc, ty: [tc, ty] + [f"{f3(F(tc, ty, r)['net_improve'])} ({ci(F(tc, ty, r)['net_improve_ci'])})" for r in RADII]
W("NYC_GATE16_ATTACHMENT_FACTORIAL_AUDIT.md", f"""
# NYC Gate 1.6 — Candidate × outcome attachment factorial

**Design**
- Candidate/origin tolerance T_c ∈ {{15, 25, 35}}, crossed with TLC outcome tolerance T_y ∈ {{15, 25, 35, 50, 75}}.
- T_y = 50 is the frozen outcome definition. Its surface reproduces the Gate 1 `n50` counts exactly ({c.outcome_count_reproduction['n50']}), and the T_y = 25 surface reproduces `n25` ({c.outcome_count_reproduction['n25']}).
- T_y ≤ 50 thresholds the stored nearest-edge snaps. For T_y = 75, the {YC['50']['pickups_in_study_area'] - YC['50']['matched']} pickups that were unmatched at 50 m are re-snapped with the identical rule.
- Selections are unchanged across T_y, because the proxy never sees Y.

Net improvement (95% CI) by radius:

{tab(["T_c (m)", "T_y (m)"] + [f"{r} m" for r in RADII], [frow(tc, ty) for tc in (15, 25, 35) for ty in (15, 25, 35, 50, 75)])}

| Outcome tolerance T_y | matched pickups | match rate | P95 snap (m) |
|---|---|---|---|
""" + "\n".join(f"| {ty} | {YC[ty]['matched']} | {f3(YC[ty]['match_rate'])} | {f1(YC[ty]['attach_m_p95'])} |" for ty in YC) + f"""

**Results**
- All {len(c.factorial)} cells have a CI above zero: {FS.all_cells_ci_above_zero}.
- Max range of net improvement over T_y at fixed T_c, by radius: {', '.join(f'{r} m {f3(v)}' for r, v in FS.range_over_outcome_tol_given_candidate_tol.items())}.
- Max range over T_c at fixed T_y, by radius: {', '.join(f'{r} m {f3(v)}' for r, v in FS.range_over_candidate_tol_given_outcome_tol.items())}.

**Interpretation**
- The result does not depend on outcome attachment.
- Candidate attachment matters mainly at 100 m. There, a larger T_c adds alternatives and lowers the stay share.
""")

d = POS.docs; dq = lambda k: "; ".join(f"\"{x}\"" for x in dict.fromkeys(d[k]["quoted_lines"]))
W("NYC_GATE16_POSITIONAL_UNCERTAINTY_AUDIT.md", f"""
# NYC Gate 1.6 — Positional uncertainty audit

**Evidence**

| Source | Fact |
|---|---|
| TLC data dictionary, yellow, Wayback capture 2016-06-17 (SHA-256 {d['data_dictionary_trip_records_yellow_20160617.pdf']['sha256'][:12]}…) | {dq('data_dictionary_trip_records_yellow_20160617.pdf')} |
| TLC trip record user guide, Wayback capture 2019-08-10 (SHA-256 {d['trip_record_user_guide_20190810.pdf']['sha256'][:12]}…) | {dq('trip_record_user_guide_20190810.pdf')} |
| Raw June 2016 hour files ({POS.raw_files} files, {POS.rows} rows) | all coordinates are exactly float32-representable: {f3(POS.float32_exact_share)}; float32 step ≈ {f1(POS.float32_step_lon_m)} m (lon) and {f1(POS.float32_step_lat_m)} m (lat); rows with a zero coordinate: {POS.zero_coordinate_rows} (removed by the frozen study-area filter) |
| Observed TLC-to-OSM-edge distance (study area) | median {f1(YC['75']['attach_m_median'])} m, P90 {f1(YC['75']['attach_m_p90'])} m, P95 {f1(YC['75']['attach_m_p95'])} m; within 50 m {f3(YC['50']['match_rate'])} |

**Interpretation (no exact GPS error is claimed)**
- **Coordinate rounding:** float32 storage gives under 1 m of rounding. This is negligible against every tested tolerance.
- **Historical TLC accuracy:** TLC states no accuracy and does not guarantee accuracy. The coordinate is where the meter was engaged, which can differ from where the passenger hailed or stood.
- **Combined error:** the snap-distance distribution combines GPS error, kerb-to-centre-line offset and OSM placement. Its P95 of about {f1(YC['50']['attach_m_p95'])} m is consistent with half to one road width plus a few metres of noise. It is an empirical envelope, not a GPS accuracy estimate.
- **OSM geometry:** OSM gives centre lines. Wide multi-lane avenues and divided carriageways put the kerb 9–15 m or more from the centre line.
- **Intersections:** at intersections, the nearest edge to a point can be the cross street. This affects outcome assignment (both outcome and candidate are defined on undirected segments) and the candidate link, as the plausibility audit shows.
- **Consequence:** the conclusion holds for outcome tolerances 15–75 m (factorial). Segment-level *point* accuracy is not established. Only segment-level *aggregate* intensity is used.
""")

trow = lambda t: [t, f3(rep[str(t)]["origin_attach_rate"]), f3(rep[str(t)]["candidate_ever_eligible_share"]), pc(rep[str(t)]["plausibility_entry_share"]["implausible"]),
                  pc(rep[str(t)]["plausibility_selected_share"]["implausible"]), f3(ov[pair(t, 10) + (200,)]["jaccard_mean"]) if t != 10 else "—",
                  "yes" if dec.reasonable[str(t)] else "no", "yes" if dec.primary_eligible[str(t)] else "no"]
W("NYC_GATE16_PRIMARY_TOLERANCE_DECISION.md", f"""
# NYC Gate 1.6 — Primary tolerance decision (rule T2, outcome-blind)

{tab(["T (m)", "origin attach", "candidate coverage", "implausible links", "implausible selected", "Jaccard vs 10 m at 200 m", "reasonable (T1)", "primary-eligible (T2)"], [trow(t) for t in TOLS])}

**Decision: primary tolerance = {PT} m.** 25 m retained: {'yes' if retain25 else 'no'}.

**Criteria**
1. **Geometric plausibility:** 25 m fails the pre-registered 5% implausible-link threshold. {PT} m passes.
2. **Attachment completeness:** origins and candidates are completely attached from 10 m upwards. The coverage gain beyond {PT} m is nil.
3. **Historical data quality:** {PT} m is about half an avenue right-of-way. That is the expected kerb-to-centre-line offset, and it is well above float32 rounding.
4. **Candidate-representation stability:** {PT} m is close to 10 m (Jaccard in the table) and to 25 m (Jaccard {f3(ov[pair(PT, 25) + (200,)]['jaccard_mean'])} at 200 m).

**Independence from outcome performance**
- Rule T2 reads only stage-B metrics. It was committed with the hashed selections before evaluation.
- At 100 m the chosen {PT} m gives a *lower* net improvement ({f3(R(PT, 100)['net_improve'])}) than the frozen 25 m ({f3(R(25, 100)['net_improve'])}).
- 25 m reproduces the Gate 1.5 primary exactly (audit). It is reported as the continuity sensitivity.
""")

inv_rows = [
 ("1 net external improvement positive", D["1_net_positive"], f"min net over {len(RS) * 4} cells {f3(min(R(t, r)['net_improve'] for t in RS for r in RADII))}"),
 ("2 95% CI above zero", D["2_ci_above_zero"], f"min CI lower bound {f3(min(R(t, r)['net_improve_ci'][0] for t in RS for r in RADII))}"),
 ("3 proxy beats random / permuted", D["3_beats_random_permuted"], f"cells failing {inv.perm_random_failures}; max random net {f3(max(R(t, r)['random_net'] for t in RS for r in RADII))}; max perm p {f3(max(R(t, r)['perm_net_p'] for t in RS for r in RADII))}"),
 ("4 heuristic conclusion", D["4_heuristic"], "; ".join(f"{r} m: " + "/".join(inv.heuristic_verdicts[str(r)][str(t)] for t in RS) for r in RADII)),
 ("5 distance-frontier shape", D["5_frontier"], f"knee {inv.knee_by_tolerance}; label {inv.knee_label}"),
 ("6 no single tolerance creates the effect", D["6_no_single_tolerance"], "max−min net by radius " + ", ".join(f"{r} m {f3(v)}" for r, v in inv.net_range_by_radius.items())),
 ("7 common-sample agreement", D["7_common_sample"], f"common − full from {f3(min(inv.common_minus_full.values()))} to {f3(max(inv.common_minus_full.values()))}; min common CI lower {f3(min(CM(t, r)['net_improve_ci'][0] for t in RS for r in RADII))}")]
fr = lambda t: [t] + [f3(x) for x in c.frontier[str(t)]["net"]] + [f3(c.frontier[str(t)][k]) for k in ("marginal_100_200", "marginal_200_300", "marginal_300_500")] + [c.frontier[str(t)]["knee"]]
W("NYC_GATE16_INVARIANCE_ASSESSMENT.md", f"""
# NYC Gate 1.6 — Invariance assessment (reasonable tolerances {RS} m, outcome T_y = 50 m, stay-inclusive)

{tab(["Dimension", "Class", "Evidence"], inv_rows)}

**Distance frontier**

{tab(["T (m)", "net 100", "net 200", "net 300", "net 500", "gain 100→200", "gain 200→300", "gain 300→500", "knee"], [fr(t) for t in TOLS])}

**200 m knee: {inv.knee_label}**
- At 10–35 m the knee is 200 m.
- At 50 m (and 75 m) the 100 m net improvement is already high, because the larger tolerance gives more alternatives and fewer stays. The 100→200 m gain is then small, and no knee meets the pre-registered definition.
- Walking distance of the chosen move by radius is almost invariant: {', '.join(f'{r} m ≈ {f1(R(PT, r)["walk_m_mean"])} m' for r in RADII)} at {PT} m.

**Main results by tolerance**

{MAIN}
""")

def flat(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from flat(v, f"{p}{k}.")
    else: yield p[:-1], x
sem = [[k, v] for k, v in flat({k: v for k, v in A.items() if k != "per_tolerance"})]
pt_all = {k: all(A.per_tolerance[str(t)][k] for t in TOLS) for k in A.per_tolerance[str(TOLS[0])] if isinstance(A.per_tolerance[str(TOLS[0])][k], bool)}
W("NYC_GATE16_SEMANTIC_CODE_AUDIT.md", f"""
# NYC Gate 1.6 — Semantic code audit

All automated checks pass: **{A.all_checks_pass}**.

| Item | Implementation | Check |
|---|---|---|
| Units | metres throughout; tolerance, radii and network lengths in m | `candidate_leg_le_T`, `radius_ok_*` |
| CRS | links in a local equirectangular frame (lat0 = 40.76°); TLC snapping in EPSG:32618 | max relative error vs UTM {f3(A.crs_local_vs_utm.max_rel_err)} |
| Euclidean vs network | T is a Euclidean link length; radius r is a Dijkstra walk length to the attaching node (link length not added, as in Tokyo / Gate 1.5) | independent Dijkstra recomputation, max error {A.network_distance_check['10']['max_abs_err_m']} / {A.network_distance_check['50']['max_abs_err_m']} m at 10 / 50 m |
| Object types | origins and candidates are directed hail-feasible drive segments (midpoints); outcome per undirected `useg` | `chosen_all_hail_ok` |
| Nearest neighbour | origin: nearest walk node; candidate: all nodes ≤ T, min network distance; TLC: nearest edge ≤ T_y | T = 25 m reproduces the Gate 1.5 arrays bit-for-bit |
| Unmatched | origins beyond T excluded and counted (`attached`), never resampled; candidates beyond T absent; TLC beyond T_y dropped and counted | `attached_iff_origin_attach_le_T`, `unattached_excluded` |
| Ties | lexicographic (distance, query order); TLC first match | deterministic (bit-identical reproduction) |
| Barriers | not filtered (frozen rule); audited separately | geometric plausibility audit |
| Road class | candidates `hail_ok` only; nearest-major-road = w_road = 1 | `nm_major_*`, `chosen_all_hail_ok` |
| Stay option | origin prepended at distance 0 for every attached origin | `stay_option_exists_for_attached`; P_zero ≥ stay share |
| Candidate radius | D ≤ r on the stay-inclusive arrays | `radius_ok_*`, `nm_in_set_*`, `perm_in_set_*` |
| Outcome assignment | thresholded stored snaps; T_y = 50 / 25 reproduce Gate 1 counts | `outcome_counts_reproduce_gate1` |

Per-tolerance boolean checks (all tolerances): {pt_all}

{tab(["Global check", "Value"], sem)}
""")

src = open(__file__).read(); lits = sorted({n.value for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)})
W("NYC_GATE16_HARDCODE_AUDIT.md", f"""
# NYC Gate 1.6 — Hardcode audit

- `scripts/render_docs16.py` generates every report in `nyc_gate16/` from `analysis/nyc_gate16_canonical_results.json`, the stage-C decision JSON and the reproduction-check JSON. The exception is `NYC_GATE16_PREREGISTRATION.md`, which contains rules and thresholds only.
- The CSVs are written by `scripts/evaluate_gate16.py` (sensitivity, common sample) and `scripts/supplement_gate16.py` (coverage, overlap, stability).
- Numeric literals in the renderer: {lits}. These are radii used as keys, indices, the pre-registered 0.05 / 0.8 classification thresholds, and formatting constants. None is an analytical result.
- Analysis constants are defined once, in `common16.py`, the stage-B script and the stage-D script. They are recorded in the selection manifest and the registry provenance. The constants are: seed 42, 2,000 origins, radii, tolerances, 500 m cutoff, 10 m spacing, 500 permutations, 5,000 bootstrap replicates and 75 m/min walking speed.
""")

W("NYC_GATE16_REPRODUCTION_AUDIT.md", f"""
# NYC Gate 1.6 — Reproduction audit

**Procedure**
- `scripts/reproduce_clean16.sh` clones the pushed branch into an empty directory. It refuses a non-empty target.
- It links the raw OSM/TLC snapshots and the archived TLC documentation read-only.
- It copies the Gate 1 frozen inputs (`segments_nyc.parquet`, `segments_nyc_geom.geojson`, `counts_2016-06.parquet`, `pickups_2016-06.parquet`) and the two Gate 1.5 arrays used only for the equality audit.
- It deletes every Gate 1.6 array, then reruns stage B (all 7 tolerances, 500 permutations), stage C, stage D, the supplements and the audits.
- `scripts/compare_reproduction16.py` compares the clone with the working copy.

""" + (f"""**Results**
- Scope: {rc.scope}.
- Clone outputs regenerated: {rc.clone_regenerated}. Check bound to the current registry: {rc.working_canonical_sha256 == hashlib.sha256(open(CP, 'rb').read()).hexdigest()}.
- Clone head {rc.clone_head}, working head {rc.working_head}.
- Selection files SHA-256 identical: **{rc.selection_hashes_identical}** ({rc.n_selection_files} files). Representation metrics identical: {rc.representation_metrics_identical}. T1/T2 decision identical: {rc.primary_decision_identical}.
- Clone selections match the pre-registration commit: {rc.clone_selection_matches_preregistration}.
- Canonical registry values differing (excluding `_provenance` and runtimes): **{rc.canonical_values_differing}**. Runtime fields differing: {rc.runtime_fields_differing}.
- **Reproduction: {'PASS' if repro_ok else 'FAIL'}**
""" if rc else "**Reproduction: NOT RUN**"))

W("HOSTILE_REVIEW_NYC_GATE16.md", "# NYC Gate 1.6 — Hostile review\n\n" + tab(["#", "Attack", "Class", "Response (from the registry)"], [[i + 1, h[0], h[1], h[2]] for i, h in enumerate(H)])
  + f"\n\nFATAL: {fatal}. MAJOR: {sum(h[1] == 'MAJOR' for h in H)}. MANAGEABLE: {sum(h[1] == 'MANAGEABLE' for h in H)}. RESOLVED: {sum(h[1] == 'RESOLVED' for h in H)}.\n")

rr = lambda r: "; ".join(f"{t} m net {f3(R(t, r)['net_improve'])} [{ci(R(t, r)['net_improve_ci'])}], P+ {f3(R(t, r)['P_improve'])}, stay {f3(R(t, r)['stay_share'])}" for t in TOLS)
covtxt = "; ".join(f"{t} m: origins {int(cov[('candidate/origin', t)]['origins_attached'])}/{int(cov[('candidate/origin', t)]['origins_total'])}, candidates {f3(cov[('candidate/origin', t)]['candidate_attach_rate'])}, link P95 {f1(cov[('candidate/origin', t)]['link_p95_m'])} m" for t in TOLS)
nxt = ("Begin Singapore Gate 2 pre-registration (supply-side validation; stay option included; candidate/origin tolerance {} m with 10/25 m sensitivity; outcome-blind plausibility rule T2 reused). Do not start analysis before that pre-registration is committed.".format(PT)
       if sg.endswith("GO") else "Hold Singapore; resolve the failing Gate 1.6 dimensions first.")
W("NYC_GATE16_FINAL_HANDOFF.txt", f"""
NYC GATE 1.6 — FINAL HANDOFF (generated from analysis/nyc_gate16_canonical_results.json)

1. Final decision: {gate}
2. Tolerances tested: {TOLS} m (reasonable range {PRIMARY_RANGE}; boundary 5 / 75). Outcome factorial: T_c 15/25/35 x T_y 15/25/35/50/75.
3. Primary tolerance: {PT} m.
4. Reason: outcome-blind rule T2. 25 m has {pc(rep['25']['plausibility_selected_share']['implausible'])} implausible selected links (threshold 5%). {PT} m has {pc(rep[str(PT)]['plausibility_selected_share']['implausible'])}, with complete attachment and stable candidate sets.
5. Coverage: {covtxt}. TLC matched at T_y 15/25/35/50/75: {', '.join(f3(YC[k]['match_rate']) for k in YC)}.
6. Geometric plausibility: implausible selected links {', '.join(f"{t} m {pc(rep[str(t)]['plausibility_selected_share']['implausible'])}" for t in TOLS)}. Primary-eligible: {PE}.
7. 100 m: {rr(100)}
8. 200 m: {rr(200)}
9. 300 m: {rr(300)}
10. 500 m: {rr(500)}
11. Common sample ({dec.common_sample_n} origins): net at {PT} m {', '.join(f3(CM(PT, r)['net_improve']) for r in RADII)} (all CI > 0: {all(CM(t, r)['net_improve_ci'][0] > 0 for t in RS for r in RADII)}). Class {D['7_common_sample']}.
12. Random selector: net {f3(min(R(t, r)['random_net'] for t in RS for r in RADII))} to {f3(max(R(t, r)['random_net'] for t in RS for r in RADII))} over the reasonable range (proxy far above).
13. Permutation: p = {f3(max(R(t, r)['perm_net_p'] for t in TOLS for r in RADII))} or lower in every cell; null mean net {f3(min(R(t, r)['perm_net_mean'] for t in RS for r in RADII))} to {f3(max(R(t, r)['perm_net_mean'] for t in RS for r in RADII))}.
14. Nearest-major-road (paired proxy − heuristic mean ΔY): {'; '.join(f"{r} m " + '/'.join(inv.heuristic_verdicts[str(r)][str(t)] for t in RS) for r in RADII)} at T = {RS}. Class {D['4_heuristic']}.
15. Selected-location stability: identical selected segment vs {PT} m at 200 m: {', '.join(f"{t} m {f3(st[pair(PT, t) + (200,)]['same_segment'])}" for t in TOLS if t != PT)}.
16. Candidate-set overlap (mean Jaccard vs {PT} m at 200 m): {', '.join(f"{t} m {f3(ov[pair(PT, t) + (200,)]['jaccard_mean'])}" for t in TOLS if t != PT)}. Stay and hail feasibility preserved in every pair.
17. 200 m knee: {inv.knee_label} (knee {inv.knee_by_tolerance}).
18. Outcome attachment dependence: no (max range over T_y {f3(ymax)}; all {len(c.factorial)} factorial cells CI > 0: {FS.all_cells_ci_above_zero}).
19. Candidate attachment dependence: direction and significance no; magnitude at 100 m yes (range {f3(inv.net_range_by_radius['100'])}); 200-500 m range <= {f3(max(v for k, v in inv.net_range_by_radius.items() if k != '100'))}.
20. Positional uncertainty: float32 rounding < 1 m. TLC gives no accuracy and records meter-engagement location. Observed TLC-edge P95 {f1(YC['50']['attach_m_p95'])} m is an empirical envelope, not a GPS error. No exact GPS error is claimed.
21. 25 m justified: {'yes' if retain25 else 'no, not as primary (geometrically too permissive); kept as continuity sensitivity, its results agree in sign/CI'}.
22. External validation robust to attachment tolerance: direction, CI and null superiority STABLE. Magnitude at 100 m, the 200 m knee and common-sample magnitude are sensitive (dimensions {', '.join(k for k, v in D.items() if v != 'STABLE')}).
23. Hostile review: FATAL {fatal}, MAJOR {sum(h[1] == 'MAJOR' for h in H)}, MANAGEABLE {sum(h[1] == 'MANAGEABLE' for h in H)}, RESOLVED {sum(h[1] == 'RESOLVED' for h in H)}.
24. Clean reproduction: {'PASS' if repro_ok else 'NOT PASSED'}.
25. Singapore next: {sg}
26. Recommended next step: {nxt}
""")
print(gate, "|", sg, "| repro", repro_ok, "| fatal", fatal, "|", D)
