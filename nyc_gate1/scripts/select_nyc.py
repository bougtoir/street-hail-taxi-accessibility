#!/usr/bin/env python3
"""NYC Gate 1, stage B (outcome-blind): origins, walking reach sets, proxy-optimal candidates j*(r),
nearest-major-road heuristic, analytical search-space quantities, cross-specification transfer, and the
candidate choices under 500 global and 500 band-constrained score permutations. Mirrors
analysis/run_relocation.py, run_ablation.py and run_ceus_analyses.py. NO TLC FILE IS OPENED HERE.
Writes a SHA-256 manifest so that the selections can be shown to pre-date the outcome stage."""
import os, json, math, hashlib, datetime, numpy as np, pandas as pd
import osmnx as ox, networkx as nx
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, PROC = f"{ROOT}/data/raw/nyc_gate1", f"{ROOT}/data/processed/nyc_gate1"
SEED, N_ORIGINS, CUTOFF, SNAP = 42, 2000, 500, 25.0
NPERM = int(os.environ.get("NPERM", "500"))
# Walk-graph densification (m). Tokyo's literal eligibility rule (candidate midpoint within 25 m of a reachable
# walk node) leaves only ~22% of Manhattan hail-feasible segments ever eligible, because Manhattan block faces are
# long and the 2016 walk graph has nodes mainly at intersections. Inserting interpolated nodes every <=10 m along
# walk edges preserves network distances and restores the rule's meaning (a pedestrian can stand at the segment).
# DENSIFY=0 reproduces the literal rule (sensitivity, suffix _literal).
DENSIFY = float(os.environ.get("DENSIFY", "10"))
SUF = "" if DENSIFY > 0 else "_literal"
RADII = [100, 200, 300, 500]
PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
SPECS = {"ROAD": lambda p: "S_ROAD", "ATTR": lambda p: "S_ATTR",
         "PROXY": lambda p: f"A_A_{p}", "COMB": lambda p: f"A_C_{p}"}
TRANSFERS = [("ROAD", "ATTR"), ("ATTR", "ROAD"), ("ROAD", "PROXY"), ("ATTR", "PROXY"), ("PROXY", "ROAD"),
             ("PROXY", "ATTR"), ("ROAD", "COMB"), ("ATTR", "COMB"), ("PROXY", "COMB")]
LAT0 = math.radians(40.76)
def to_m(xy):
    xy = np.asarray(xy, float)
    return np.c_[xy[:, 0] * 111320 * math.cos(LAT0), xy[:, 1] * 110540]

seg = pd.read_parquet(f"{PROC}/segments_nyc.parquet")
cand = seg[seg.hail_ok].reset_index(drop=True)
cand_m = to_m(np.c_[cand.mx, cand.my]); edge_tree = cKDTree(cand_m)
W = ox.load_graphml(f"{RAW}/osm_walk_graph.graphml")
from shapely.geometry import LineString
Wu = nx.Graph(); X = {n: (d["x"], d["y"]) for n, d in W.nodes(data=True)}; nid = -1
for u, v, d in W.to_undirected().edges(data=True):
    L = float(d["length"]); n = int(math.ceil(L / DENSIFY)) if DENSIFY > 0 else 1
    if n <= 1:
        if not Wu.has_edge(u, v) or Wu[u][v]["length"] > L:
            Wu.add_edge(u, v, length=L)
        continue
    g = d.get("geometry") or LineString([X[u], X[v]])
    if g.coords[0] != X[u]:
        g = LineString(list(g.coords)[::-1])
    prev = u
    for t in range(1, n):
        q = g.interpolate(t / n, normalized=True); X[nid] = (q.x, q.y)
        Wu.add_edge(prev, nid, length=L / n); prev = nid; nid -= 1
    Wu.add_edge(prev, v, length=L / n)
wn_ids = np.array(list(Wu.nodes())); wn_m = to_m(np.array([X[n] for n in wn_ids]))
pos_of = {n: i for i, n in enumerate(wn_ids)}; wtree = cKDTree(wn_m)

rng = np.random.default_rng(SEED)
orig_idx = rng.choice(len(cand), size=N_ORIGINS, replace=False)

reach = []
for i, oi in enumerate(orig_idx):
    _, wi = wtree.query(cand_m[oi])
    L = nx.single_source_dijkstra_path_length(Wu, wn_ids[wi], cutoff=CUTOFF, weight="length")
    pts = wn_m[[pos_of[n] for n in L]]; dists = np.fromiter(L.values(), float)
    edist = {}
    for j, el in enumerate(edge_tree.query_ball_point(pts, r=SNAP)):
        for e in el:
            if e not in edist or dists[j] < edist[e]:
                edist[e] = dists[j]
    reach.append(edist)
json.dump([{str(k): v for k, v in r.items()} for r in reach], open(f"{PROC}/reach_nyc{SUF}.json", "w"))

# padded candidate arrays (sorted by walk distance so argmax ties resolve to the nearest candidate)
maxk = max(len(r) for r in reach)
E = np.full((N_ORIGINS, maxk), -1, np.int32); Dw = np.full((N_ORIGINS, maxk), np.inf)
for i, r in enumerate(reach):
    it = sorted(r.items(), key=lambda kv: (kv[1], kv[0]))
    E[i, :len(it)] = [k for k, _ in it]; Dw[i, :len(it)] = [v for _, v in it]
major = cand.w_road.to_numpy() >= 0.99
origin_in_set = np.array([oi in r for oi, r in zip(orig_idx, reach)])

def choose(scores, r):
    """argmax of scores over candidates within r (first = nearest on ties); -1 if none finite."""
    m = (E >= 0) & (Dw <= r)
    S = np.where(m, scores[np.clip(E, 0, None)], -np.inf); S = np.where(np.isfinite(S), S, -np.inf)
    b = S.argmax(1); ok = np.isfinite(S[np.arange(N_ORIGINS), b])
    return np.where(ok, E[np.arange(N_ORIGINS), b], -1), np.where(ok, Dw[np.arange(N_ORIGINS), b], np.nan)

rows = []
for r in RADII:
    m = (E >= 0) & (Dw <= r)
    n_set = m.sum(1)
    k_alt = n_set - np.array([(E[i][m[i]] == orig_idx[i]).any() for i in range(N_ORIGINS)])
    mm = m & major[np.clip(E, 0, None)]
    has_maj = mm.any(1); jm = np.where(mm, Dw, np.inf).argmin(1)
    e_nm = np.where(has_maj, E[np.arange(N_ORIGINS), jm], -1)
    d_nm = np.where(has_maj, Dw[np.arange(N_ORIGINS), jm], np.nan)
    for per in PERIODS:
        for spec, colf in SPECS.items():
            sc = cand[colf(per)].to_numpy()
            es, ds = choose(sc, r)
            a0 = sc[orig_idx]
            for i in range(N_ORIGINS):
                if es[i] < 0 or not np.isfinite(a0[i]):
                    continue
                rows.append({"origin": i, "origin_eid": int(orig_idx[i]), "radius": r, "period": per, "spec": spec,
                             "eid": int(es[i]), "walk_m": float(ds[i]), "G": float(sc[es[i]] - a0[i]),
                             "n_set": int(n_set[i]), "k": int(k_alt[i]), "origin_in_set": bool(origin_in_set[i]),
                             "eid_nm": int(e_nm[i]), "walk_nm": float(d_nm[i]),
                             "G_nm": float(sc[e_nm[i]] - a0[i]) if e_nm[i] >= 0 else np.nan,
                             "best_is_major": bool(major[es[i]]), "best_is_origin": bool(es[i] == orig_idx[i])})
sel = pd.DataFrame(rows)
sel.to_parquet(f"{PROC}/selections_nyc{SUF}.parquet")

# cross-specification transfer (internal proxy diagnostic only)
key = sel.set_index(["origin", "radius", "period", "spec"]).eid
tr = []
for (i, r, per), _ in sel.groupby(["origin", "radius", "period"]):
    for A, B in TRANSFERS:
        if (i, r, per, A) not in key.index:
            continue
        sb = cand[SPECS[B](per)].to_numpy()
        tr.append({"origin": i, "radius": r, "period": per, "selector": A, "evaluator": B,
                   "TG": float(sb[key[(i, r, per, A)]] - sb[orig_idx[i]])})
pd.DataFrame(tr).to_parquet(f"{PROC}/transfer_nyc{SUF}.parquet")

# permutation nulls on the primary selector (COMB); one index permutation per replicate applied to all periods
finite = np.isfinite(cand["A_C_weekday_08"].to_numpy()); fidx = np.where(finite)[0]
band = cand.band.to_numpy(); groups = [np.where(finite & (band == b))[0] for b in sorted(set(band))]
prng = np.random.default_rng(SEED)
out = {}
for kind in (["global", "band"] if NPERM else []):
    J = np.full((NPERM, len(PERIODS), len(RADII), N_ORIGINS), -1, np.int32)
    for p in range(NPERM):
        perm = np.arange(len(cand))
        if kind == "global":
            perm[fidx] = fidx[prng.permutation(len(fidx))]
        else:
            for g in groups:
                perm[g] = g[prng.permutation(len(g))]
        for a, per in enumerate(PERIODS):
            ps = cand[f"A_C_{per}"].to_numpy()[perm]
            for b, r in enumerate(RADII):
                J[p, a, b] = choose(ps, r)[0]
        if p % 100 == 0:
            print(kind, p, flush=True)
    np.save(f"{PROC}/perm_choice_{kind}{SUF}.npy", J); out[kind] = J.shape
np.save(f"{PROC}/origin_eid{SUF}.npy", orig_idx)

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
files = ["segments_nyc.parquet"] + [f"{b}{SUF}.{e}" for b, e in [("reach_nyc", "json"), ("selections_nyc", "parquet"),
         ("transfer_nyc", "parquet"), ("origin_eid", "npy")]] + ([f"perm_choice_{k}{SUF}.npy" for k in ["global", "band"]] if NPERM else [])
man = {"stage": "B selection (outcome-blind)", "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "seed": SEED, "n_origins": N_ORIGINS, "n_perm": NPERM, "radii": RADII, "periods": PERIODS,
       "walk_cutoff_m": CUTOFF, "walk_densify_m": DENSIFY, "n_walk_nodes": int(len(wn_ids)), "candidate_ever_eligible_share": float(np.mean(cKDTree(wn_m).query(cand_m)[0] <= SNAP)), "snap_m": SNAP, "n_candidates": int(len(cand)), "max_candidates_per_origin": int(maxk),
       "origin_in_own_set_share": float(origin_in_set.mean()),
       "sha256": {f: sha(f"{PROC}/{f}") for f in files}}
json.dump(man, open(f"{PROC}/selection_manifest{SUF}.json", "w"), indent=1)
print(json.dumps({k: v for k, v in man.items() if k != "sha256"}, indent=1))
