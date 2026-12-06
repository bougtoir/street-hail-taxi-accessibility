#!/usr/bin/env python3
"""NYC Gate 1.6 semantic audits; writes the `audits` section of the canonical registry. Opens no TLC file."""
import os, json, math, ast, numpy as np, pandas as pd, networkx as nx, osmnx as ox, geopandas as gpd
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from common16 import *
CANON = f"{ROOT}/analysis/nyc_gate16_canonical_results.json"; res = json.load(open(CANON))
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); major = cand.w_road.to_numpy() >= 0.99
BAD = {"motorway", "motorway_link", "trunk", "trunk_link", "pedestrian"}
a = {"per_tolerance": {}}
for t in TOLS:
    z = load(t); E, D, att = z["E"], z["D"], z["attached"]; J, Dj = z["J_stay"], z["Dj_stay"]; JP = np.load(f"{PROC}/perm_t{t}.npy", mmap_mode="r"); c = {}
    c["stay_option_exists_for_attached"] = bool((J[:, :, att] >= 0).all()); c["unattached_excluded"] = bool((J[:, :, ~att] == -1).all() and (z["NM_stay"][:, ~att] == -1).all())
    c["attached_iff_origin_attach_le_T"] = bool(np.array_equal(att, z["origin_attach_m"] <= t))
    so = SC[:, O][:, None, :]; Ja = np.where(J >= 0, J, 0); sj = np.stack([np.take_along_axis(SC, Ja[:, b], 1) for b in range(4)], 1)
    c["min_proxy_gain_of_choice"] = float(np.min((sj - so)[:, :, att]))
    for b, r in enumerate(RADII):
        c[f"radius_ok_{r}"] = bool(np.nanmax(Dj[:, b]) <= r)
        S = sets(z, b)
        c[f"nm_in_set_{r}"] = bool(all(z["NM_stay"][b, i] in S[i] for i in range(NO) if z["NM_stay"][b, i] >= 0))
        c[f"nm_major_{r}"] = bool(major[z["NM_stay"][b][z["NM_stay"][b] >= 0]].all())
        c[f"perm_in_set_{r}"] = bool(all(int(JP[p, q, b, i]) in S[i] for p in range(0, JP.shape[0], 25) for q in (0, 5) for i in range(0, NO, 7) if att[i]))
    ch = np.unique(np.concatenate([J.ravel(), z["NM_stay"].ravel()])); ch = ch[ch >= 0]
    c["chosen_all_hail_ok"] = bool(cand.hail_ok.iloc[ch].all() and not cand.highway1.iloc[ch].isin(BAD).any())
    c["candidate_leg_le_T"] = bool(np.nanmax(z["LEG"]) <= t + 1e-9)
    a["per_tolerance"][str(t)] = c
z25 = load(25); g15 = dict(np.load(f"{P15}/sel_s10.npz"))
a["T25_reproduces_gate15_primary"] = {k: bool(np.array_equal(z25[k], g15[k], equal_nan=True)) for k in ("E", "D", "J_stay", "Dj_stay", "NM_stay", "k_alt", "origin_in_C")}
a["T25_permutations_equal_gate15"] = bool(np.array_equal(np.load(f"{PROC}/perm_t25.npy", mmap_mode="r"), np.load(f"{P15}/perm_stay_s10.npy", mmap_mode="r")))
# CRS / units: local equirectangular metres vs UTM 18N (EPSG:32618)
rng = np.random.default_rng(7); idx = rng.choice(nc, (2000, 2)); cm = to_m(np.c_[cand.mx, cand.my])
dl = np.linalg.norm(cm[idx[:, 0]] - cm[idx[:, 1]], axis=1)
pu = gpd.GeoSeries(gpd.points_from_xy(cand.mx, cand.my), crs=4326).to_crs(32618); ux = np.c_[pu.x, pu.y]
du = np.linalg.norm(ux[idx[:, 0]] - ux[idx[:, 1]], axis=1); m = du > 1
a["crs_local_vs_utm"] = {"max_rel_err": float(np.max(np.abs(dl[m] - du[m]) / du[m])), "max_abs_err_m_within_100m": float(np.max(np.abs(dl - du)[du <= 100])) if (du <= 100).any() else None}
# independent network-distance check
spec = os.path.join(os.path.dirname(__file__), "select_gate16.py"); tree = ast.parse(open(spec).read()); ns = {}
exec(compile(ast.Module([n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.FunctionDef) and n.name == "build")], []), "sg", "exec"), ns)
W0 = ox.load_graphml(f"{RAW}/osm_walk_graph.graphml"); ns["Wund"] = W0.to_undirected(); ns["X0"] = {n: (d["x"], d["y"]) for n, d in W0.nodes(data=True)}
G, X = ns["build"](SPACING); ids = np.array(list(G.nodes())); wm = to_m(np.array([X[n] for n in ids])); wt = cKDTree(wm); a["network_distance_check"] = {}
for t in (10, 50):
    z = load(t); errs = []
    for i in rng.choice(NO, 30, replace=False):
        st = ids[wt.query(cm[O[i]])[1]]; ok = np.where(z["E"][i] >= 0)[0]
        for col in rng.choice(ok, min(5, len(ok)), replace=False):
            e = z["E"][i, col]; nodes = ids[wt.query_ball_point(cm[e], float(t))]
            d = min((nx.shortest_path_length(G, st, n, weight="length") for n in nodes if nx.has_path(G, st, n)), default=np.inf); errs.append(abs(d - z["D"][i, col]))
    a["network_distance_check"][str(t)] = {"n_pairs": len(errs), "max_abs_err_m": float(max(errs))}
def refs(p):
    t = ast.parse(open(p).read()); body = t.body[1:] if t.body and isinstance(t.body[0], ast.Expr) else t.body
    txt = "\n".join(ast.unparse(n) for n in body).lower(); return [w for w in ("counts_", "kernel_", "pickups", "tlc", "n50") if w in txt]
a["outcome_refs_in_selector_code"] = {f: refs(os.path.join(os.path.dirname(__file__), f)) for f in ("select_gate16.py", "common16.py", "decide_primary_gate16.py")}
a["stay_implies_zero_dY"] = bool(all(e["P_zero"] + 1e-12 >= e["stay_share"] for e in res["results"].values()))
a["outcome_counts_reproduce_gate1"] = res["outcome_count_reproduction"]
a["all_checks_pass"] = bool(all(v for c in a["per_tolerance"].values() for v in c.values() if isinstance(v, bool))
    and all(c["min_proxy_gain_of_choice"] >= 0 for c in a["per_tolerance"].values()) and all(a["T25_reproduces_gate15_primary"].values())
    and a["T25_permutations_equal_gate15"] and a["crs_local_vs_utm"]["max_rel_err"] < 0.01 and all(v["max_abs_err_m"] < 0.01 for v in a["network_distance_check"].values())
    and not any(a["outcome_refs_in_selector_code"].values()) and a["stay_implies_zero_dY"] and all(a["outcome_counts_reproduce_gate1"].values()))
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, float) and not math.isfinite(x): return None
    return x
res["audits"] = a; txt = json.dumps(clean(res), indent=1, default=float, allow_nan=False); open(CANON, "w").write(txt)
print(json.dumps(a, indent=0)[:2500])
