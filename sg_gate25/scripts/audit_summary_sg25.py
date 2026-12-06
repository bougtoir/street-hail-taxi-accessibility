#!/usr/bin/env python3
"""SG Gate 2.5: merge manual labels with the audit sample; true- vs false-positive rates of the Gate 2 plausibility flag,
failure-mechanism shares, and agreement of the frozen repaired access rule with the manual labels (outcome-blind)."""
import json, numpy as np, pandas as pd
from common25 import *
D = f"{ROOT}/sg_gate25"; A = pd.read_csv(f"{PROC25}/audit_sample_t15.csv"); L = pd.read_csv(f"{D}/audit/manual_labels_t15.csv")
assert len(A) == len(L) and (A.audit_id.values == L.audit_id.values).all()
A = A.merge(L, on="audit_id"); z = np.load(f"{PROC25}/access_pairs_t15.npz"); ok = set(zip(z["C"].tolist(), z["N"].tolist()))
A["repaired_rule_accepts"] = [(int(c), int(n)) in ok for c, n in zip(A.cand, A.node)]
A["gate2_flagged"] = A.implausible_g2.astype(bool); A["true_invalid"] = A.true_invalid.astype(bool)
A["false_positive"] = A.gate2_flagged & ~A.true_invalid; A["false_negative"] = ~A.gate2_flagged & A.true_invalid
A["map_panel"] = [f"sg_gate25/audit_panels/audit_panels_{i // 12:02d}.png#{i % 12}" for i in range(len(A))]
A["auditor"] = "Devin (AI agent), single rater, OSM-only panels; not a human expert audit"
cols = ["audit_id", "stratum", "kind", "cand", "useg", "highway", "name", "seg_len_m", "cand_on_walk_graph", "access", "cand_lon", "cand_lat", "node", "node_lon", "node_lat",
        "node_highways", "cand_grade", "node_grade", "leg_m", "seg_leg_m", "crosses_street", "n_street_crossings", "crosses_divided_highway", "crosses_same_name_carriageway",
        "crosses_junction_neighbour", "nonadjacent_street", "leaves_study_area", "crosses_water", "crosses_rail", "crosses_barrier", "crosses_building", "grade_mismatch",
        "seg_crosses_street", "gate2_flagged", "category", "true_invalid", "false_positive", "false_negative", "confidence", "note", "repaired_rule_accepts", "map_panel", "auditor"]
A[cols].to_csv(f"{D}/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv", index=False)
def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return (p, c - h, c + h)
dg = json.load(open(f"{PROC25}/diagnosis_sg25.json"))["shares"]["15"]; rows = []
def add(kind, metric, k, n, note=""):
    p, lo, hi = wilson(k, n); rows.append(dict(link_type=kind, metric=metric, k=int(k), n=int(n), estimate=p, ci_low=lo, ci_high=hi, note=note))
for kind, st in (("origin", "O-IMP"), ("selected", "S-IMP"), ("candidate_entry", "E-IMP")):
    s = A[A.stratum == st]; tp = int(s.true_invalid.sum()); n = len(s)
    key = {"origin": "origin", "selected": "selected", "candidate_entry": "entry"}[kind]
    rows.append(dict(link_type=kind, metric="gate2_flag_rate_weighted", k=None, n=dg[key]["n_links"], estimate=dg[key]["implausible_g2"], ci_low=None, ci_high=None,
                     note="share of links flagged by the Gate 2 classifier (selected/entry weighted by multiplicity)"))
    add(kind, "true_positive_rate_among_flagged", tp, n, f"stratum {st}" + (" (census)" if st == "O-IMP" else " (random)"))
    add(kind, "false_positive_rate_among_flagged", n - tp, n, f"stratum {st}")
    for cat, g in s[s.true_invalid].groupby("category"): add(kind, f"category_share_among_true_invalid:{cat}", len(g), tp)
    for cat, g in s[~s.true_invalid].groupby("category"): add(kind, f"category_share_among_false_positive:{cat}", len(g), n - tp)
    add(kind, "true_invalid_with_candidate_street_in_walk_graph", int((s.true_invalid & s.cand_on_walk_graph).sum()), tp,
        "access-node shopping: Gate 2 accepts any reachable walk node within T of the midpoint, so a node on another street can be used even when the candidate street itself is walkable")
    add(kind, "true_invalid_removed_by_segment_projection_alone", int((s.true_invalid & ~s.seg_crosses_street & ~s.nonadjacent_street).sum()), tp,
        "midpoint hypothesis: replacing the midpoint by the nearest point on the same segment clears the crossing/nonadjacency flags")
    add(kind, "repaired_rule_rejects_true_invalid", int((s.true_invalid & ~s.repaired_rule_accepts).sum()), tp, "in-sample: the rule was designed after this audit")
    add(kind, "repaired_rule_accepts_valid", int((~s.true_invalid & s.repaired_rule_accepts).sum()), n - tp, "in-sample")
s = A[A.stratum == "S-OK"]; fn = int(s.true_invalid.sum())
add("selected", "false_negative_rate_among_unflagged", fn, len(s), "stratum S-OK (random)")
ppv = A[A.stratum == "S-IMP"].true_invalid.mean(); fo = fn / len(s); fr = dg["selected"]["implausible_g2"]
rows.append(dict(link_type="selected", metric="estimated_true_invalid_prevalence", k=None, n=None, estimate=fr * ppv + (1 - fr) * fo, ci_low=None, ci_high=None,
                 note="flag_rate*PPV + (1-flag_rate)*FOR; unique-link sample applied to multiplicity-weighted flag rate"))
for st in ("S-LEG", "S-BAR"):
    s = A[A.stratum == st]; add("selected", f"true_invalid_rate:{st}", int(s.true_invalid.sum()), len(s), "targeted (non-random) stratum")
    add("selected", f"gate2_flag_rate:{st}", int(s.gate2_flagged.sum()), len(s), "targeted (non-random) stratum")
allv = A; add("all_audited", "repaired_rule_rejects_true_invalid", int((allv.true_invalid & ~allv.repaired_rule_accepts).sum()), int(allv.true_invalid.sum()), "in-sample, all strata")
add("all_audited", "repaired_rule_accepts_valid", int((~allv.true_invalid & allv.repaired_rule_accepts).sum()), int((~allv.true_invalid).sum()), "in-sample, all strata")
add("all_audited", "gate2_flag_agrees_with_label", int((allv.true_invalid == allv.gate2_flagged).sum()), len(allv), "all strata")
add("all_audited", "repaired_rule_agrees_with_label", int((allv.true_invalid == ~allv.repaired_rule_accepts).sum()), len(allv), "all strata")
F = pd.DataFrame(rows); F.to_csv(f"{D}/SG_GATE25_FAILURE_MODE_SUMMARY.csv", index=False)
print(F[~F.metric.str.startswith("category")].to_string(index=False, max_colwidth=40))
print(F[F.metric.str.startswith("category")][["link_type", "metric", "k", "n", "estimate"]].to_string(index=False))
