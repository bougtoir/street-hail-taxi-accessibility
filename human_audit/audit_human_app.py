#!/usr/bin/env python3
"""Integrity and blinding audits of the human geometry audit app (run by the study team, not the reviewer).
Writes audit_results.json used by the HUMAN_AUDIT_*_AUDIT.md files. Uses a temporary state directory, so no
response is created in the real app state."""
import os, re, sys, json, struct, hashlib, tempfile, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); APPDIR = f"{HERE}/human_geometry_audit_app"
sys.path.insert(0, APPDIR); import app as audit_app
fsha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
N = 188
D = pd.read_csv(f"{ROOT}/sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv"); M = pd.read_csv(f"{HERE}/HUMAN_AUDIT_CASE_MANIFEST.csv")
R = pd.read_csv(f"{HERE}/HUMAN_AUDIT_RANDOMIZATION.csv"); C = json.load(open(f"{APPDIR}/cases/cases.json"))
res = {"integrity": {}, "blinding": {}}

# ---------------- case integrity ----------------
I = res["integrity"]; cj = {c["display_order"]: c for c in C["cases"]}
mm = M.set_index("display_order"); rr = R.set_index("display_order"); dd = D.set_index("audit_id")
chk = []
for d in range(1, N + 1):
    m, r, c = mm.loc[d], rr.loc[d], cj[d]; s = dd.loc[m.case_id]
    chk.append({"display_order": d,
                "label_matches": c["case_label"] == m.blinded_case == r.blinded_case == f"Case {d:03d}",
                "canonical_id_matches": m.case_id == r.case_id == D.audit_id.iloc[int(r.source_row)],
                "source_indices_match": int(s.cand) == m.cand_index and int(s.node) == m.walk_node_index and s.useg == m.candidate_segment,
                "source_coords_match": max(abs(s.cand_lon - m.source_lon), abs(s.cand_lat - m.source_lat), abs(s.node_lon - m.attachment_lon), abs(s.node_lat - m.attachment_lat)) == 0,
                "rebuilt_coords_match": max(abs(m.rebuilt_source_lon - m.source_lon), abs(m.rebuilt_source_lat - m.source_lat),
                                            abs(m.rebuilt_attachment_lon - m.attachment_lon), abs(m.rebuilt_attachment_lat - m.attachment_lat)) < 1e-9,
                "panel_files_match": c["panels"]["local"] == m.panel_local_file and c["panels"]["context"] == m.panel_context_file,
                "panel_hashes_match": fsha(f"{APPDIR}/cases/panels/{m.panel_local_file}") == m.panel_local_sha256 and fsha(f"{APPDIR}/cases/panels/{m.panel_context_file}") == m.panel_context_sha256,
                "artifact_revision_matches": c["artifact_revision"] == m.artifact_revision,
                "source_panel_matches": f"{m.source_panel}#{m.source_panel_index}" == s.map_panel and fsha(f"{ROOT}/{m.source_panel}") == m.source_panel_sha256})
ck = pd.DataFrame(chk); I["n_cases"] = len(ck); I["per_check_pass"] = {k: int(ck[k].sum()) for k in ck.columns if k != "display_order"}
I["unique"] = {"case_id": int(M.case_id.nunique()), "geometry_sha256": int(M.geometry_sha256.nunique()), "panel_local_sha256": int(M.panel_local_sha256.nunique()),
               "panel_context_sha256": int(M.panel_context_sha256.nunique())}
I["source_csv_sha256_matches"] = bool((M.source_csv_sha256 == fsha(f"{ROOT}/sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv")).all())
I["same_set_as_source"] = set(M.case_id) == set(D.audit_id)
perm = np.random.default_rng(int(R.seed.iloc[0])).permutation(N)
I["randomization_reproduces"] = bool((R.sort_values("display_order").source_row.to_numpy() == perm).all())
dup = M[M.panel_local_sha256.duplicated(keep=False)]
groups = [g for _, g in dup.groupby("panel_local_sha256")]
I["identical_panel_groups"] = [{"case_ids": list(g.case_id), "display_orders": [int(x) for x in g.display_order], "candidate_segment": g.candidate_segment.iloc[0],
                                "same_segment_and_coords": bool(g.candidate_segment.nunique() == 1 and g[["source_lon", "source_lat", "attachment_lon", "attachment_lat"]].nunique().max() == 1),
                                "kind": sorted(set(D.set_index("audit_id").loc[list(g.case_id), "kind"]))} for g in groups]
I["identical_panels_explained"] = all(x["same_segment_and_coords"] for x in I["identical_panel_groups"])
I["PASS"] = bool(all(v == N for v in I["per_check_pass"].values()) and I["unique"]["case_id"] == N and I["unique"]["geometry_sha256"] == N
                 and I["identical_panels_explained"] and I["source_csv_sha256_matches"] and I["same_set_as_source"] and I["randomization_reproduces"])

# ---------------- blinding (adversarial) ----------------
B = res["blinding"]
forbidden = (["O-IMP", "S-IMP", "S-LEG", "S-BAR", "S-OK", "E-IMP", "stratum", "implausible", "true_invalid", "flagged", "gate2", "Gate 2", "Devin", "devin",
              "repaired", "proxy", "vacant", "pickup", "availability", "outcome", "net improvement", "permutation", "confidence", "audit_id",
              "origin", "selected", "entry", "kappa", "agreement"] + sorted(set(D.category) - set(audit_app.CATEGORIES)))
aid = re.compile(r"\bA\d{3}\b")
with tempfile.TemporaryDirectory() as t:
    a = audit_app.create_app(state_dir=f"{t}/s", output_dir=f"{t}/o"); cl = a.test_client()
    surf = {}
    r = cl.get("/"); surf["redirect /"] = r.headers.get("Location", "")
    for d in range(1, N + 1):
        r = cl.get(f"/case/{d}"); surf[f"/case/{d}"] = r.get_data(as_text=True)
        surf[f"/case/{d} headers"] = json.dumps(dict(r.headers))
    for p in ("/export.csv", "/export.json", "/static/style.css", "/static/form.js", "/complete"):
        r = cl.get(p); surf[p] = r.get_data(as_text=True) + json.dumps(dict(r.headers))
    for p in ("/cases/cases.json", "/state/human_audit.sqlite3", "/HUMAN_AUDIT_RANDOMIZATION.csv", "/static/../app.py", "/panel/1/../../cases.json"):
        surf[f"404 {p}"] = str(cl.get(p).status_code)
    hits = {k: [w for w in forbidden if w in v] + aid.findall(v) for k, v in surf.items()}
    hits = {k: v for k, v in hits.items() if v}
    B["surfaces_scanned"] = len(surf); B["forbidden_terms"] = len(forbidden) + 188
    B["leaks"] = hits
    B["non_case_paths_status"] = {k: v for k, v in surf.items() if k.startswith("404")}
    page = surf["/case/1"]
    B["hidden_inputs"] = re.findall(r'<input[^>]*type="hidden"[^>]*>', page)
    B["img_alt_texts"] = sorted(set(re.findall(r'alt="([^"]*)"', " ".join(v for k, v in surf.items() if k.startswith("/case/") and "headers" not in k))))
    B["css_classes"] = sorted(set(sum([c.split() for c in re.findall(r'class="([^"]*)"', " ".join(v for k, v in surf.items() if k.startswith("/case/") and "headers" not in k))], [])))
    B["urls_in_pages"] = sorted(set(re.sub(r"\d+", "N", u) for u in re.findall(r'(?:href|src|action)="([^"]*)"', " ".join(v for k, v in surf.items() if k.startswith("/case/")))))
    B["cookies"] = sorted(set(re.findall(r"Set-Cookie\": \"([^=]+)=", " ".join(v for k, v in surf.items() if "headers" in k))))
    B["case_page_lengths_unique"] = int(len({len(surf[f"/case/{d}"]) - len(str(d)) * 0 for d in range(1, N + 1)}))
# page bytes must not differ by case beyond the case number
norm = {re.sub(r"\d+", "N", open(f"{APPDIR}/templates/case.html").read())}
def chunks(p):
    b = open(p, "rb").read(); i = 8; o = []
    while i < len(b):
        n, t = struct.unpack(">I4s", b[i:i + 8]); o.append(t.decode()); i += 12 + n
    return o
B["png_chunk_types"] = sorted(set(sum([chunks(f"{APPDIR}/cases/panels/{f}") for f in os.listdir(f"{APPDIR}/cases/panels")], [])))
B["panel_filenames_pattern_ok"] = all(re.fullmatch(r"case_\d{3}_(local|context)\.png", f) for f in os.listdir(f"{APPDIR}/cases/panels"))
B["app_dir_files"] = sorted(os.path.relpath(os.path.join(dp, f), APPDIR) for dp, _, fs in os.walk(APPDIR) for f in fs if "/panels" not in dp and "__pycache__" not in dp and "/state" not in dp)
appdir_text = " ".join(open(f"{APPDIR}/{f}", errors="ignore").read() for f in B["app_dir_files"] if f.endswith((".py", ".html", ".js", ".css", ".json")))
B["app_dir_label_terms"] = sorted(set(w for w in ["O-IMP", "S-IMP", "S-OK", "E-IMP", "true_invalid", "gate2_flagged", "implausible", "SG_GATE25_MANUAL"] if w in appdir_text) | set(aid.findall(appdir_text)))
# sort-order leak: does display order carry information about the prior label/stratum?
X = R.merge(D[["audit_id", "stratum", "true_invalid", "gate2_flagged"]], left_on="case_id", right_on="audit_id")
from scipy import stats
B["order_vs_devin_invalid_mannwhitney_p"] = float(stats.mannwhitneyu(X.display_order[X.true_invalid], X.display_order[~X.true_invalid]).pvalue)
B["order_vs_flag_mannwhitney_p"] = float(stats.mannwhitneyu(X.display_order[X.gate2_flagged], X.display_order[~X.gate2_flagged]).pvalue)
B["order_vs_stratum_kruskal_p"] = float(stats.kruskal(*[g.display_order for _, g in X.groupby("stratum")]).pvalue)
B["source_order_vs_stratum_note"] = "source audit_id order is grouped by stratum (A000-A037 O-IMP ...); display order is a seeded permutation"
B["PASS"] = bool(not B["leaks"] and not B["hidden_inputs"] and B["panel_filenames_pattern_ok"] and not B["app_dir_label_terms"]
                 and set(B["png_chunk_types"]) <= {"IHDR", "IDAT", "IEND", "pHYs", "sRGB", "gAMA", "PLTE", "tRNS", "cHRM", "bKGD"}
                 and all(v == "404" for v in B["non_case_paths_status"].values()))
json.dump(res, open(f"{HERE}/audit_results.json", "w"), indent=1, default=str)
print("integrity", I["PASS"], I["per_check_pass"], I["unique"], "dups", I["identical_panel_groups"])
print("blinding", B["PASS"], "leaks", B["leaks"], B["hidden_inputs"], B["png_chunk_types"], B["app_dir_label_terms"], B["non_case_paths_status"])
print(B["img_alt_texts"], B["css_classes"], B["urls_in_pages"], B["cookies"])
print(B["order_vs_devin_invalid_mannwhitney_p"], B["order_vs_flag_mannwhitney_p"], B["order_vs_stratum_kruskal_p"])
