#!/usr/bin/env python3
"""NYC Gate 1.5, stage B (outcome-blind). For each walk-graph representation (literal graph and densification
spacings 5/10/20/25/50 m) and for the frozen Gate 1 origins: candidate sets C_r(o), proxy-optimal choices of the
frozen COMB score with and without the explicit stay option J_r(o) = {o} U C_r(o), nearest-major-road choices,
500 global score permutations (stay-inclusive), and outcome-blind representation metrics.
NO TLC FILE IS OPENED HERE. Candidate rule otherwise identical to nyc_gate1/scripts/select_nyc.py."""
import os, json, math, time, hashlib, datetime, numpy as np, pandas as pd
import osmnx as ox, networkx as nx
from scipy.spatial import cKDTree
from shapely.geometry import LineString

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW, P1, PROC = f"{ROOT}/data/raw/nyc_gate1", f"{ROOT}/data/processed/nyc_gate1", f"{ROOT}/data/processed/nyc_gate15"
os.makedirs(PROC, exist_ok=True)
SEED, CUTOFF, SNAP, NPERM = 42, 500, 25.0, int(os.environ.get("NPERM", "500"))
SPACINGS = [0, 5, 10, 20, 25, 50]          # 0 = literal OSMnx walk graph (Tokyo rule)
RADII = [100, 200, 300, 500]
PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in [8, 13, 17, 21, 23]]
N_PATH_AUDIT = 100
LAT0 = math.radians(40.76)
to_m = lambda xy: np.c_[np.asarray(xy, float)[:, 0] * 111320 * math.cos(LAT0), np.asarray(xy, float)[:, 1] * 110540]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

m1 = json.load(open(f"{P1}/selection_manifest.json"))
for f in ("segments_nyc.parquet", "origin_eid.npy"):
    assert sha(f"{P1}/{f}") == m1["sha256"][f], f"Gate 1 frozen input changed: {f}"
seg = pd.read_parquet(f"{P1}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True)
O = np.load(f"{P1}/origin_eid.npy"); NO = len(O)
cand_m = to_m(np.c_[cand.mx, cand.my]); edge_tree = cKDTree(cand_m)
major = cand.w_road.to_numpy() >= 0.99
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS])          # frozen COMB, (10, n_cand)
W0 = ox.load_graphml(f"{RAW}/osm_walk_graph.graphml"); Wund = W0.to_undirected()
X0 = {n: (d["x"], d["y"]) for n, d in W0.nodes(data=True)}
audit_nodes = np.random.default_rng(SEED).choice(np.array(list(X0)), N_PATH_AUDIT, replace=False)

def build(spacing):
    """Undirected walk graph; spacing > 0 inserts nodes every <= spacing m along each edge geometry (lengths split
    equally, so path lengths between original nodes are unchanged)."""
    G = nx.Graph(); X = dict(X0); nid = -1
    for u, v, d in Wund.edges(data=True):
        L = float(d["length"]); n = int(math.ceil(L / spacing)) if spacing > 0 else 1
        if n <= 1:
            if not G.has_edge(u, v) or G[u][v]["length"] > L: G.add_edge(u, v, length=L)
            continue
        g = d.get("geometry") or LineString([X0[u], X0[v]])
        if g.coords[0] != X0[u]: g = LineString(list(g.coords)[::-1])
        prev = u
        for t in range(1, n):
            q = g.interpolate(t / n, normalized=True); X[nid] = (q.x, q.y)
            G.add_edge(prev, nid, length=L / n); prev = nid; nid -= 1
        G.add_edge(prev, v, length=L / n)
    return G, X

def choose(scores, E, D, r):
    """argmax over candidates with walk distance <= r; E sorted by distance so ties go to the nearest; -1 if none."""
    m = (E >= 0) & (D <= r); S = np.where(m, scores[np.clip(E, 0, None)], -np.inf); S = np.where(np.isfinite(S), S, -np.inf)
    b = S.argmax(1); ix = np.arange(len(E)); ok = np.isfinite(S[ix, b])
    return np.where(ok, E[ix, b], -1), np.where(ok, D[ix, b], np.nan)

def nearest_major(E, D, r):
    mm = (E >= 0) & (D <= r) & major[np.clip(E, 0, None)]; has = mm.any(1); j = np.where(mm, D, np.inf).argmin(1); ix = np.arange(len(E))
    return np.where(has, E[ix, j], -1), np.where(has, D[ix, j], np.nan)

rep, ref_paths, files = {}, None, []
for s in SPACINGS:
    t0 = time.time(); G, X = build(s)
    ids = np.array(list(G.nodes())); wm = to_m(np.array([X[n] for n in ids])); pos = {n: i for i, n in enumerate(ids)}; wt = cKDTree(wm)
    o_att, o_wi = wt.query(cand_m[O])
    reach = []
    for i in range(NO):
        L = nx.single_source_dijkstra_path_length(G, ids[o_wi[i]], cutoff=CUTOFF, weight="length")
        pts = wm[[pos[n] for n in L]]; dists = np.fromiter(L.values(), float); ed = {}
        for j, el in enumerate(edge_tree.query_ball_point(pts, r=SNAP)):
            for e in el:
                if e not in ed or dists[j] < ed[e]: ed[e] = dists[j]
        reach.append(ed)
    maxk = max(len(r) for r in reach) + 1
    E = np.full((NO, maxk), -1, np.int32); D = np.full((NO, maxk), np.inf)
    for i, r in enumerate(reach):
        it = sorted(r.items(), key=lambda kv: (kv[1], kv[0])); E[i, :len(it)] = [k for k, _ in it]; D[i, :len(it)] = [v for _, v in it]
    # stay-inclusive set: origin prepended at distance 0 (first on ties => stay preferred when nothing scores higher)
    Es = np.concatenate([O[:, None].astype(np.int32), E[:, :-1]], 1); Ds = np.concatenate([np.zeros((NO, 1)), D[:, :-1]], 1)
    out = {"E": E, "D": D}
    for tag, (EE, DD) in {"nostay": (E, D), "stay": (Es, Ds)}.items():
        J = np.full((10, 4, NO), -1, np.int32); Dj = np.full((10, 4, NO), np.nan); NM = np.full((4, NO), -1, np.int32); Dn = np.full((4, NO), np.nan)
        for b, r in enumerate(RADII):
            NM[b], Dn[b] = nearest_major(EE, DD, r)
            for a in range(10): J[a, b], Dj[a, b] = choose(SC[a], EE, DD, r)
        out.update({f"J_{tag}": J, f"Dj_{tag}": Dj, f"NM_{tag}": NM, f"Dnm_{tag}": Dn})
    inC = np.zeros((4, NO), bool); kC = np.zeros((4, NO), np.int32)
    for b, r in enumerate(RADII):
        m = (E >= 0) & (D <= r); inC[b] = ((E == O[:, None]) & m).any(1); kC[b] = m.sum(1) - inC[b]
    out.update({"origin_in_C": inC, "k_alt": kC, "origin_attach_m": o_att})
    if NPERM:
        prng = np.random.default_rng(SEED); fidx = np.where(np.isfinite(SC[0]))[0]
        JP = np.full((NPERM, 10, 4, NO), -1, np.int16)
        for p in range(NPERM):
            perm = np.arange(len(cand)); perm[fidx] = fidx[prng.permutation(len(fidx))]
            for a in range(10):
                ps = SC[a][perm]
                for b, r in enumerate(RADII): JP[p, a, b] = choose(ps, Es, Ds, r)[0]
        np.save(f"{PROC}/perm_stay_s{s}.npy", JP); files.append(f"perm_stay_s{s}.npy")
    np.savez_compressed(f"{PROC}/sel_s{s}.npz", **out); files.append(f"sel_s{s}.npz")
    # path-length preservation between original nodes (audit sample)
    paths = {}
    for n in audit_nodes:
        L = nx.single_source_dijkstra_path_length(G, n, cutoff=CUTOFF, weight="length"); paths[n] = {k: v for k, v in L.items() if k in X0}
    if ref_paths is None: ref_paths = paths
    diffs = [abs(paths[n][k] - ref_paths[n][k]) for n in audit_nodes for k in ref_paths[n] if k in paths[n]]
    lost = sum(len(set(ref_paths[n]) ^ set(paths[n])) for n in audit_nodes)
    rep[str(s)] = {"n_walk_nodes": int(len(ids)), "candidate_ever_eligible_share": float(np.mean(wt.query(cand_m)[0] <= SNAP)),
                   "origin_attach_m_mean": float(o_att.mean()), "origin_attach_m_p90": float(np.percentile(o_att, 90)),
                   "origin_representable_share": float(np.mean(o_att <= SNAP)),
                   "path_audit_max_abs_diff_m_vs_literal": float(max(diffs)), "path_audit_reachability_symdiff_vs_literal": int(lost),
                   "path_audit_pairs": int(len(diffs)), "max_candidates": int(maxk - 1), "seconds": round(time.time() - t0, 1)}
    print(s, rep[str(s)], flush=True)
    del G, X, reach
man = {"stage": "Gate 1.5 B selection (outcome-blind)", "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "seed": SEED, "n_perm": NPERM, "spacings": SPACINGS, "radii": RADII, "periods": PERIODS, "snap_m": SNAP, "walk_cutoff_m": CUTOFF,
       "gate1_inputs_sha256": {f: m1["sha256"][f] for f in ("segments_nyc.parquet", "origin_eid.npy")},
       "representation": rep, "sha256": {f: sha(f"{PROC}/{f}") for f in files}}
json.dump(man, open(f"{PROC}/selection_manifest_gate15.json", "w"), indent=1)
print("DONE")
