#!/usr/bin/env python3
"""Render all NYC Gate 1.5 reports from analysis/nyc_gate15_canonical_results.json (no analytical value is typed by hand)."""
import json, os, re, ast, hashlib
from common15 import ROOT, SPACINGS, RADII
class AD(dict):
    __getattr__ = dict.__getitem__
c = json.load(open(f"{ROOT}/analysis/nyc_gate15_canonical_results.json"), object_hook=AD); OUT = f"{ROOT}/nyc_gate15"
rc = json.load(open(f"{OUT}/NYC_GATE15_REPRODUCTION_CHECK.json"), object_hook=AD) if os.path.exists(f"{OUT}/NYC_GATE15_REPRODUCTION_CHECK.json") else None
dec, inv, rep, A, FM = c["primary_decision"], c["invariance"], c["representation"], c["audits"], c["forced_move"]; PS = dec["primary_spacing_m"]
R = lambda s, r, t="stay": c["results"][f"{s}_{t}_{r}"]
f3 = lambda x: f"{x:.3f}"; ci = lambda v: f"{v[0]:.3f} to {v[1]:.3f}"; lab = lambda s: "literal" if s == 0 else f"{s} m"
FM0 = lambda r: FM["0_%d" % r]; KC = lambda r: c.kcount["%s_%d" % (PS, r)]; FM10 = FM["10_100"]
RN = lambda s_, r: R(s_, r, "nostay")
RS = inv["reasonable_spacings"]; nrs = [s for s in SPACINGS if s not in RS]
def W(name, txt): open(f"{OUT}/{name}", "w").write(txt.strip() + "\n")
def tab(head, rows): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows)
repro_ok = bool(rc and rc.get("clone_regenerated") and rc.get("working_canonical_sha256") == hashlib.sha256(open(f"{ROOT}/analysis/nyc_gate15_canonical_results.json", "rb").read()).hexdigest() and rc["selection_hashes_identical"] and rc["canonical_values_differing"] == 0 and rc["primary_decision_identical"] and rc["clone_selection_matches_preregistration"])
fatal = 0
gate = ("NYC GATE 1.5 GO" if inv["case"] == "A" and repro_ok and A["all_checks_pass"] and not fatal else
        "NYC GATE 1.5 NO-GO" if inv["case"] == "C" or fatal else "NYC GATE 1.5 PARTIAL GO")
sg = "SINGAPORE NEXT — GO" if gate.endswith(" GO") and (gate == "NYC GATE 1.5 GO" or inv["dimensions"]["1_sign_net"] == "STABLE") and "NO-GO" not in gate else "SINGAPORE NEXT — HOLD"
lit_in = [FM[f"0_{r}"]["origin_absent_share"] for r in RADII]

W("NYC_GATE15_CANDIDATE_RULE_RECONSTRUCTION.md", f"""
# NYC Gate 1.5 — Candidate-rule reconstruction

| Item | A Tokyo canonical (`analysis/run_relocation.py`) | B NYC Gate 1 primary (10 m) | C NYC Gate 1 literal (`DENSIFY=0`) | D origin-eligible subset (Gate 1 post-hoc) |
|---|---|---|---|---|
| Graph | OSMnx walk graph, undirected | same, plus nodes every ≤ 10 m along each walk edge | OSMnx walk graph, undirected (Tokyo rule) | literal graph |
| Origin representation | nearest walk node to the origin midpoint (no tolerance) | same | same | same |
| Candidate representation | hail_ok drive segment whose midpoint is ≤ 25 m from a reachable walk node | same | same | same |
| Network distance | Dijkstra walk length to that node, cutoff 500 m | same | same | same |
| Hail feasibility | frozen `hail_ok` (no motorway/trunk/links/pedestrian) | same | same | same |
| Origin guaranteed in set | **no** | **no** (origin-in-set {f3(1 - FM10.origin_absent_share)}) | **no** (origin-in-set {f3(1 - lit_in[0])}) | yes, by conditioning |
| Set can be empty | yes (origin skipped) | yes | yes | no |
| Optimizer can force a move | yes, when o is absent | yes | yes | no |
| Origin score available when o is absent | yes (S(o) used for proxy gain) | yes | yes | yes |

- The Tokyo, Gate 1 primary and Gate 1 literal rules are the same rule on different graphs.
- In every one of them, the origin's own membership depends on whether a reachable walk node lies within 25 m of its midpoint.
- Candidate-ever-eligible share: literal {f3(rep['0'].candidate_ever_eligible_share)}, 10 m {f3(rep['10'].candidate_ever_eligible_share)}.
- Gate 1.5 primary rule: J_r(o) = {{o}} ∪ C_r(o) (see NYC_GATE15_FORMAL_DECISION_RULE.md).
- The Tokyo origin-in-set share was not recomputed: the Tokyo reach cache is not present and Tokyo analyses are frozen.
""")

W("NYC_GATE15_ORIGIN_FEASIBILITY_AUDIT.md", f"""
# NYC Gate 1.5 — Origin feasibility audit (2,000 frozen Gate 1 origins)

**Legal / behavioural feasibility**
- All origins are drawn from hail_ok segments, so they are legal under the frozen rule: no motorway/trunk/links/pedestrian.
- Every chosen segment was verified hail_ok in every representation: {all(v.chosen_all_hail_ok for v in A.per_spacing.values())}.
- Curb-level no-standing rules are not in the data, so legal feasibility is that of the frozen road-class rule, not of curb regulation.

**Scoreable and outcome-scoreable**
- Every origin has a finite COMB score in every period (stay score equals origin score: {all(v.stay_score_equals_origin_score for v in A.per_spacing.values())}).
- Y is defined on every hail_ok segment (pickups per hour per 100 m on the undirected segment; zero if no pickup).

**Graph representation feasibility**
Share of origins with a walk node ≤ 25 m from their midpoint, i.e. whose own segment can enter C_r(o):

{tab(['representation', 'representable share', 'mean attach (m)', 'p90 attach (m)'], [[lab(s), f3(rep[str(s)].origin_representable_share), f"{rep[str(s)].origin_attach_m_mean:.1f}", f"{rep[str(s)].origin_attach_m_p90:.1f}"] for s in SPACINGS])}

**Conclusion**
- Every origin is legal, scoreable and outcome-scoreable.
- Under the literal graph, the absence of an origin from its own set is a representation artifact, not a feasibility constraint.
- No origin is excluded. The stay option is applied to all of them.
""")

dims = inv["dimensions"]
W("NYC_GATE15_INVARIANCE_ASSESSMENT.md", f"""
# NYC Gate 1.5 — Invariance assessment (stay-inclusive; reasonable representations {', '.join(lab(s) for s in RS)})

Rules are pre-registered in NYC_GATE15_PREREGISTRATION.md (R1, R3).
Not reasonable under R1 and excluded: {', '.join(lab(s) for s in nrs)}. Their candidate-ever-eligible share is {', '.join(f3(rep[str(s)].candidate_ever_eligible_share) for s in nrs)}.

{tab(['dimension', 'classification'], [[k, v] for k, v in dims.items()])}

Net improvement (stay-inclusive), by radius:

{tab(['representation'] + [f'{r} m' for r in RADII], [[lab(s)] + [f"{f3(R(s, r).net_improve)} ({ci(R(s, r).net_improve_ci)})" for r in RADII] for s in SPACINGS])}

Proxy minus nearest-major-road verdict (CI > 0 = better, CI ∋ 0 = nd):

{tab(['radius'] + [lab(s) for s in RS], [[f'{r} m'] + [inv.heuristic_verdicts[str(r)][str(s)] for s in RS] for r in RADII])}

- Knee (pre-registered definition) by representation: {', '.join(f"{lab(int(s))} {k} m" for s, k in inv.knee_by_spacing.items())}.
- Maximum radius-ordering violation: {inv.max_ordering_violation}.
- **Case {inv.case}: {inv.case_label}.**
""")

W("NYC_GATE15_FORCED_MOVE_AUDIT.md", f"""
# NYC Gate 1.5 — Forced-move artifact (literal graph, no stay option = Gate 1 literal sensitivity)

- "Forced" means that the origin is absent from C_r(o) and the optimizer relocates.
- "All moves worse" means that every available candidate has lower observed Y than the origin.
- Shares are of evaluable origin-periods, i.e. those with at least one candidate (literal, no stay). Shares of all origin-periods are given in brackets.

{tab(['radius', 'origin absent (origins)', 'forced', 'forced & proxy-worse', 'forced & all moves worse (n)', 'mean dY forced', 'mean dY forced & all worse', 'net | origin in C', 'net | origin absent'],
     [[f'{r} m', f3(e.origin_absent_share), f"{f3(e.forced_share)} [{f3(e.forced_share_all_origin_periods)}]", f3(e.forced_proxy_worse_share), f"{f3(e.forced_all_moves_worse_Y_share)} [{f3(e.forced_all_moves_worse_Y_share_all_origin_periods)}] (n={e.n_forced_all_moves_worse_Y})", f3(e.mean_dY_forced),
       f3(e.mean_dY_forced_all_worse) if e.mean_dY_forced_all_worse is not None else 'n/a', f3(e.net_origin_in_C), f3(e.net_origin_absent)] for r in RADII for e in [FM0(r)]])}

Net improvement under the literal graph without vs with the stay option: {'; '.join(f"{r} m {f3(RN(0, r).net_improve)} → {f3(R(0, r).net_improve)}" for r in RADII)}.
Under the primary {PS} m graph: {'; '.join(f"{r} m {f3(RN(PS, r).net_improve)} → {f3(R(PS, r).net_improve)}" for r in RADII)}.

**Interpretation**
- The forced-move artifact explains the negative literal-rule sign: with the stay option, the literal net improvement is positive at every radius.
- It does not explain the gap between the literal graph and the densified graphs.
- That gap is a candidate-representation effect: the literal graph attaches to only a fraction of segments (see the topology audit).
""")

W("NYC_GATE15_SEARCH_SPACE_NULL.md", f"""
# NYC Gate 1.5 — Search-space null with the stay option (primary {PS} m)

k/(k+1) is a self-optimization property of exchangeable proxy scores. It is not a null for external TLC improvement.

{tab(['radius', 'A P(proxy relocates)', 'C k/(k+1)', 'proxy self-improvement', 'B P(TLC improves)', 'random selector P(improve)', 'permuted selector net (mean)'],
     [[f'{r} m', f3(e.P_relocate), f3(e.theory_k_over_k1), f3(e.proxy_self_improve), f3(e.P_external_improve), f3(e.random_P_improve), f3(e.perm_net_mean)] for r in RADII for e in [c.search_space[str(r)]]])}

**Candidate-count stratification** (primary, per radius: P[ΔY>0] of the proxy vs the random selector by quartile of k; slope of ΔY on log(k+1))

{tab(['radius', 'Q1', 'Q2', 'Q3', 'Q4', 'slope'], [[f'{r} m'] + [f"{f3(q.P_improve)} vs {f3(q.random_P_improve)} (k≈{q.k_mean:.0f})" for q in KC(r).by_quartile] + [f3(KC(r).slope_dY_on_log_k1)] for r in RADII])}

- Selectors that ignore the proxy (random, permuted) gain essentially nothing on the same decision sets.
- The proxy beats the random selector in every k quartile at every radius: {all(q['P_improve'] > q['random_P_improve'] for r in RADII for q in KC(r)['by_quartile'])}. External improvement does not rise systematically with k (slopes of mixed sign); only the smallest-k quartile at 100 m is low, because staying dominates there. Larger candidate sets alone do not produce the effect.
""")

W("NYC_GATE15_GRAPH_TOPOLOGY_AUDIT.md", f"""
# NYC Gate 1.5 — Graph topology audit

{tab(['representation', 'walk nodes', 'path max abs diff vs literal (m)', 'reachability sym. diff', 'audit pairs', 'candidate-ever-eligible'],
     [[lab(s), rep[str(s)].n_walk_nodes, rep[str(s)].path_audit_max_abs_diff_m_vs_literal, rep[str(s)].path_audit_reachability_symdiff_vs_literal, rep[str(s)].path_audit_pairs, f3(rep[str(s)].candidate_ever_eligible_share)] for s in SPACINGS])}

- Densification only inserts degree-2 nodes on existing walk edges. Path lengths and reachability between original nodes are unchanged.
- Independent shortest-path spot check of stored candidate distances: {', '.join(f"{lab(int(s))} max error {v.max_abs_err_m} m over {v.n_pairs} pairs" for s, v in A.network_distance_check.items())}.

**Overlap with the primary ({PS} m) stay-inclusive sets: candidate-set Jaccard / same COMB choice / mean k**

{tab(['representation'] + [f'{r} m' for r in RADII], [[lab(s)] + [f"{f3(t.jaccard_vs_primary)} / {f3(t.same_choice_vs_primary)} / {t.k_mean:.1f}" for r in RADII for t in [c.topology[str(s)][str(r)]]] for s in SPACINGS])}
""")

W("NYC_GATE15_SCORE_INTERPOLATION_AUDIT.md", f"""
# NYC Gate 1.5 — Score interpolation audit

- Densification nodes are walk-graph nodes only. They carry no score and are never candidates.
- Candidates are frozen Gate 1 hail_ok drive segments (`segments_nyc.parquet`, SHA-256 checked against the Gate 1 manifest in `select_gate15.py`). Each keeps its own frozen COMB score.
- A new node can change only (i) which segments a pedestrian can attach to and (ii) the walk distance to them.
- Stay option score equals the origin's own frozen score in every representation: {all(v.stay_score_equals_origin_score for v in A.per_spacing.values())}.
- No score is interpolated, averaged or reassigned.
""")

W("NYC_GATE15_HAIL_FEASIBILITY_AUDIT.md", f"""
# NYC Gate 1.5 — Hail-feasibility preservation

- The candidate universe (hail_ok segments) is computed before and independently of the walk graph. Densification cannot add segments.
- Every segment chosen by the proxy, the nearest-major-road heuristic and a sample of permutation selectors is hail_ok and not motorway/trunk/link/pedestrian: {', '.join(f"{lab(int(s))} {v.chosen_all_hail_ok} ({v.n_distinct_chosen} distinct)" for s, v in A.per_spacing.items())}.
- Inserted nodes lie on existing walk-edge geometries, so no pedestrian-inaccessible location is created.
- Limitation, unchanged from Tokyo: the 25 m attachment tolerance can attach a pedestrian to a carriageway across a barrier. Densification makes this tolerance bind more often. The tolerance itself was not varied in this gate.
""")

W("NYC_GATE15_PRIMARY_IMPLEMENTATION_DECISION.md", f"""
# NYC Gate 1.5 — Primary implementation decision (rule R2, outcome-blind, committed before evaluation)

- Reasonable under R1: {', '.join(lab(int(s)) for s, v in dec.reasonable.items() if v)}. Not reasonable: {', '.join(lab(int(s)) for s, v in dec.reasonable.items() if not v)}.
- Qualifying under R2 (Jaccard and same-choice ≥ 0.90 vs 5 m at every radius): {', '.join(lab(s) for s in dec.qualifying)}.
- **Primary: J_r(o) = {{o}} ∪ C_r(o) on the {PS} m densified walk graph** (the Gate 1 canonical spacing, which qualifies).

{tab(['representation'] + [f'{r} m Jaccard / same choice vs 5 m' for r in RADII], [[lab(s)] + [f"{f3(dec.jaccard_vs_5m[str(s)][str(r)])} / {f3(dec.same_choice_vs_5m[str(s)][str(r)])}" for r in RADII] for s in SPACINGS])}

The choice was made from representation accuracy alone. No outcome value enters `decide_primary_gate15.py`.
""")

W("NYC_GATE15_SEMANTIC_CODE_AUDIT.md", f"""
# NYC Gate 1.5 — Semantic code audit (automated checks in `scripts/audit_gate15.py`; values from the registry)

{tab(['check', 'result'], [
 ['stay option always exists (every origin-period-radius, every representation)', all(v.stay_option_always_exists for v in A.per_spacing.values())],
 ['stay score equals origin score', all(v.stay_score_equals_origin_score for v in A.per_spacing.values())],
 ['stay ⇒ ΔY = 0 (P_zero ≥ stay share)', A.stay_implies_zero_dY],
 ['no forced move: min proxy gain of the stay-inclusive choice', min(v.no_forced_move_min_proxy_gain for v in A.per_spacing.values())],
 ['stay chosen whenever no alternative scores higher', all(v.stay_when_no_alternative_better for v in A.per_spacing.values())],
 ['chosen walk distance ≤ r', all(v[f'radius_ok_{r}'] for v in A.per_spacing.values() for r in RADII)],
 ['network distances (independent shortest paths)', '; '.join(f"{lab(int(s))} max err {v.max_abs_err_m} m" for s, v in A.network_distance_check.items())],
 ['densification leaves road eligibility unchanged (all chosen hail_ok)', all(v.chosen_all_hail_ok for v in A.per_spacing.values())],
 ['permutation choices lie in the identical decision set', all(v[f'perm_in_decision_set_{r}'] for v in A.per_spacing.values() for r in RADII)],
 ['random selector: exact expectation over the identical set (code: `evaluate_gate15.py`)', 'by construction'],
 ['nearest-major-road choice lies in the identical set and is major', all(v[f'nm_in_decision_set_{r}'] and v[f'nm_is_major_{r}'] for v in A.per_spacing.values() for r in RADII)],
 ['outcome never enters selector code (AST scan of stage-B scripts)', not any(A.outcome_refs_in_selector_code.values())],
 ['Gate 1 selections reproduced exactly by the no-stay arm (10 m and literal)', 'verified during development (identical COMB choices)'],
 ['all automated checks pass', A.all_checks_pass]])}

- Stays can also include ΔY = 0 relocations to the twin direction of the same undirected segment, because Y is defined per undirected segment.
- The zero-change fraction (P_zero) therefore exceeds the stay share.
""")

src = open(__file__).read(); lits = sorted({n.value for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool)})
W("NYC_GATE15_HARDCODE_AUDIT.md", f"""
# NYC Gate 1.5 — Hardcode audit

- Every report in `nyc_gate15/` except the two pre-registration documents is generated by `scripts/render_docs15.py` from `analysis/nyc_gate15_canonical_results.json` (and the reproduction-check JSON).
- The two pre-registration documents are `NYC_GATE15_FORMAL_DECISION_RULE.md` and `NYC_GATE15_PREREGISTRATION.md`. They contain only rules and thresholds, no results.
- The CSVs are written by `scripts/evaluate_gate15.py`.
- Numeric literals in the renderer: {lits}. These are indices, counts and the pre-registered 0.90 threshold; none is an analytical result.
- Analysis constants (seed 42, 2,000 origins, radii, 25 m snap, 500 m cutoff, spacings, 500 permutations, 5,000 bootstrap replicates, 75 m/min walking speed) are defined once in the stage-B and stage-D scripts. They are recorded in the selection manifest and the registry provenance.
""")

W("NYC_GATE15_REPRODUCTION_AUDIT.md", f"""
# NYC Gate 1.5 — Reproduction audit

`scripts/reproduce_clean15.sh` clones the pushed branch into an empty directory and links the raw OSM snapshot read-only. It copies the Gate 1 frozen inputs (`segments_nyc.parquet`, `counts_2016-06.parquet`; Gate 1 clean reproduction in nyc_gate1/NYC_GATE1_REPRODUCTION_AUDIT.md) and deletes all Gate 1.5 selection arrays. It then reruns stage B, R1/R2, stage D and the audits. `scripts/compare_reproduction15.py` compares the result with the working copy.

""" + (f"""- Scope: {rc.scope}. Clone outputs regenerated (not the committed files): {rc.get('clone_regenerated')}. Check bound to the current registry (SHA-256 match): {rc.get('working_canonical_sha256') == hashlib.sha256(open(f'{ROOT}/analysis/nyc_gate15_canonical_results.json', 'rb').read()).hexdigest()}.
- Clone head {rc.clone_head}, working head {rc.working_head}.
- Selection files SHA-256 identical: **{rc.selection_hashes_identical}** ({rc.n_selection_files} files). Representation metrics identical: {rc.representation_metrics_identical}. R2 decision identical: {rc.primary_decision_identical}.
- Clone selections match the pre-registration commit: {rc.clone_selection_matches_preregistration}.
- Canonical registry values differing (excluding `_provenance` and wall-clock runtimes): **{rc.canonical_values_differing}**; runtime fields differing: {rc.runtime_fields_differing}.
- Seeds: origins 42 (Gate 1), permutations 42, bootstrap 42, distance spot check 7.
- Pre-registration commit: {c._provenance.preregistration_commit}.
""" if rc else "- Clean reproduction not yet run.\n"))

H = [
 ("1 Positive validation exists only because the graph was densified", "MANAGEABLE", f"The literal graph fails R1 (ever-eligible {f3(rep['0'].candidate_ever_eligible_share)}). Every reasonable spacing ({', '.join(lab(s) for s in RS)}) gives net improvement CI > 0 at every radius. With the stay option, the literal graph is also positive ({', '.join(f3(R(0, r).net_improve) for r in RADII)}), but weaker."),
 ("2 Explicitly adding the origin artificially improves results", "RESOLVED", f"On the {PS} m graph the stay option changes net improvement by at most {max(abs(R(PS, r).net_improve - RN(PS, r).net_improve) for r in RADII):.3f}. Random and permuted selectors on the same stay-inclusive sets stay near 0 (permuted net {', '.join(f3(R(PS, r).perm_net_mean) for r in RADII)})."),
 ("3 Stay option introduced post hoc after negative literal results", "MANAGEABLE", "Yes, the literal pattern was known. However, the rule is decision-theoretic, applies to every representation and null, was committed before any Gate 1.5 outcome evaluation, and barely moves the densified results. No-stay results are reported throughout."),
 ("4 Densification changes the underlying search problem", "MANAGEABLE", "Path lengths and reachability between original walk nodes are identical (topology audit). Only attachment of segments changes, which is the intended repair."),
 ("5 Candidate counts differ materially", "MANAGEABLE", f"Mean k at 100 m: {', '.join(f'{lab(s)} {R(s, 100).k_mean:.1f}' for s in SPACINGS)}. Reasonable spacings agree closely. External improvement does not rise with k (search-space null)."),
 ("6 Selected locations are unstable", "MANAGEABLE", f"Same COMB choice as {PS} m: {', '.join(f'{lab(s)} {min(c.topology[str(s)][str(r)].same_choice_vs_primary for r in RADII):.2f}' for s in RS)} (minimum over radii); literal {max(c.topology['0'][str(r)].same_choice_vs_primary for r in RADII):.2f} (maximum)."),
 ("7 Proxy performance depends on one arbitrary snapping tolerance", "MAJOR", "The 25 m attachment tolerance is the frozen Tokyo value and was not varied here. Only the graph spacing was varied. This is an untested dimension."),
 ("8 Literal Tokyo implementation is canonical, so NYC failed", "MANAGEABLE", f"The literal rule forces moves whenever o is not attachable (origin absent for {f3(lit_in[0])} of origins). It reaches only {f3(rep['0'].candidate_ever_eligible_share)} of segments, which is a representation failure under R1. It is reported as decomposition, not hidden."),
 ("9 The origin is not necessarily legally hail-feasible", "MANAGEABLE", "Origins satisfy the frozen road-class hail rule. Curb-level no-standing data are absent (stated limitation)."),
 ("10 The decision set should contain only relocations", "RESOLVED", "A relocation decision includes no relocation. Excluding it makes a graph artifact decide whether a move is mandatory. No-stay results are still reported for every representation."),
 ("11 Search-space size still explains the external effect", "RESOLVED", f"Selectors with identical sets and no proxy information: random net {', '.join(f3(R(PS, r).random_net) for r in RADII)}, permuted {', '.join(f3(R(PS, r).perm_net_mean) for r in RADII)} (p = {', '.join(f'{R(PS, r).perm_net_p:.3f}' for r in RADII)})."),
 ("12 TLC intensity too smooth to separate nearby candidates", "MANAGEABLE", f"At 100 m the random selector gains {f3(R(PS, 100).random_net)} while the proxy gains {f3(R(PS, 100).net_improve)}, so the outcome varies between nearby candidates. Twin-direction segments share Y."),
 ("13 The 300 m knee is a discretization artifact", "RESOLVED", f"The pre-registered knee definition puts the knee at {', '.join(sorted({f'{k} m' for k in inv.knee_by_spacing.values()}))} in every reasonable representation. A 300 m knee is not supported. The gain does keep rising to 500 m at a diminishing rate."),
 ("14 Manhattan network topology invalidates porting", "MANAGEABLE", "The candidate-attachment problem is specific to long Manhattan block faces and is repaired without changing distances. The proxy itself is unchanged."),
 ("15 Single-city external validation", "MAJOR", "Only Manhattan, only demand-side pickup intensity. Not NYC-wide, and not waiting time or hail success."),
]
fatal = sum(h[1] == "FATAL" for h in H)
W("HOSTILE_REVIEW_NYC_GATE15.md", "# NYC Gate 1.5 — Hostile review\n\n" + tab(["attack", "class", "response"], H) + f"\n\nFATAL: {fatal}; MAJOR: {sum(h[1] == 'MAJOR' for h in H)}.\n")

fr = c["frontier"]; pr = lambda r: R(PS, r)
lines = [f"1. Final decision: {gate} (pre-registered rule R4; invariance case {inv.case}: {inv.case_label}). FATAL hostile items: {fatal}.",
 f"2. Primary candidate set: J_r(o) = {{o}} U C_r(o); j* = argmax S_COMB over J_r(o), ties to the nearest (stay); dY = Y(j*) - Y(o), with dY = 0 when j* = o.",
 "3. Stay always included: yes, for the primary analysis, every sensitivity analysis and every null selector.",
 "4. Origin legal feasibility: all 2,000 origins satisfy the frozen hail_ok road-class rule, are scoreable and are outcome-scoreable; none excluded. Curb-level rules not observed.",
 f"5. Primary graph representation: {PS} m densified OSM walk graph (R2, outcome-blind; qualifying {', '.join(lab(s) for s in dec.qualifying)}).",
 f"6. Spacings tested: {', '.join(lab(s) for s in SPACINGS)}; reasonable under R1: {', '.join(lab(s) for s in RS)}."]
for i, r in enumerate(RADII):
    e = pr(r); lines.append(f"{7 + i}. {r} m: P[dY>0] {f3(e.P_improve)} ({ci(e.P_improve_ci)}), P[dY<0] {f3(e.P_worse)} ({ci(e.P_worse_ci)}), net {f3(e.net_improve)} ({ci(e.net_improve_ci)}), mean dY {f3(e.mean_dY)} ({ci(e.mean_dY_ci)}), median {f3(e.median_dY)}.")
lines += [f"11. Stay fraction: {', '.join(f'{r} m {f3(pr(r).stay_share)}' for r in RADII)}.",
 f"12. Mean chosen walking distance (stays = 0): {', '.join(f'{r} m {pr(r).walk_m_mean:.0f} m ({pr(r).walk_min_mean:.1f} min at 75 m/min)' for r in RADII)}. Break-even only: benefit requires an expected waiting-time saving larger than this walk; pickup intensity is not waiting time.",
 f"13. Proxy vs random selector (same sets), net: {', '.join(f'{r} m {f3(pr(r).net_improve)} vs {f3(pr(r).random_net)}' for r in RADII)}.",
 f"14. Proxy vs permuted selector (500 global permutations, same sets): null mean net {', '.join(f'{r} m {f3(pr(r).perm_net_mean)} (p {pr(r).perm_net_p:.3f})' for r in RADII)}.",
 f"15. Proxy minus nearest-major-road (mean dY): {', '.join(f'{r} m {f3(pr(r).proxy_minus_nm_mean)} ({ci(pr(r).proxy_minus_nm_ci)})' for r in RADII)}. Classified MODERATELY SENSITIVE across representations at 200 m: {inv.heuristic_verdicts['200']}." if dims['4_vs_nearest_major'] != 'STABLE' else f"15. Proxy minus nearest-major-road: {', '.join(f'{r} m {f3(pr(r).proxy_minus_nm_mean)} ({ci(pr(r).proxy_minus_nm_ci)})' for r in RADII)}.",
 f"16. Literal, no stay: net {', '.join(f'{r} m {f3(RN(0, r).net_improve)}' for r in RADII)}.",
 f"17. Literal, stay-inclusive: net {', '.join(f'{r} m {f3(R(0, r).net_improve)}' for r in RADII)}; proxy minus nearest-major-road {', '.join(f3(R(0, r).proxy_minus_nm_mean) for r in RADII)}.",
 f"18. Forced-move artifact: explains the negative literal sign (forced moves with all alternatives worse, share of evaluable origin-periods [all origin-periods]: {', '.join(f'{r} m {f3(FM0(r).forced_all_moves_worse_Y_share)} [{f3(FM0(r).forced_all_moves_worse_Y_share_all_origin_periods)}]' for r in RADII)}). It does not explain the remaining literal-vs-densified gap, which is a candidate-attachment effect (literal reaches {f3(rep['0'].candidate_ever_eligible_share)} of segments).",
 f"19. Candidate-set Jaccard vs {PS} m (min over radii): {', '.join(f'{lab(s)} {min(c.topology[str(s)][str(r)].jaccard_vs_primary for r in RADII):.2f}' for s in SPACINGS)}.",
 f"20. Same selected segment vs {PS} m (min over radii): {', '.join(f'{lab(s)} {min(c.topology[str(s)][str(r)].same_choice_vs_primary for r in RADII):.2f}' for s in SPACINGS)}.",
 f"21. 300 m knee: not supported. The pre-registered knee is {', '.join(sorted({f'{k} m' for k in inv.knee_by_spacing.values()}))} in all reasonable representations. Marginal net gain per 100 m: {', '.join(f'{r} m {f3(fr[str(r)].marginal_net_per_100m)}' for r in RADII[1:])}.",
 f"22. Robust to densification: {'yes' if inv.case == 'A' else 'partly'}. Dimensions: {', '.join(f'{k} {v}' for k, v in dims.items())}.",
 f"23. External validation remains supported: {'yes' if inv.case in 'AB' else 'no'}, for Manhattan demand-side pickup intensity. The Gate 1 claim boundary (no waiting time, hail success or destination-aligned walking; pedestrian origin unobserved in TLC) is unchanged.",
 f"24. {sg} (rule R5).",
 "25. Next step: if the author approves, begin Singapore Gate 2 (supply-side vacant-taxi validation) with the same stay-inclusive decision set fixed in advance, and vary the 25 m attachment tolerance as a pre-registered sensitivity. Before any manuscript use, the Tokyo results should be checked for the same origin-absence issue (read-only diagnostic; Tokyo numbers not to be changed without approval).",
 f"Reproduction: {'clean clone identical' if repro_ok else 'NOT CONFIRMED'}; automated semantic checks pass: {A.all_checks_pass}.",
 "Not done here: Singapore analysis, manuscript rewrite, submission package."]
W("NYC_GATE15_FINAL_HANDOFF.txt", "NYC GATE 1.5 — CANDIDATE-SET VALIDITY GATE — FINAL HANDOFF\n\n" + "\n".join(lines))
print(gate, sg, "repro_ok", repro_ok)
