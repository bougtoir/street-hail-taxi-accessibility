#!/usr/bin/env python3
"""Outcome-blind Gate 1.6 stage C: pre-registered rules T1 (reasonable tolerance), T2 (primary tolerance), the common
sample, candidate-set overlap and selected-location stability. Reads only stage-B selections (no TLC file)."""
import json, numpy as np, pandas as pd
from common16 import *
man = json.load(open(f"{PROC}/selection_manifest_gate16.json")); rep = man["representation"]
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); cm = to_m(np.c_[cand.mx, cand.my])
Z = {t: load(t) for t in TOLS}
TH = {"origin_attach_rate_min": 0.99, "candidate_ever_eligible_share_min": 0.95, "implausible_entry_share_max": 0.05, "implausible_selected_share_max": 0.05}
out = {"thresholds": TH, "reasonable": {}, "primary_eligible": {}, "rule_detail": {}}
for t in TOLS:
    r = rep[str(t)]
    d = {"in_primary_range": t in PRIMARY_RANGE, "origin_attach": r["origin_attach_rate"] >= TH["origin_attach_rate_min"],
         "candidate_coverage": r["candidate_ever_eligible_share"] >= TH["candidate_ever_eligible_share_min"],
         "plausible_entries": r["plausibility_entry_share"]["implausible"] <= TH["implausible_entry_share_max"],
         "plausible_selected": r["plausibility_selected_share"]["implausible"] <= TH["implausible_selected_share_max"]}
    out["rule_detail"][str(t)] = d
    out["reasonable"][str(t)] = bool(d["in_primary_range"] and d["origin_attach"] and d["candidate_coverage"])   # T1: invariance range
    out["primary_eligible"][str(t)] = bool(out["reasonable"][str(t)] and d["plausible_entries"] and d["plausible_selected"])  # T2a
RS = [t for t in TOLS if out["reasonable"][str(t)]]; PE = [t for t in TOLS if out["primary_eligible"][str(t)]]
out["reasonable_tolerances"], out["primary_eligible_tolerances"] = RS, PE
out["primary_tolerance_m"] = FROZEN_TOL if FROZEN_TOL in PE else (min(PE, key=lambda t: (abs(t - FROZEN_TOL), t)) if PE else None)  # T2b
# common sample: attached and >= 1 alternative within 100 m under every reasonable tolerance
cs = np.ones(NO, bool)
for t in RS: cs &= Z[t]["attached"] & (Z[t]["k_alt"][0] >= 1)
out["common_sample_n"] = int(cs.sum()); out["common_sample_share"] = float(cs.mean())
np.save(f"{PROC}/common_sample.npy", cs)
# pairwise candidate-set overlap and selected-location stability (all tolerances, outcome-blind)
ov, st = [], []
for ia, ta in enumerate(TOLS):
    for tb in TOLS[ia + 1:]:
        za, zb = Z[ta], Z[tb]; both = za["attached"] & zb["attached"]
        for b, r in enumerate(RADII):
            A_, B_ = sets(za, b), sets(zb, b); jac = np.array([len(A_[i] & B_[i]) / len(A_[i] | B_[i]) for i in np.where(both)[0]])
            ka, kb = za["k_alt"][b][both], zb["k_alt"][b][both]
            ov.append({"tol_a_m": ta, "tol_b_m": tb, "radius_m": r, "n_origins_both_attached": int(both.sum()), "jaccard_mean": float(jac.mean()),
                       "jaccard_median": float(np.median(jac)), "jaccard_p10": float(np.percentile(jac, 10)), "k_mean_a": float(ka.mean()), "k_mean_b": float(kb.mean()),
                       "k_change_mean": float((kb - ka).mean()), "k_change_abs_mean": float(np.abs(kb - ka).mean()),
                       "stay_option_preserved": float(np.mean([int(O[i]) in A_[i] and int(O[i]) in B_[i] for i in np.where(both)[0]])),
                       "hail_feasible_preserved": bool(cand.hail_ok.iloc[np.unique(np.concatenate([np.fromiter(A_[i] | B_[i], int) for i in np.where(both)[0]]))].all())})
            ja, jb = za["J_stay"][:, b][:, both], zb["J_stay"][:, b][:, both]
            disp = np.linalg.norm(cm[ja.ravel()] - cm[jb.ravel()], axis=1)
            st.append({"tol_a_m": ta, "tol_b_m": tb, "radius_m": r, "n_origin_periods": int(disp.size), "same_segment": float((ja == jb).mean()),
                       "same_useg": float((cand.useg.to_numpy()[ja] == cand.useg.to_numpy()[jb]).mean()),
                       "within_10m": float((disp <= 10).mean()), "within_25m": float((disp <= 25).mean()), "within_50m": float((disp <= 50).mean()),
                       "displacement_median_m": float(np.median(disp)), "displacement_mean_m": float(disp.mean()),
                       **{f"displacement_p{p}_m": float(np.percentile(disp, p)) for p in (75, 90, 95, 99)}, "displacement_max_m": float(disp.max())})
out["overlap"], out["stability"] = ov, st
json.dump(out, open(f"{PROC}/primary_decision_gate16.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("reasonable_tolerances", "primary_eligible_tolerances", "primary_tolerance_m", "common_sample_n")}), json.dumps(out["rule_detail"]))
