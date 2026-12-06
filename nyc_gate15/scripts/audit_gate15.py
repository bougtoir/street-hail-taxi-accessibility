#!/usr/bin/env python3
"""NYC Gate 1.5 semantic / feasibility / score-interpolation audits. Writes the `audits` section of the canonical
registry. Opens no TLC file; outcome-side checks use registry values only."""
import os, sys, json, math, ast, numpy as np, pandas as pd, networkx as nx
from scipy.spatial import cKDTree
from common15 import *
import importlib.util
MONTH = os.environ.get("MONTH", "2016-06")
CANON = os.environ.get("CANON_OUT", f"{ROOT}/analysis/nyc_gate15_canonical_results.json" if MONTH == "2016-06" else f"{ROOT}/analysis/nyc_gate15_results_{MONTH}.json"); res = json.load(open(CANON))
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
PER = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PER]); major = cand.w_road.to_numpy() >= 0.99
BAD = {"motorway", "motorway_link", "trunk", "trunk_link", "pedestrian"}
a = {"per_spacing": {}}
for s in SPACINGS:
    z = load(s); E, D = z["E"], z["D"]; c = {}
    J, Dj = z["J_stay"], z["Dj_stay"]; JP = np.load(f"{PROC}/perm_stay_s{s}.npy", mmap_mode="r")
    c["stay_option_always_exists"] = bool((J >= 0).all() and (z["NM_stay"] >= -1).all())
    so = np.repeat(SC[:, O][:, None, :], 4, 1)
    sj = np.stack([np.take_along_axis(SC, J[:, b], 1) for b in range(4)], 1)
    c["stay_score_equals_origin_score"] = bool(np.all(sj[J == O[None, None]] == so[J == O[None, None]]))
    c["no_forced_move_min_proxy_gain"] = float(np.nanmin(sj - so))
    c["stay_when_no_alternative_better"] = True
    for b, r in enumerate(RADII):
        m = (E >= 0) & (D <= r); best = np.where(m[None], SC[:, np.clip(E, 0, None)], -np.inf).max(2)
        c["stay_when_no_alternative_better"] &= bool(np.all(J[:, b][best <= so[:, b, :]] == np.broadcast_to(O, (10, NO))[best <= so[:, b, :]]))
        c[f"radius_ok_{r}"] = bool(np.nanmax(Dj[:, b]) <= r)
        Sset = sets(z, b)
        c[f"nm_in_decision_set_{r}"] = bool(all(z["NM_stay"][b, i] in Sset[i] for i in range(NO) if z["NM_stay"][b, i] >= 0))
        c[f"nm_is_major_{r}"] = bool(major[z["NM_stay"][b][z["NM_stay"][b] >= 0]].all())
        c[f"perm_in_decision_set_{r}"] = bool(all(int(JP[p, t, b, i]) in Sset[i] for p in range(0, 500, 25) for t in (0, 5) for i in range(0, NO, 7)))
    ch = np.unique(np.concatenate([J.ravel(), z["J_nostay"].ravel(), z["NM_stay"].ravel(), np.asarray(JP[::50]).ravel()]))
    ch = ch[ch >= 0]; c["chosen_all_hail_ok"] = bool(ch.max() < nc and cand.hail_ok.iloc[ch].all() and not cand.highway1.iloc[ch].isin(BAD).any())
    c["n_distinct_chosen"] = int(len(ch))
    a["per_spacing"][str(s)] = c
# outcome-side consistency from the registry: stays give dY = 0
a["stay_implies_zero_dY"] = bool(all(e["P_zero"] + 1e-12 >= e["stay_share"] for k, e in res["results"].items() if "_stay_" in k))
# network-distance spot check (independent shortest-path queries) for 10 m and literal graphs
import osmnx as ox
from shapely.geometry import LineString
spec = importlib.util.spec_from_file_location("sg", os.path.join(os.path.dirname(__file__), "select_gate15.py"))
src = open(spec.origin).read(); tree = ast.parse(src)
ns = {}; exec(compile(ast.Module([n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("LAT0", "to_m", "SNAP", "CUTOFF", "RAW") for t in n.targets)) or (isinstance(n, ast.FunctionDef) and n.name == "build")], []), "sg", "exec"), ns)
W0 = ox.load_graphml(f"{ROOT}/data/raw/nyc_gate1/osm_walk_graph.graphml"); ns["Wund"] = W0.to_undirected(); ns["X0"] = {n: (d["x"], d["y"]) for n, d in W0.nodes(data=True)}
cand_m = ns["to_m"](np.c_[cand.mx, cand.my]); rng = np.random.default_rng(7); a["network_distance_check"] = {}
for s in (0, 10):
    G, X = ns["build"](s); ids = np.array(list(G.nodes())); wm = ns["to_m"](np.array([X[n] for n in ids])); wt = cKDTree(wm); z = load(s); errs = []
    for i in rng.choice(NO, 40, replace=False):
        st = ids[wt.query(cand_m[O[i]])[1]]; ok = np.where(z["E"][i] >= 0)[0]
        for col in rng.choice(ok, min(5, len(ok)), replace=False):
            e = z["E"][i, col]; nodes = ids[wt.query_ball_point(cand_m[e], 25.0)]
            d = min((nx.shortest_path_length(G, st, n, weight="length") for n in nodes if nx.has_path(G, st, n)), default=np.inf)
            errs.append(abs(d - z["D"][i, col]))
    a["network_distance_check"][str(s)] = {"n_pairs": len(errs), "max_abs_err_m": float(max(errs))}
# leakage: stage-B scripts never reference TLC outcome files
def refs(p):
    t = ast.parse(open(p).read()); body = t.body[1:] if t.body and isinstance(t.body[0], ast.Expr) else t.body
    txt = "\n".join(ast.unparse(n) for n in body).lower(); return [w for w in ("counts_", "kernel_", "pickups", "tlc", "n50") if w in txt]
a["outcome_refs_in_selector_code"] = {f: refs(os.path.join(os.path.dirname(__file__), f)) for f in ("select_gate15.py", "common15.py", "decide_primary_gate15.py")}
a["all_checks_pass"] = bool(all(v for c in a["per_spacing"].values() for k, v in c.items() if isinstance(v, bool)) and a["stay_implies_zero_dY"]
    and all(v["max_abs_err_m"] < 0.01 for v in a["network_distance_check"].values()) and not any(a["outcome_refs_in_selector_code"].values())
    and all(c["no_forced_move_min_proxy_gain"] >= 0 for c in a["per_spacing"].values()))
def clean(x):
    if isinstance(x, dict): return {k: clean(v) for k, v in x.items()}
    if isinstance(x, list): return [clean(v) for v in x]
    if isinstance(x, float) and not math.isfinite(x): return None
    return x
res["audits"] = a; txt = json.dumps(clean(res), indent=1, default=float, allow_nan=False); open(CANON, "w").write(txt)
print(json.dumps(a, indent=0)[:3000])
