#!/usr/bin/env python3
"""POST-AUDIT ONLY: compare the independent human reference classification with the earlier Devin/code labels
for the 188 Singapore Gate 2.5 attachment cases.

Pre-specified in human_audit/HUMAN_AUDIT_PREREGISTRATION.md. The script refuses to run until all 188 cases have
a final human judgment, then locks the rating app (state/AUDIT_LOCKED.json) before reading any prior label.
Human labels are an independent human reference classification, not ground truth.

Usage: python analysis/compare_human_vs_devin_geometry_audit.py [--responses CSV] [--state-dir DIR] [--out-dir DIR]"""
import os, io, sys, time, json, hashlib, argparse, datetime as dt
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HA = f"{ROOT}/human_audit"
N_CASES = 188
LOCK_SETTLE_SECONDS = float(os.environ.get("HUMAN_AUDIT_LOCK_SETTLE_SECONDS", "2.0"))  # lets a save that passed the app lock check finish before responses are re-read
JUDGMENTS = ("VALID", "INVALID", "UNCERTAIN")
HUMAN_CATEGORIES = ("CROSS_BARRIER", "OPPOSITE_CARRIAGEWAY", "GRADE_SEPARATED", "NON_PEDESTRIAN", "NON_HAIL_FEASIBLE", "EXCESSIVE_OFFSET", "OTHER")
# Pre-specified mapping of Devin's native INVALID categories (SG Gate 2.5 taxonomy) to the human categories.
DEVIN_TO_HUMAN = {"CROSS_CARRIAGEWAY": "OPPOSITE_CARRIAGEWAY", "CROSS_STREET": "CROSS_BARRIER", "CROSS_BARRIER": "CROSS_BARRIER",
                  "WRONG_STREET": "EXCESSIVE_OFFSET", "ADJACENT_SEGMENT_SHORTCUT": "EXCESSIVE_OFFSET", "GRADE_SEPARATED": "GRADE_SEPARATED",
                  "INDOOR_NODE": "GRADE_SEPARATED", "NONPED_LINK": "NON_PEDESTRIAN"}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

def wilson(k, n, z=1.959963984540054):
    if n == 0: return [None, None]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [float(c - h), float(c + h)]

def kappa(a, b, cats):
    a, b = np.asarray(a), np.asarray(b); n = len(a)
    if n == 0: return {"n": 0, "kappa": None}
    po = float(np.mean(a == b)); pe = float(sum(np.mean(a == c) * np.mean(b == c) for c in cats))
    k = None if pe == 1 else (po - pe) / (1 - pe)
    se = None
    if k is not None:  # large-sample non-null SE (Fleiss, Cohen & Everitt 1969)
        P = np.array([[np.mean((a == ci) & (b == cj)) for cj in cats] for ci in cats]); r, c = P.sum(1), P.sum(0)
        A = sum(P[i, i] * (1 - (r[i] + c[i]) * (1 - k)) ** 2 for i in range(len(cats)))
        B = (1 - k) ** 2 * sum(P[i, j] * (c[i] + r[j]) ** 2 for i in range(len(cats)) for j in range(len(cats)) if i != j)
        se = float(np.sqrt(max(A + B - (k - pe * (1 - k)) ** 2, 0.0) / n) / (1 - pe))
    return {"n": n, "observed_agreement": po, "expected_agreement": pe, "kappa": k,
            "kappa_se_fleiss_cohen_everitt": se, "kappa_ci95_asymptotic": None if k is None else [k - 1.96 * se, k + 1.96 * se]}

def diag(test_invalid, ref_invalid):
    t, r = np.asarray(test_invalid, bool), np.asarray(ref_invalid, bool)
    tp, fp, fn, tn = int((t & r).sum()), int((t & ~r).sum()), int((~t & r).sum()), int((~t & ~r).sum())
    f = lambda k, n: {"k": k, "n": n, "value": (k / n if n else None), "wilson95": wilson(k, n)}
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "sensitivity": f(tp, tp + fn), "specificity": f(tn, tn + fp),
            "ppv": f(tp, tp + fp), "npv": f(tn, tn + fn)}

def read_responses(path):
    raw = open(path, "rb").read()
    H = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False, encoding="utf-8")
    H.attrs["sha256"] = hashlib.sha256(raw).hexdigest(); return H

def check_complete(H):
    problems = []
    if len(H) != N_CASES or H.display_order.nunique() != N_CASES: problems.append(f"{H.display_order.nunique()} of {N_CASES} cases have a final judgment")
    if not H.human_judgment.isin(JUDGMENTS).all(): problems.append("invalid judgment values")
    inv = H.human_judgment == "INVALID"
    if not H.loc[inv, "human_failure_category"].isin(HUMAN_CATEGORIES).all(): problems.append("INVALID without a valid category")
    if ((H.human_failure_category == "OTHER") & (H.human_other_text.str.strip() == "")).any(): problems.append("OTHER without explanation")
    return problems

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--responses", default=f"{HA}/outputs/human_audit_responses.csv")
    ap.add_argument("--state-dir", default=f"{HA}/human_geometry_audit_app/state")
    ap.add_argument("--out-dir", default=f"{HA}/comparison")
    ap.add_argument("--randomization", default=f"{HA}/HUMAN_AUDIT_RANDOMIZATION.csv")
    ap.add_argument("--manifest", default=f"{HA}/HUMAN_AUDIT_CASE_MANIFEST.csv")
    ap.add_argument("--devin-labels", default=f"{ROOT}/sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv")
    a = ap.parse_args(argv)

    # ---- 1. completeness gate (human data only; no prior label is opened before this passes) ----
    if not os.path.exists(a.responses): sys.exit(f"NOT RUN: {a.responses} does not exist")
    H = H_raw = read_responses(a.responses); resp_sha = H_raw.attrs["sha256"]
    R = pd.read_csv(a.randomization); M = pd.read_csv(a.manifest)
    problems = check_complete(H)
    if problems: sys.exit("NOT RUN (audit incomplete or malformed): " + "; ".join(problems))
    H["display_order"] = H.display_order.astype(int)
    H = H.merge(R[["display_order", "case_id", "blinded_case"]], on="display_order", how="left", suffixes=("_blinded", ""))
    assert (H.case_id_blinded == H.blinded_case).all(), "blinded case labels do not match the randomization file"
    rev = M.set_index("display_order").artifact_revision
    stale = H[H.artifact_revision != H.display_order.map(rev)]
    if len(stale): sys.exit(f"NOT RUN: {len(stale)} responses were made on a different artifact revision")

    # ---- 2. lock the rating app, re-read the responses written before the lock, then unblind ----
    os.makedirs(a.state_dir, exist_ok=True); lock = f"{a.state_dir}/AUDIT_LOCKED.json"
    if not os.path.exists(lock):
        with open(lock, "w", encoding="utf-8") as fh:
            json.dump({"locked_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "reason": "post-audit comparison started"}, fh, indent=1)
        time.sleep(LOCK_SETTLE_SECONDS)
    H2 = read_responses(a.responses)
    if H2.attrs["sha256"] != resp_sha: sys.exit("NOT RUN: responses changed while locking; rerun the comparison")
    L = json.load(open(lock, encoding="utf-8"))
    if L.get("responses_sha256") not in (None, resp_sha): sys.exit("NOT RUN: responses differ from those recorded at lock time")
    L["responses_sha256"] = resp_sha
    with open(lock, "w", encoding="utf-8") as fh: json.dump(L, fh, indent=1)
    D = pd.read_csv(a.devin_labels)
    X = H.merge(D[["audit_id", "stratum", "kind", "gate2_flagged", "true_invalid", "category", "confidence", "repaired_rule_accepts"]],
                left_on="case_id", right_on="audit_id", how="left", validate="one_to_one")
    assert X.audit_id.notna().all() and len(X) == N_CASES
    X["devin"] = np.where(X.true_invalid.astype(bool), "INVALID", "VALID")
    X["auto_invalid"] = X.gate2_flagged.astype(bool)
    X["repaired_rejects"] = ~X.repaired_rule_accepts.astype(bool)
    hb = X[X.human_judgment != "UNCERTAIN"]; ref = hb.human_judgment == "INVALID"

    out = {"generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "terminology": "human labels = independent human reference classification (single human rater; not ground truth)",
           "inputs": {"responses": os.path.relpath(a.responses, ROOT), "responses_sha256": resp_sha,
                      "devin_labels": os.path.relpath(a.devin_labels, ROOT), "devin_labels_sha256": sha(a.devin_labels),
                      "randomization_sha256": sha(a.randomization), "manifest_sha256": sha(a.manifest)},
           "n_cases": N_CASES, "human_counts": X.human_judgment.value_counts().reindex(JUDGMENTS, fill_value=0).astype(int).to_dict(),
           "sample_note": "The 188 cases are a stratified, flag-enriched sample; diagnostic metrics describe this sample and are not prevalence-weighted."}
    # 1-2: primary binary agreement, UNCERTAIN excluded
    out["primary_binary_excluding_uncertain"] = {"raw_agreement": float(np.mean(hb.human_judgment == hb.devin)), "n": int(len(hb)),
                                                 "n_agree": int((hb.human_judgment == hb.devin).sum()),
                                                 "raw_agreement_wilson95": wilson(int((hb.human_judgment == hb.devin).sum()), len(hb)),
                                                 "cohen_kappa": kappa(hb.human_judgment, hb.devin, ("VALID", "INVALID"))}
    # 3: UNCERTAIN as a third category
    out["secondary_three_category"] = {"raw_agreement_uncertain_counted_as_disagreement": float(np.mean(X.human_judgment == X.devin)),
                                       "n": N_CASES, "n_uncertain": int((X.human_judgment == "UNCERTAIN").sum()),
                                       "cohen_kappa_3cat": kappa(X.human_judgment, X.devin, JUDGMENTS)}
    # 5: confusion matrices
    out["confusion_human_x_devin"] = pd.crosstab(X.human_judgment, X.devin).reindex(index=list(JUDGMENTS), columns=["VALID", "INVALID"], fill_value=0).astype(int).to_dict(orient="index")
    out["confusion_human_x_automated_flag"] = pd.crosstab(X.human_judgment, X.auto_invalid.map({True: "FLAGGED", False: "NOT_FLAGGED"})).reindex(index=list(JUDGMENTS), columns=["NOT_FLAGGED", "FLAGGED"], fill_value=0).astype(int).to_dict(orient="index")
    # 6-9: diagnostic accuracy with human reference (UNCERTAIN excluded)
    out["automated_gate2_flag_vs_human_reference"] = diag(hb.auto_invalid, ref)
    out["devin_manual_label_vs_human_reference"] = diag(hb.devin == "INVALID", ref)
    out["repaired_rule_rejection_vs_human_reference"] = diag(hb.repaired_rejects, ref)
    # 4 / Phase 12: failure-category agreement among cases both call INVALID
    both = X[(X.human_judgment == "INVALID") & (X.devin == "INVALID")].copy()
    both["devin_mapped"] = both.category.map(DEVIN_TO_HUMAN)
    out["category_agreement_both_invalid"] = {"n": int(len(both)), "n_exact_mapped_agreement": int((both.devin_mapped == both.human_failure_category).sum()),
        "exact_mapped_agreement": (float(np.mean(both.devin_mapped == both.human_failure_category)) if len(both) else None),
        "mapping": DEVIN_TO_HUMAN,
        "confusion_human_x_devin_mapped": pd.crosstab(both.human_failure_category, both.devin_mapped).astype(int).to_dict(orient="index"),
        "confusion_human_x_devin_native": pd.crosstab(both.human_failure_category, both.category).astype(int).to_dict(orient="index")}
    # 10-11: disagreements
    dis = hb[hb.human_judgment != hb.devin]
    out["disagreements_binary"] = {"count": int(len(dis)), "cases": [{"case_id": r.case_id, "blinded_case": r.blinded_case, "human": r.human_judgment,
                                   "devin": r.devin, "devin_category": r.category, "human_category": r.human_failure_category} for r in dis.itertuples()]}
    out["uncertain_cases"] = [{"case_id": r.case_id, "blinded_case": r.blinded_case, "devin": r.devin} for r in X[X.human_judgment == "UNCERTAIN"].itertuples()]
    # pre-specified: three pairs of source cases share an identical segment, midpoint and attachment (identical panels); report human consistency
    Mi = M.set_index("case_id"); pairs = []
    for _, g in M[M.panel_local_sha256.duplicated(keep=False)].groupby("panel_local_sha256"):
        hj = X.set_index("case_id").loc[list(g.case_id)]
        pairs.append({"case_ids": list(g.case_id), "human_judgments": list(hj.human_judgment), "consistent": bool(hj.human_judgment.nunique() == 1)})
    out["identical_panel_pairs_human_consistency"] = pairs
    out["by_stratum_descriptive"] = {s: {"n": int(len(g)), "human_invalid": int((g.human_judgment == "INVALID").sum()), "human_uncertain": int((g.human_judgment == "UNCERTAIN").sum()),
                                         "devin_invalid": int((g.devin == "INVALID").sum())} for s, g in X.groupby("stratum")}
    os.makedirs(a.out_dir, exist_ok=True)
    json.dump(out, open(f"{a.out_dir}/HUMAN_VS_DEVIN_GEOMETRY_AUDIT_COMPARISON.json", "w"), indent=1, default=float)
    X[["case_id", "blinded_case", "display_order", "stratum", "kind", "human_judgment", "human_failure_category", "devin", "category", "gate2_flagged",
       "repaired_rule_accepts"]].to_csv(f"{a.out_dir}/HUMAN_VS_DEVIN_GEOMETRY_AUDIT_MERGED.csv", index=False)
    p = out["primary_binary_excluding_uncertain"]
    print(f"binary agreement {p['raw_agreement']:.3f} (n={p['n']}), kappa {p['cohen_kappa']['kappa']}, disagreements {out['disagreements_binary']['count']}")
    return out

if __name__ == "__main__":
    main()
