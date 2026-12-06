#!/usr/bin/env python3
"""Tokyo candidate counts k per origin and radius (outcome-free).

Rebuilds the Tokyo drive/walk graphs from the archived OSMnx cache (cache/),
reproduces run_relocation.py's candidate table, origin draw (seed 42) and
25 m / 500 m reachable sets, and counts the candidates k other than the origin
segment.  Checks every selected segment and walk distance stored in
data/processed/ablation_results.parquet against the rebuilt reachable sets.
No proxy score or outcome is read."""
import os, json, math, numpy as np, pandas as pd, osmnx as ox, networkx as nx
from scipy.spatial import cKDTree
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{ROOT}/reconstruction/data"
os.makedirs(OUT, exist_ok=True)
ox.settings.use_cache = True
ox.settings.cache_folder = f"{ROOT}/cache"
ox.settings.overpass_rate_limit = False
LAT0 = math.radians(35.68)
to_m = lambda xy: np.c_[np.asarray(xy)[:, 0] * 111320 * math.cos(LAT0), np.asarray(xy)[:, 1] * 110540]
RADII = [100, 200, 300, 500]

wards = ["Chiyoda, Tokyo, Japan", "Chuo, Tokyo, Japan", "Minato, Tokyo, Japan",
         "Shinjuku, Tokyo, Japan", "Shibuya, Tokyo, Japan"]
poly = unary_union([ox.geocode_to_gdf(w).geometry.iloc[0] for w in wards])
G = ox.graph_from_polygon(poly, network_type="drive", retain_all=False, simplify=True)
W = ox.graph_from_polygon(poly, network_type="walk", retain_all=False, simplify=True)

edges = ox.graph_to_gdfs(G, nodes=False).reset_index()
edges = edges[edges.geometry.notna()].copy()
mid = edges.geometry.apply(lambda g: g.interpolate(0.5, normalized=True))
edges["mx"], edges["my"] = mid.x, mid.y
# Simplified edges carry highway lists in hash-seed-dependent order; an edge is a candidate only if no
# component is excluded, which reproduces the stored Tokyo candidate table for every PYTHONHASHSEED.
NOT_HAIL = {"motorway", "motorway_link", "trunk", "trunk_link", "pedestrian"}
edges["hail_ok"] = edges["highway"].apply(lambda h: not NOT_HAIL.intersection(h if isinstance(h, list) else [h]))
cand = edges[edges.hail_ok].reset_index(drop=True)
cand_m = to_m(np.c_[cand.mx, cand.my])
edge_tree = cKDTree(cand_m)

wn = ox.graph_to_gdfs(W, edges=False)
W_und = W.to_undirected()
wn_m = to_m(np.c_[wn.x, wn.y]); wn_ids = wn.index.to_numpy()
pos_of = {n: i for i, n in enumerate(wn_ids)}
wtree = cKDTree(wn_m)
rng = np.random.default_rng(42)
orig_idx = rng.choice(len(cand), size=2000, replace=False)

rows, reach = [], []
for i, oi in enumerate(orig_idx):
    _, wi = wtree.query(cand_m[oi])
    L = nx.single_source_dijkstra_path_length(W_und, wn_ids[wi], cutoff=500, weight="length")
    ids = np.fromiter(L.keys(), np.int64); d = np.fromiter(L.values(), float)
    pairs = edge_tree.query_ball_point(wn_m[[pos_of[n] for n in ids]], r=25.0)
    ed = {}
    for j, el in enumerate(pairs):
        for e in el:
            if e not in ed or d[j] < ed[e]:
                ed[e] = d[j]
    reach.append(ed)
    for r in RADII:
        inr = [e for e, v in ed.items() if v <= r]
        if not inr:
            continue
        has_o = int(oi) in inr
        rows.append({"origin": i, "radius": r, "n_reachable": len(inr), "origin_in_set": has_o,
                     "k": len(inr) - int(has_o)})
k = pd.DataFrame(rows)

# consistency with the stored Tokyo selections (ablation_results.parquet: eid = candidate index)
ab = pd.read_parquet(f"{ROOT}/data/processed/ablation_results.parquet", columns=["origin", "radius", "eid", "walk_m"])
ok_e = ok_d = 0
for o, r, e, w in ab.itertuples(index=False):
    v = reach[o].get(int(e))
    ok_e += v is not None and v <= r
    ok_d += v is not None and abs(v - w) < 1e-6
n_orig_by_r = k.groupby("radius").origin.nunique().to_dict()
summ = {}
for r, g in k.groupby("radius"):
    summ[str(r)] = {"n_origins": int(len(g)), "k_mean": float(g.k.mean()), "k_median": float(g.k.median()),
                    "k0_share": float((g.k == 0).mean()), "origin_in_set_share": float(g.origin_in_set.mean()),
                    "theory_improve_k_over_k1": float((g.k / (g.k + 1)).mean())}
res = {"n_cand": int(len(cand)), "n_walk_nodes": int(len(wn)), "n_walk_edges": int(W.number_of_edges()),
       "n_origins_by_radius": {str(a): int(b) for a, b in n_orig_by_r.items()},
       "ablation_rows": int(len(ab)), "ablation_eid_in_reach": int(ok_e), "ablation_walk_match": int(ok_d),
       "by_radius": summ}
k.to_csv(f"{OUT}/tokyo_kcount.csv", index=False)
json.dump(res, open(f"{OUT}/tokyo_kcount.json", "w"), indent=1)
print(json.dumps(res, indent=1))
