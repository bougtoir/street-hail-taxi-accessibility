#!/usr/bin/env python3
"""Manuscript-level canonical registry.

Reads the frozen gate registries and copies the values the manuscript uses.
Nothing is re-estimated here; every entry records its source file and key path,
and the SHA-256 of each source file is stored under _sources."""
import os, json, hashlib, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f"{ROOT}/analysis"
SRC = {
    "tokyo": "analysis/canonical_results.json",
    "tokyo_perm": "tables/permutation_null.json",
    "tokyo_k": "reconstruction/data/tokyo_kcount.json",
    "nyc1": "analysis/nyc_gate1_canonical_results.json",
    "nyc15": "analysis/nyc_gate15_canonical_results.json",
    "nyc16": "analysis/nyc_gate16_canonical_results.json",
    "sg2": "analysis/sg_gate2_canonical_results.json",
    "sg25": "analysis/sg_gate25_canonical_results.json",
    "human_audit": "human_audit/comparison/HUMAN_AUDIT_RESULTS_SUMMARY.json",
}
SRC = {k: v for k, v in SRC.items() if os.path.exists(f"{ROOT}/{v}")}
L = {k: json.load(open(f"{ROOT}/{v}")) for k, v in SRC.items()}
sha = lambda p: hashlib.sha256(open(f"{ROOT}/{p}", "rb").read()).hexdigest()
R = [100, 200, 300, 500]
reg = {"_sources": {k: {"path": v, "sha256": sha(v)} for k, v in SRC.items()}, "radii_m": R}

# ---------------- Tokyo ----------------
t, tp, tk = L["tokyo"], L["tokyo"]["permutation"], L["tokyo_k"]
reg["tokyo"] = {
    "perm_null_reproduces_frac_range": tp["null_reproduces_frac_range"],
    "n_origins": t["config"]["n_origins_planned"], "seed": t["config"]["seed"],
    "n_segments_hail_ok": t["network"]["n_segments_hail_ok"], "n_walk_nodes": t["network"]["n_walk_nodes"],
    "n_walk_edges": t["network"]["n_walk_edges"], "n_wards": t["config"]["n_wards"],
    "n_permutations": t["config"]["n_permutations"], "kernel_sigma_m": t["config"]["kernel_sigma_m"],
    "attach_tolerance_m": 25, "walk_cutoff_m": 500,
    "sigma": t["sigma"], "agreement": t["agreement"], "config": t["config"],
    "kcount_check": {k: tk[k] for k in ["ablation_rows", "ablation_eid_in_reach", "ablation_walk_match"]},
    "by_radius": {}}
for r in R:
    c = t["ablation"][f"COMB.{r}"]
    k = tk["by_radius"][str(r)]
    reg["tokyo"]["by_radius"][str(r)] = {
        "n_origins": c["n_origins"], "self_improve": c["frac_pos"], "self_improve_ci": c["frac_pos_ci"],
        "mean_gain_sd": c["mean_G"], "mean_gain_ci": c["ci_G"],
        "k_mean": k["k_mean"], "k_median": k["k_median"], "theory_k_over_k1": k["theory_improve_k_over_k1"],
        "origin_in_set_share": k["origin_in_set_share"],
        "road_self_improve": t["ablation"][f"ROAD.{r}"]["frac_pos"] if f"ROAD.{r}" in t["ablation"] else None,
        "perm": {s: {q: tp[s][str(r)][q] for q in ["obs_frac", "obs_gain", "null_frac", "null_gain", "emp_p_frac", "emp_p_gain"]}
                 for s in tp if isinstance(tp[s], dict) and str(r) in tp[s]}}

# ---------------- NYC ----------------
n1, n15, n16 = L["nyc1"], L["nyc15"], L["nyc16"]
T = n16["invariance"]["primary_tolerance_m"]
nyc = {"month": n1["config"]["month"], "replication_month": n1["config"]["replication_month"],
       "periods": n1["config"]["periods"], "n_perm": n1["config"]["n_perm"],
       "walk_speed_m_per_min": n1["config"]["walk_speed_m_per_min"],
       "preregistration_commit": n1["_provenance"]["preregistration_commit"],
       "primary_tolerance_m": T, "densification_m": 10, "stay_option": True,
       "invariance": n16["invariance"]["dimensions"], "knee_by_tolerance": n16["invariance"]["knee_by_tolerance"],
       "heuristic_verdicts_primary": n16["invariance"]["primary_heuristic_verdicts"], "by_radius": {}}
for r in R:
    x = n16["results"][f"{T}_{r}"]
    nyc["by_radius"][str(r)] = {k: x[k] for k in ["n", "n_origins", "P_improve", "P_worse", "P_zero", "net_improve", "net_improve_ci",
                                                   "mean_dY", "mean_dY_ci", "stay_share", "walk_m_mean", "walk_min_mean",
                                                   "random_net", "perm_net_mean", "perm_net_q", "perm_net_p",
                                                   "proxy_minus_nm_mean", "proxy_minus_nm_ci"]}
    nyc["by_radius"][str(r)]["nm_net"] = x["nm"]["net_improve"]
    a = n1["analytical"][str(r)]
    nyc["by_radius"][str(r)]["gate1_search_space"] = {k: a[k] for k in ["k_mean", "theory_improve_k_over_k1", "proxy_self_improve", "null_self_improve_global", "external_P_improve"]}
    nyc["by_radius"][str(r)]["gate1_specs_net"] = {s: n1["specs"][f"{s}_{r}"]["net_improve"] for s in ["ROAD", "ATTR", "PROXY"] if f"{s}_{r}" in n1["specs"]}
nyc["tolerance_net"] = {tol: [n16["results"][f"{tol}_{r}"]["net_improve"] for r in R] for tol in ["10", "15", "25", "35", "50"]}
nyc["densification_net_stay"] = {d: [n15["results"][f"{d}_stay_{r}"]["net_improve"] for r in R]
                                 for d in ["0", "5", "10", "20", "25", "50"] if f"{d}_stay_100" in n15["results"]}
nyc["densification_net_nostay"] = {d: [n15["results"][f"{d}_nostay_{r}"]["net_improve"] for r in R]
                                   for d in ["0", "5", "10", "20", "25", "50"] if f"{d}_nostay_100" in n15["results"]}
nyc["common"] = {k: {"n": v["n"], "net_improve": v["net_improve"], "net_improve_ci": v["net_improve_ci"]}
                 for k, v in n16["common"].items() if k.startswith(f"{T}_")}
fr = n16["frontier"][str(T)]
nyc["frontier"] = {"net": fr["net"], "walk_m_mean": fr["walk_m_mean"], "knee": fr["knee"],
                   "marginal": [fr["marginal_100_200"], fr["marginal_200_300"], fr["marginal_300_500"]]}
nyc["study_area"] = n1["study_area"]; nyc["proxy"] = n1["proxy"]
nyc["outcome_cleaning"] = {m: n1["outcome"][m].get("cleaning") for m in n1["outcome"]}
nyc["gate1_nulls"] = n1["nulls"]; nyc["gate1_analytical"] = n1["analytical"]; nyc["gate1_primary"] = n1["primary"]
nyc["gate1_selection"] = {k: v for k, v in n1["selection"].items() if not isinstance(v, (dict, list))}
nyc["plausibility_selected_share"] = {t_: n16["representation"][t_]["plausibility_selected_share"] for t_ in n16["representation"]}
nyc["k_alt_mean_primary"] = n16["representation"][str(T)]["k_alt_mean"]
nyc["n_attached_primary"] = n16["representation"][str(T)]["attached_origins"]
reg["nyc"] = nyc

# ---------------- Singapore ----------------
s2, s25 = L["sg2"], L["sg25"]
ev = s25["evaluation"]
def sgrow(rep, i):
    e = ev[rep]
    c = e["selector_COMB"][i]
    out = {k: c[k] for k in ["n", "p_improve", "p_worse", "p_zero", "net", "net_ci", "mean", "mean_ci", "stay_fraction",
                             "mean_walk_m", "mean_walk_m_movers", "mean_walk_min", "mean_candidates", "proxy_gain_mean"]}
    out["random_net"] = e["random_expectation"][i]["net"]
    out["nearest_major_net"] = e["nearest_major"][i]["net"]
    out["ROAD_net"] = e["ROAD"][i]["net"]
    if "perm_global" in e:
        out["perm_global"] = e["perm_global"][i]
        out["perm_zone"] = e["perm_zone"][i]
    for cn in ["contrast_minus_random", "contrast_minus_nearest_major", "contrast_minus_ROAD"]:
        if cn in e:
            out[cn] = e[cn][i]
    return out
sg = {"decision_gate2": s2["decision"], "decision_gate25": s25["decision"],
      "preregistration_commit": s2["preregistration_commit"], "acquisition": s2["acquisition"],
      "boot_B": s25["B"], "boot_seed": s25["boot_seed"], "primary": "repaired_primary",
      "by_radius": {str(r): sgrow("repaired_primary", i) for i, r in enumerate(R)},
      "gate2_original": {str(r): sgrow("gate2_original_t15", i) for i, r in enumerate(R)},
      "tolerance_net": {rep: [ev[rep]["selector_COMB"][i]["net"] for i in range(4)] for rep in ["repaired_tol10", "repaired_primary", "repaired_tol25", "repaired_H0_no_named_road"]},
      "common_sample": {"n_origins": ev["common_sample"]["n_origins"],
                        "repaired_minus_gate2": ev["repaired_primary"]["contrast_common_repaired_minus_gate2"]},
      "frontier": s25["frontier"], "pedestrian": {k: s25["pedestrian"][k] for k in ["pairs", "route_exists_all", "hail_feasible_all", "pairs_with_grade_change", "pairs_with_steps"]},
      "audit": s25["audit"], "hail": s25["hail"], "reproduction": s25["reproduction"], "hostile_review": s25["hostile_review"]}
sg.update({"constants": s2["constants"], "robustness_gate2": s2["robustness"], "support": s25["support"],
           "inputs": s25["inputs"], "criteria": s25["criteria"], "semantic_checks": s25["semantic_checks"],
           "n_origins_planned": s2["selection"]["n_origins"], "n_candidates_gate2": s2["selection"]["n_candidates"],
           "coverage": s25["coverage"], "tolerance_and_hail_robustness": s25["tolerance_and_hail_robustness"]})
sg["retained_origins_primary"] = [c["retained_origins"] for c in s25["coverage"] if c["representation"] == "repaired_primary"][0]
sg["retained_origins_gate2"] = [c["retained_origins"] for c in s25["coverage"] if c["representation"] == "gate2_original_t15"][0]
sg["n_snapshots_primary_days"] = s2["acquisition"]["days_by_class"]["WEEKDAY"] + s2["acquisition"]["days_by_class"]["WEEKEND"]
sg["audit_metrics"] = {f"{x['link_type']}.{x['metric']}": {k_: x[k_] for k_ in ["k", "n", "estimate", "ci_low", "ci_high"]} for x in s25["audit"]["summary"]}
if "human_audit" in L:
    sg["human_audit"] = L["human_audit"]
reg["singapore"] = sg
if "city" in L:
    reg["city_selection"] = L["city"]
reg["_git_head"] = subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
json.dump(reg, open(f"{A}/manuscript_reconstruction_canonical_results.json", "w"), indent=1, sort_keys=False)
print("ok", {k: len(json.dumps(v)) for k, v in reg.items()})
