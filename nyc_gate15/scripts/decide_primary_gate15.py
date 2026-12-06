#!/usr/bin/env python3
"""Outcome-blind application of pre-registered rules R1 (reasonable) and R2 (primary representation)."""
import json, numpy as np
from common15 import *
man = json.load(open(f"{PROC}/selection_manifest_gate15.json")); rep = man["representation"]
Z = {s: load(s) for s in SPACINGS}; ref = 5
out = {"reasonable": {}, "jaccard_vs_5m": {}, "same_choice_vs_5m": {}, "jaccard_vs_10m": {}, "same_choice_vs_10m": {}}
for s in SPACINGS:
    r1 = rep[str(s)]
    out["reasonable"][str(s)] = bool(r1["candidate_ever_eligible_share"] >= 0.95 and r1["path_audit_max_abs_diff_m_vs_literal"] < 0.01
                                      and r1["path_audit_reachability_symdiff_vs_literal"] == 0)
    for refs, kj, ks in ((5, "jaccard_vs_5m", "same_choice_vs_5m"), (10, "jaccard_vs_10m", "same_choice_vs_10m")):
        out[kj][str(s)], out[ks][str(s)] = {}, {}
        for b, r in enumerate(RADII):
            A, B = sets(Z[s], b), sets(Z[refs], b)
            out[kj][str(s)][str(r)] = float(np.mean([len(a & c) / len(a | c) for a, c in zip(A, B)]))
            out[ks][str(s)][str(r)] = float((Z[s]["J_stay"][:, b] == Z[refs]["J_stay"][:, b]).mean())
qual = [s for s in SPACINGS if s > 0 and out["reasonable"][str(s)] and all(out["jaccard_vs_5m"][str(s)][str(r)] >= 0.90
        and out["same_choice_vs_5m"][str(s)][str(r)] >= 0.90 for r in RADII)]
out["qualifying"] = qual
out["primary_spacing_m"] = 10 if 10 in qual else (max([s for s in qual if s < 10]) if [s for s in qual if s < 10] else None)
json.dump(out, open(f"{PROC}/primary_decision_gate15.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("reasonable", "qualifying", "primary_spacing_m")}), json.dumps(out["jaccard_vs_5m"]), json.dumps(out["same_choice_vs_5m"]))
