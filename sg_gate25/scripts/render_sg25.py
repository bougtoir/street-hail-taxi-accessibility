#!/usr/bin/env python3
"""SG Gate 2.5: build analysis/sg_gate25_canonical_results.json from the stage outputs and render every result-bearing
report/CSV from it. Static method files (pre-registration, reconstruction, taxonomy, method) carry no result numbers."""
import json, glob, re, subprocess, datetime, numpy as np, pandas as pd
from common25 import *
D = f"{ROOT}/sg_gate25"; ld = lambda p: json.load(open(p)); ex = lambda p: os.path.exists(p)
EV = ld(f"{PROC25}/eval_sg25.json"); R = EV["results"]; DG = ld(f"{PROC25}/diagnosis_sg25.json"); PS = ld(f"{PROC25}/pedestrian_summary_sg25.json")
M25 = ld(f"{PROC25}/selection_manifest_sg25.json"); M2 = ld(f"{PROC}/selection_manifest_sg.json")
A = pd.read_csv(f"{D}/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv"); F = pd.read_csv(f"{D}/SG_GATE25_FAILURE_MODE_SUMMARY.csv"); PF = pd.read_csv(f"{D}/SG_GATE25_PEDESTRIAN_FEASIBILITY.csv")
REPRO = ld(f"{D}/SG_GATE25_REPRODUCTION_CHECK.json") if ex(f"{D}/SG_GATE25_REPRODUCTION_CHECK.json") else None
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); cm = to_m(np.c_[cand.mx, cand.my])
REPS = {"gate2_original_t15": f"{PROC}/sel_t15.npz", "repaired_primary": f"{PROC25}/sel25_t15.npz", "repaired_tol10": f"{PROC25}/sel25_t10.npz",
        "repaired_tol25": f"{PROC25}/sel25_t25.npz", "repaired_H0_no_named_road": f"{PROC25}/sel25_t15_H0.npz"}
Z = {k: dict(np.load(v)) for k, v in REPS.items()}
f3 = lambda x: "NA" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.3f}"
ci_s = lambda c: f"[{c[0]:.3f}, {c[1]:.3f}]"
fv = lambda link, metric: F[(F.link_type == link) & (F.metric == metric)].iloc[0]

# ---------- semantic / identity checks (computed) ----------
chk = {}
z, zg = Z["repaired_primary"], Z["gate2_original_t15"]; E, Dd, J, att, H = z["E"], z["D"], z["J_stay"], z["attached"], z["H"]
chk["stay_column_is_origin"] = bool(((E[:, 0] == O) | ~att).all() and (Dd[att, 0] == 0).all())
chk["decision_sets_hail_feasible"] = bool(H[E[E >= 0]].all())
inrow = lambda JJ, EE: all(((JJ[..., i] < 0) | (EE[i][None] == JJ[..., i][..., None]).any(-1)).all() for i in range(NO))
chk["selected_within_decision_set"] = bool(inrow(J, E))
chk["selected_within_radius"] = bool(all((np.nan_to_num(z["Dj_stay"][:, b][J[:, b] >= 0], nan=0) <= r + 1e-9).all() for b, r in enumerate(RADII)))
chk["nearest_major_within_decision_set"] = bool(inrow(z["NM_stay"], E))
JP = np.load(f"{PROC25}/perm_t15.npy", mmap_mode="r"); JZ = np.load(f"{PROC25}/permzone_t15.npy", mmap_mode="r")
chk["permutation_nulls_use_identical_sets"] = bool(inrow(np.asarray(JP[:25]).astype(np.int32), E) and inrow(np.asarray(JZ[:25]).astype(np.int32), E))
chk["unattached_have_no_selection"] = bool((J[:, :, ~att] < 0).all())
chk["segment_universe_unchanged"] = M25["inputs_sha256"] == M2["inputs_sha256"]
chk["pedestrian_route_all_exist"] = bool(PS["route_exists_all"]); chk["destinations_all_hail_feasible"] = bool(PS["hail_feasible_all"])
blind = ["common25.py", "diagnose_sg25.py", "audit_sample_sg25.py", "audit_summary_sg25.py", "repair_sg25.py", "pedestrian_sg25.py", "download_barriers_sg25.py", "build_water_sg25.py"]
pat = re.compile(r"points\.npz|/api|taxi-availability|taxi_availability|eval_sg25|cnt100")
hits = {f: [l.strip()[:80] for l in open(f"{D}/scripts/{f}") if pat.search(l) and "NO TAXI-AVAILABILITY" not in l] for f in blind}
chk["outcome_blind_scripts_do_not_read_outcome"] = all(not v for v in hits.values())
git = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
prereg_commit = git("log", "--format=%H %cI", "--diff-filter=A", "--", "sg_gate25/SG_GATE25_PREREGISTRATION.md").split("\n")[-1]
chk["preregistration_commit"] = prereg_commit
chk["preregistration_before_evaluation"] = bool(prereg_commit) and datetime.datetime.fromisoformat(prereg_commit.split()[1].replace("Z", "+00:00")) < datetime.datetime.fromisoformat(EV["created_utc"].replace("Z", "+00:00"))
chk["selection_hash_verified_in_evaluation"] = EV["selection_manifest_sha256"] is not None
# score identity: same segment universe and the same score array; where the Gate 2 selected segment stays eligible, is it reselected?
same_when_eligible = []
for b, r in enumerate(RADII):
    n_el = n_same = 0
    for a in range(10):
        j2, j5 = zg["J_stay"][a, b], J[a, b]; v = (j2 >= 0) & (j5 >= 0)
        el = np.array([v[i] and bool(((E[i] == j2[i]) & (Dd[i] <= r)).any()) for i in range(NO)])
        n_el += int(el.sum()); n_same += int((el & (j2 == j5)).sum())
    same_when_eligible.append(dict(radius_m=r, gate2_choice_still_eligible=n_el, reselected=n_same, share=n_same / n_el if n_el else None))
ident = {"segments_sha256": M25["inputs_sha256"]["segments_sg.parquet"], "score_columns": [f"A_C_{p}" for p in PERIODS] + ["S_ROAD"],
         "useg_unique": bool(cand.useg.is_unique), "gate2_choice_reselected_when_still_eligible": same_when_eligible}

# ---------- criteria and decision ----------
pr = R["repaired_primary"]; s = pr["selector_COMB"]; cs = R["common_sample"]
ci_pos = [s[b]["net_ci"][0] > 0 for b in range(4)]
beats = [s[b]["net"] > pr["random_expectation"][b]["net"] and pr["perm_global"][b]["p"] < 0.05 and pr["perm_zone"][b]["p"] < 0.05 for b in range(4)]
any_perm = any(pr["perm_global"][b]["p"] < 0.05 or pr["perm_zone"][b]["p"] < 0.05 for b in range(4))
common_ok = [cs[k]["selector_COMB"][b]["net_ci"][0] > 0 for k in ("repaired_primary", "gate2_original_t15") for b in range(4)]
rand_ok = [pr["contrast_minus_random"][b]["ci"][0] > 0 for b in range(4)]
def cls_sens(k):
    q = R[k]["selector_COMB"]
    flip = any(np.sign(q[b]["net"]) != np.sign(s[b]["net"]) for b in range(4)); lost = any(s[b]["net_ci"][0] > 0 and not q[b]["net_ci"][0] > 0 for b in range(4))
    return "UNSTABLE" if flip else ("MODERATELY SENSITIVE" if lost else "STABLE")
rob = {k: cls_sens(k) for k in ("repaired_tol10", "repaired_tol25", "repaired_H0_no_named_road")}
HRJ = f"{D}/audit/hostile_review_classes.json"; hostile = ld(HRJ) if ex(HRJ) else {}
C = {"C1_mechanism_diagnosed": bool(len(A) >= 150 and fv("selected", "true_positive_rate_among_flagged").n >= 50),
     "C2_repair_justified": bool(fv("all_audited", "repaired_rule_rejects_true_invalid").estimate >= 0.90),
     "C3_pedestrian_feasibility": bool(PS["route_exists_all"]), "C4_hail_feasibility": bool(PS["hail_feasible_all"]),
     "C5_supply_validation_survives": bool(all(ci_pos) and sum(beats) >= 3), "C6_common_sample_agrees": bool(all(common_ok)),
     "C7_controls_inferior": bool(all(rand_ok)), "C8_clean_reproduction": bool(REPRO and REPRO["status"] == "PASS"),
     "C9_no_fatal_hostile_issue": bool(hostile) and not any(v == "FATAL" for v in hostile.values())}
def decide(CC):
    if sum(not x for x in ci_pos) >= 2 or not any_perm or any(v == "FATAL" for v in hostile.values()): return "SINGAPORE GATE 2.5 NO-GO"
    return "SINGAPORE GATE 2.5 GO" if all(CC.values()) else "SINGAPORE GATE 2.5 PARTIAL GO"
decision = decide(C); decision_excl_c8 = decide({**C, "C8_clean_reproduction": True})
manus = "MANUSCRIPT RECONSTRUCTION — GO" if decision == "SINGAPORE GATE 2.5 GO" else "MANUSCRIPT RECONSTRUCTION — HOLD"
gains = [s[b]["net"] for b in range(4)]; marg = [(gains[b] - gains[b - 1]) / ((RADII[b] - RADII[b - 1]) / 100) for b in range(1, 4)]
front = "diminishing returns" if all(marg[i] > marg[i + 1] for i in range(len(marg) - 1)) else "non-monotone marginal returns"

# ---------- tables ----------
def walk_stats(zz, b, rep):
    JJ = zz["J_stay"][:, b]; m = (JJ >= 0) & (JJ != O[None]); ii = np.broadcast_to(np.arange(NO), m.shape)[m]; jj = JJ[m]; dd = zz["Dj_stay"][:, b][m]
    eu = np.linalg.norm(cm[O[ii]] - cm[jj], axis=1); ok = eu > 0
    k = np.array([int(np.argmax(zz["E"][i] == j)) for i, j in zip(ii, jj)]); lg = zz["LEG"][ii, k] if len(ii) else np.zeros(0)
    return dict(movers=int(m.sum()), mean_attach_m=float(np.nanmean(lg)) if len(lg) else None, max_attach_m=float(np.nanmax(lg)) if len(lg) else None,
                mean_detour=float(np.mean(dd[ok] / eu[ok])) if ok.any() else None, median_detour=float(np.median(dd[ok] / eu[ok])) if ok.any() else None)
cov = []
kg = zg["k_alt"]
for rep, zz in Z.items():
    at = zz["attached"]; ka = zz["k_alt"]
    for b, r in enumerate(RADII):
        w = walk_stats(zz, b, rep); q = R[rep]["selector_COMB"][b]
        cov.append(dict(representation=rep, radius_m=r, retained_origins=int(at.sum()), coverage=float(at.mean()), mean_candidates=float(ka[b][at].mean()),
                        stay_only_origins=int((at & (ka[b] == 0)).sum()), candidate_loss_vs_gate2=float(1 - ka[b][at].mean() / kg[b][zg["attached"]].mean()),
                        mean_attachment_or_access_m=w["mean_attach_m"], max_attachment_or_access_m=w["max_attach_m"], mean_walk_over_euclid=w["mean_detour"],
                        median_walk_over_euclid=w["median_detour"], selected_move_share=1 - q["stay_fraction"], mean_walk_m=q["mean_walk_m"]))
COV = pd.DataFrame(cov); COV.to_csv(f"{D}/SG_GATE25_REPAIRED_CANDIDATE_SET_SUMMARY.csv", index=False)
val = []
for rep in REPS:
    q = R[rep]
    for b, r in enumerate(RADII):
        x = q["selector_COMB"][b]
        val.append(dict(representation=rep, radius_m=r, n_origin_periods=x["n"], p_improve=x["p_improve"], p_worse=x["p_worse"], p_zero=x["p_zero"], net=x["net"],
                        net_ci_low=x["net_ci"][0], net_ci_high=x["net_ci"][1], mean_dA=x["mean"], mean_ci_low=x["mean_ci"][0], mean_ci_high=x["mean_ci"][1], median_dA=x["median"],
                        stay_fraction=x["stay_fraction"], mean_walk_m=x["mean_walk_m"], mean_walk_m_movers=x["mean_walk_m_movers"], mean_walk_min=x["mean_walk_min"],
                        random_net=q["random_expectation"][b]["net"], nearest_major_net=q["nearest_major"][b]["net"], ROAD_net=q["ROAD"][b]["net"],
                        perm_global_null_mean=q["perm_global"][b]["null_mean"] if "perm_global" in q else None, perm_global_p=q["perm_global"][b]["p"] if "perm_global" in q else None,
                        perm_zone_null_mean=q["perm_zone"][b]["null_mean"] if "perm_zone" in q else None, perm_zone_p=q["perm_zone"][b]["p"] if "perm_zone" in q else None,
                        minus_random_ci=ci_s(pr["contrast_minus_random"][b]["ci"]) if rep == "repaired_primary" else "",
                        minus_nearest_major_ci=ci_s(pr["contrast_minus_nearest_major"][b]["ci"]) if rep == "repaired_primary" else "",
                        minus_ROAD_ci=ci_s(pr["contrast_minus_ROAD"][b]["ci"]) if rep == "repaired_primary" else ""))
VAL = pd.DataFrame(val); VAL.to_csv(f"{D}/SG_GATE25_REPAIRED_EXTERNAL_VALIDATION.csv", index=False)
cmn = []
for rep in ("gate2_original_t15", "repaired_primary"):
    for b, r in enumerate(RADII):
        x = cs[rep]["selector_COMB"][b]
        cmn.append(dict(representation=rep, radius_m=r, n_origins=cs["n_origins"], p_improve=x["p_improve"], p_worse=x["p_worse"], net=x["net"], net_ci_low=x["net_ci"][0],
                        net_ci_high=x["net_ci"][1], mean_dA=x["mean"], median_dA=x["median"], stay_fraction=x["stay_fraction"], mean_walk_m=x["mean_walk_m"],
                        random_net=cs[rep]["random_expectation"][b]["net"], ROAD_net=cs[rep]["ROAD"][b]["net"], same_selected_segment_share=cs["same_selected_segment_share"][b],
                        repaired_minus_gate2_net=pr["contrast_common_repaired_minus_gate2"][b]["point"], repaired_minus_gate2_ci=ci_s(pr["contrast_common_repaired_minus_gate2"][b]["ci"])))
pd.DataFrame(cmn).to_csv(f"{D}/SG_GATE25_COMMON_SAMPLE_RESULTS.csv", index=False)
pd.DataFrame(R["selected_location_stability"]).to_csv(f"{D}/SG_GATE25_SELECTED_LOCATION_STABILITY.csv", index=False)
fs = []
for sub in ("subset_gate2_plausible_links", "subset_gate2_flagged_link"):
    for rep in ("gate2_original_t15", "repaired_primary"):
        for b, r in enumerate(RADII):
            x = R[sub][rep]["selector_COMB"][b]
            fs.append(dict(subset=sub, representation=rep, radius_m=r, n_origins=R[sub]["n_origins"], net=x["net"], net_ci_low=x.get("net_ci", [None])[0], net_ci_high=x.get("net_ci", [None, None])[1],
                           mean_dA=x["mean"], stay_fraction=x["stay_fraction"], mean_walk_m=x["mean_walk_m"], random_net=R[sub][rep]["random_expectation"][b]["net"],
                           same_selected_segment_share=R[sub]["same_selected_segment_share"][b], role="descriptive; not used to define the main result"))
pd.DataFrame(fs).to_csv(f"{D}/SG_GATE25_FAILURE_SUBSET_ANALYSIS.csv", index=False)
tol = []
for rep, T in (("repaired_tol10", 10), ("repaired_primary", 15), ("repaired_tol25", 25)):
    for b, r in enumerate(RADII):
        x = R[rep]["selector_COMB"][b]
        tol.append(dict(T_m=T, radius_m=r, attached_origins=R[rep]["n_attached"], net=x["net"], net_ci_low=x["net_ci"][0], net_ci_high=x["net_ci"][1], stay_fraction=x["stay_fraction"],
                        mean_walk_m=x["mean_walk_m"], mean_candidates=x["mean_candidates"], random_net=R[rep]["random_expectation"][b]["net"],
                        perm_global_p=R[rep]["perm_global"][b]["p"], perm_zone_p=R[rep]["perm_zone"][b]["p"],
                        classification="reference" if T == 15 else rob[rep]))
pd.DataFrame(tol).to_csv(f"{D}/SG_GATE25_REPAIRED_TOLERANCE_SENSITIVITY.csv", index=False)

# midpoint-vs-segment diagnostics by road context (selected links, T = 15)
lk = pd.read_parquet(f"{PROC25}/links_selected_t15.parquet"); w = lk["mult"]
lk["context"] = np.select([lk.highway.str.endswith("_link"), lk.crosses_same_name_carriageway | lk.crosses_divided_highway, lk.seg_len_m >= 100,
                           lk.cand_grade != "surface", lk.n_street_crossings >= 2], ["ramp/slip link", "dual carriageway / divided", "long segment (>= 100 m)",
                           "elevated/underground segment", "complex junction (>= 2 crossings)"], "other")
mid = []
for ctx, g in lk.groupby("context"):
    ww = g["mult"]; mid.append(dict(context=ctx, links=len(g), weighted=float(ww.sum()), midpoint_line_crosses=float(np.average(g.crosses_street, weights=ww)),
                                    segment_line_crosses=float(np.average(g.seg_crosses_street, weights=ww)), gate2_flag=float(np.average(g.implausible_g2, weights=ww)),
                                    candidate_in_walk_graph=float(np.average(g.cand_on_walk_graph, weights=ww))))
MID = pd.DataFrame(mid)

canon = {"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "decision": decision, "manuscript": manus,
         "decision_if_reproduction_passes": decision_excl_c8, "beats_nulls_by_radius": beats, "net_ci_positive_by_radius": ci_pos,
         "criteria": C, "tolerance_and_hail_robustness": rob, "frontier": {"marginal_net_per_100m": marg, "class": front},
         "audit": {"n_links": int(len(A)), "strata": A.stratum.value_counts().to_dict(), "summary": F.replace({np.nan: None}).to_dict("records"),
                   "rater": "single AI rater (Devin); OSM-only panels"},
         "diagnosis": DG["shares"], "midpoint_vs_segment_by_context": MID.to_dict("records"), "repair_manifest": M25["manifest"], "hail": M25["H_counts"],
         "pedestrian": PS, "evaluation": R, "coverage": cov, "semantic_checks": chk, "outcome_blind_script_hits": hits, "score_identity": ident,
         "hostile_review": hostile, "reproduction": REPRO, "support": EV["support"], "B": EV["B"], "boot_seed": EV["boot_seed"],
         "inputs": {"gate2_preregistration": "fdb9aa8070d712c0cda66c4259f4a09462f8a93a", "gate25_preregistration": prereg_commit.split()[0] if prereg_commit else None,
                    "selection_manifest_sha256": EV["selection_manifest_sha256"]}}
os.makedirs(f"{ROOT}/analysis", exist_ok=True); json.dump(canon, open(f"{ROOT}/analysis/sg_gate25_canonical_results.json", "w"), indent=1, default=float)
print(decision, manus, json.dumps(C)); print(json.dumps(rob))
import runpy; runpy.run_path(f"{D}/scripts/render_docs_sg25.py", run_name="__main__")
