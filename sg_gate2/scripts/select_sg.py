#!/usr/bin/env python3
"""SG Gate 2, stage B (outcome-blind; same code path as nyc_gate16/scripts/select_gate16.py).
Origins: 2,000 hail-feasible SG segments, uniform without replacement, default_rng(42) (Gate 1 rule).
Representation: walk graph densified every <= 10 m, stay-inclusive J_r(o) = {o} U C_r(o), frozen COMB (A_C) scores,
radii 100/200/300/500 m, 500 m Dijkstra cutoff, 500 global + 500 within-subzone score permutations.
Varied: the Euclidean tolerance T (local metric frame) that links objects to the pedestrian network:
  origin midpoint    -> nearest walk node        (origin attached iff distance <= T; unattached origins are excluded, not resampled)
  candidate midpoint -> any reachable walk node  (candidate in C_r(o) iff a node within T is reachable within r;
                                                  walk distance = min network distance over such nodes; Euclidean leg not added)
Primary T = 15 m (NYC Gate 1.6), 10/25 m sensitivity. NO TAXI-AVAILABILITY FILE IS OPENED HERE."""
import os, json, time, hashlib, datetime, itertools, numpy as np, pandas as pd
import osmnx as ox, networkx as nx, shapely, geopandas as gpd
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from common_sg import *
os.makedirs(PROC, exist_ok=True)
NPERM = int(os.environ.get("NPERM", "500"))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
O = np.random.default_rng(SEED).choice(nc, size=N_ORIGINS, replace=False); NO = len(O); np.save(f"{PROC}/origin_eid.npy", O)
cand_m = to_m(np.c_[cand.mx, cand.my]); edge_tree = cKDTree(cand_m)
major = cand.w_road.to_numpy() >= 0.99
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS])
W0 = ox.load_graphml(f"{RAW}/osm_walk_graph.graphml"); Wund = W0.to_undirected()
X0 = {n: (d["x"], d["y"]) for n, d in W0.nodes(data=True)}

def build(spacing):
    """Identical to nyc_gate15/scripts/select_gate15.py::build."""
    G = nx.Graph(); X = dict(X0); nid = -1
    for u, v, d in Wund.edges(data=True):
        L = float(d["length"]); n = int(np.ceil(L / spacing)) if spacing > 0 else 1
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
    m = (E >= 0) & (D <= r); S = np.where(m, scores[np.clip(E, 0, None)], -np.inf); S = np.where(np.isfinite(S), S, -np.inf)
    b = S.argmax(1); ix = np.arange(len(E)); ok = np.isfinite(S[ix, b])
    return np.where(ok, E[ix, b], -1), np.where(ok, D[ix, b], np.nan)

def nearest_major(E, D, r):
    mm = (E >= 0) & (D <= r) & major[np.clip(E, 0, None)]; has = mm.any(1); j = np.where(mm, D, np.inf).argmin(1); ix = np.arange(len(E))
    return np.where(has, E[ix, j], -1), np.where(has, D[ix, j], np.nan)

t0 = time.time(); G, X = build(SPACING)
ids = np.array(list(G.nodes())); wm = to_m(np.array([X[n] for n in ids])); pos = {n: i for i, n in enumerate(ids)}; wt = cKDTree(wm)
o_att, o_wi = wt.query(cand_m[O]); c_near = wt.query(cand_m)[0]; TMAX = max(TOLS)
reach = {T: [] for T in TOLS}
for i in range(NO):
    L = nx.single_source_dijkstra_path_length(G, ids[o_wi[i]], cutoff=CUTOFF, weight="length")
    ni = np.fromiter((pos[n] for n in L), np.int64, len(L)); dv = np.fromiter(L.values(), float, len(L))
    lists = edge_tree.query_ball_point(wm[ni], r=TMAX); lens = np.fromiter(map(len, lists), np.int64, len(lists))
    ce = np.fromiter(itertools.chain.from_iterable(lists), np.int64, int(lens.sum())); rp = np.repeat(np.arange(len(ni)), lens)
    eu = np.linalg.norm(wm[ni[rp]] - cand_m[ce], axis=1)
    for T in TOLS:
        m = eu <= T; sq = np.nonzero(m)[0]; c, d, nd, lg = ce[m], dv[rp[m]], ni[rp[m]], eu[m]
        o = np.lexsort((sq, d, c)); c, d, nd, lg = c[o], d[o], nd[o], lg[o]
        f = np.r_[True, c[1:] != c[:-1]] if len(c) else np.zeros(0, bool); c, d, nd, lg = c[f], d[f], nd[f], lg[f]
        o = np.lexsort((c, d)); reach[T].append((c[o], d[o], nd[o], lg[o]))
print("reach built", round(time.time() - t0, 1), flush=True)

# geometry for the plausibility audit (local metric frame)
Gd = ox.load_graphml(f"{RAW}/osm_drive_graph.graphml"); de = ox.graph_to_gdfs(Gd, nodes=False).reset_index()
tm = lambda g: shapely.transform(g, lambda a: to_m(a))
nm_ = lambda x: "|".join(sorted(map(str, x))) if isinstance(x, list) else (str(x) if isinstance(x, str) else "")
hw_ = lambda x: x[0] if isinstance(x, list) else x
de["geom_m"] = tm(de.geometry.values); de["nm"] = de["name"].map(nm_); de["hw"] = de["highway"].map(hw_)
de["useg"] = [f"{min(u, v)}_{max(u, v)}_{float(k)}" for u, v, k in zip(de.u, de.v, de.key)]
DIV = {"motorway", "motorway_link", "trunk", "trunk_link"}
dtree = shapely.STRtree(de.geom_m.values)
cand_nm = cand.merge(de[["u", "v", "key", "nm"]], on=["u", "v", "key"], how="left")["nm"].fillna("").to_numpy()
cand_us = cand.useg.to_numpy(); cand_uv = cand[["u", "v"]].to_numpy()
de_uv = de[["u", "v"]].to_numpy(); de_us = de.useg.to_numpy(); de_nm = de.nm.to_numpy(); de_div = de.hw.isin(DIV).to_numpy()
wedges = [d.get("geometry") or LineString([X0[u], X0[v]]) for u, v, d in Wund.edges(data=True)]
wtree = shapely.STRtree(tm(np.array(wedges, dtype=object)))
cand_pt = shapely.points(cand_m); c_walkedge_d = shapely.distance(cand_pt, np.array(wtree.geometries)[wtree.query_nearest(cand_pt, all_matches=False)[1]])
poly = tm(gpd.read_file(f"{PROC}/study_polygon.geojson").geometry.iloc[0])
node_near = {}
def nearest_useg_adjacent(nodes, cands):
    """True where the attaching walk node's nearest drive edge(s) include the candidate or an edge sharing one of its endpoints."""
    pts = shapely.points(wm[nodes]); pi, ei = dtree.query_nearest(pts, all_matches=True)
    adj = np.zeros(len(nodes), bool); cu, cv = cand_uv[cands, 0], cand_uv[cands, 1]
    ok = (de_us[ei] == cand_us[cands[pi]])
    eu_, ev_ = de_uv[ei, 0], de_uv[ei, 1]; a_, b_ = cu[pi], cv[pi]
    ok |= (eu_ == a_) | (eu_ == b_) | (ev_ == a_) | (ev_ == b_)
    np.logical_or.at(adj, pi, ok); return adj
def plaus(cands, nodes):
    lines = shapely.linestrings(np.stack([cand_m[cands], wm[nodes]], 1))
    zero = shapely.length(lines) < 1e-9
    li, ei = dtree.query(lines, predicate="crosses")
    other = de_us[ei] != cand_us[cands[li]]; li, ei = li[other], ei[other]
    cross = np.zeros(len(cands), bool); cross[li] = True
    div = np.zeros(len(cands), bool); div[li[de_div[ei]]] = True
    same = np.zeros(len(cands), bool); sn = (de_nm[ei] != "") & (de_nm[ei] == cand_nm[cands[li]]); same[li[sn]] = True
    leaves = ~shapely.covers(poly, lines) & ~zero
    nonadj = ~nearest_useg_adjacent(nodes, cands) & ~zero
    return {"crosses_street": cross, "crosses_divided_highway": div, "crosses_same_name_carriageway": same, "leaves_study_area": leaves,
            "nonadjacent_street": nonadj, "implausible": cross | leaves | nonadj}

rep, files, worst = {}, [], {}
for T in TOLS:
    t1 = time.time(); R = reach[T]; att = o_att <= T
    maxk = max(len(r[0]) for r in R) + 1
    E = np.full((NO, maxk), -1, np.int32); D = np.full((NO, maxk), np.inf); ND = np.full((NO, maxk), -1, np.int64); LG = np.full((NO, maxk), np.nan)
    for i, (c, d, nd, lg) in enumerate(R): E[i, :len(c)], D[i, :len(c)], ND[i, :len(c)], LG[i, :len(c)] = c, d, nd, lg
    Es = np.concatenate([O[:, None].astype(np.int32), E[:, :-1]], 1); Ds = np.concatenate([np.zeros((NO, 1)), D[:, :-1]], 1)
    J = np.full((10, 4, NO), -1, np.int32); Dj = np.full((10, 4, NO), np.nan); NM = np.full((4, NO), -1, np.int32); Dn = np.full((4, NO), np.nan)
    for b, r in enumerate(RADII):
        NM[b], Dn[b] = nearest_major(Es, Ds, r)
        for a in range(10): J[a, b], Dj[a, b] = choose(SC[a], Es, Ds, r)
    J[:, :, ~att] = -1; Dj[:, :, ~att] = np.nan; NM[:, ~att] = -1; Dn[:, ~att] = np.nan
    inC = np.zeros((4, NO), bool); kC = np.zeros((4, NO), np.int32)
    for b, r in enumerate(RADII):
        m = (E >= 0) & (D <= r); inC[b] = ((E == O[:, None]) & m).any(1); kC[b] = m.sum(1) - inC[b]
    out = {"E": E, "D": D, "NODE": ND, "LEG": LG, "J_stay": J, "Dj_stay": Dj, "NM_stay": NM, "Dnm_stay": Dn,
           "origin_in_C": inC, "k_alt": kC, "attached": att, "origin_attach_m": o_att}
    if NPERM:
        prng = np.random.default_rng(SEED); fidx = np.where(np.isfinite(SC[0]))[0]
        JP = np.full((NPERM, 10, 4, NO), -1, np.int16)
        for p in range(NPERM):
            perm = np.arange(nc); perm[fidx] = fidx[prng.permutation(len(fidx))]
            for a in range(10):
                ps = SC[a][perm]
                for b, r in enumerate(RADII): JP[p, a, b] = choose(ps, Es, Ds, r)[0]
        JP[:, :, :, ~att] = -1
        np.save(f"{PROC}/perm_t{T}.npy", JP); files.append(f"perm_t{T}.npy")
        band = cand.band.to_numpy(); groups = [g[np.isfinite(SC[0][g])] for g in (np.where(band == k)[0] for k in np.unique(band))]
        JZ = np.full((NPERM, 10, 4, NO), -1, np.int16)
        for p in range(NPERM):
            perm = np.arange(nc)
            for g in groups: perm[g] = g[prng.permutation(len(g))]
            for a in range(10):
                ps = SC[a][perm]
                for b, r in enumerate(RADII): JZ[p, a, b] = choose(ps, Es, Ds, r)[0]
        JZ[:, :, :, ~att] = -1
        np.save(f"{PROC}/permzone_t{T}.npy", JZ); files.append(f"permzone_t{T}.npy")
    np.savez_compressed(f"{PROC}/sel_t{T}.npz", **out); files.append(f"sel_t{T}.npz")
    # plausibility over every decision-set link of attached origins (500 m) and over selected relocations
    ent = (E >= 0) & att[:, None]; ii, kk = np.nonzero(ent)
    lk = np.unique(np.c_[E[ii, kk], ND[ii, kk]], axis=0); P = plaus(lk[:, 0], lk[:, 1])
    key = lambda c, n: c.astype(np.int64) * len(ids) + n
    order = np.argsort(key(lk[:, 0], lk[:, 1])); kidx = lambda c, n: order[np.searchsorted(key(lk[:, 0], lk[:, 1])[order], key(c, n))]
    ent_idx = kidx(E[ii, kk], ND[ii, kk])
    sel_c, sel_n = [], []
    for b in range(4):
        for a in range(10):
            j = J[a, b]; mv = (j >= 0) & (j != O)
            col = np.argmax(E == j[:, None], 1); sel_c.append(j[mv]); sel_n.append(ND[np.arange(NO), col][mv])
    sel_c, sel_n = np.concatenate(sel_c), np.concatenate(sel_n); sel_idx = kidx(sel_c, sel_n)
    q = lambda x: {k: float(np.percentile(x, p)) for k, p in (("median", 50), ("p90", 90), ("p95", 95), ("max", 100))} if len(x) else None
    rep[str(T)] = {
        "n_origins": int(NO), "attached_origins": int(att.sum()), "unattached_origins": int((~att).sum()), "origin_attach_rate": float(att.mean()),
        "origin_attach_m": q(o_att[att]), "n_candidates": int(nc), "candidate_ever_eligible": int((c_near <= T).sum()),
        "candidate_ever_eligible_share": float((c_near <= T).mean()), "candidates_in_any_decision_set": int(len(np.unique(E[ent]))),
        "useg_represented": int(cand.useg[c_near <= T].nunique()), "useg_total": int(cand.useg.nunique()),
        "candidate_nearest_node_m": q(c_near[c_near <= T]), "decision_link_leg_m": q(LG[ent]), "selected_link_leg_m": None,
        "n_decision_entries": int(ent.sum()), "n_distinct_links": int(len(lk)), "max_candidates": int(maxk - 1),
        "plausibility_entry_share": {k: float(v[ent_idx].mean()) for k, v in P.items()},
        "plausibility_selected_share": {k: float(v[sel_idx].mean()) for k, v in P.items()}, "n_selected_relocations": int(len(sel_idx)),
        "candidate_not_on_walk_edge_share_2m": float((c_walkedge_d[c_near <= T] > 2.0).mean()),
        "k_alt_mean": {str(r): float(kC[b][att].mean()) for b, r in enumerate(RADII)},
        "seconds": round(time.time() - t1, 1)}
    sl = np.unique(np.c_[sel_c, sel_n], axis=0); sp = plaus(sl[:, 0], sl[:, 1]); legs = np.linalg.norm(cand_m[sl[:, 0]] - wm[sl[:, 1]], axis=1)
    rep[str(T)]["selected_link_leg_m"] = q(legs)
    bad = np.where(sp["implausible"])[0]; top = bad[np.argsort(-legs[bad])][:8]
    worst[str(T)] = [{"cand": int(sl[t, 0]), "useg": str(cand_us[sl[t, 0]]), "highway": str(cand.highway1[sl[t, 0]]), "name": str(cand_nm[sl[t, 0]]),
                      "cand_lonlat": [float(cand.mx[sl[t, 0]]), float(cand.my[sl[t, 0]])], "node_lonlat": [float(X[ids[sl[t, 1]]][0]), float(X[ids[sl[t, 1]]][1])],
                      "leg_m": float(legs[t]), **{k: bool(v[t]) for k, v in sp.items()}} for t in top]
    print(T, json.dumps({k: rep[str(T)][k] for k in ("origin_attach_rate", "candidate_ever_eligible_share", "plausibility_entry_share", "plausibility_selected_share", "seconds")}), flush=True)
man = {"stage": "SG Gate 2 B selection (outcome-blind)", "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
       "seed": SEED, "n_perm": NPERM, "tolerances_m": TOLS, "primary_tol_m": PRIMARY_TOL, "n_origins": int(NO), "n_candidates": int(nc), "spacing_m": SPACING, "radii": RADII, "periods": PERIODS,
       "walk_cutoff_m": CUTOFF, "inputs_sha256": {f: sha(f"{PROC}/{f}") for f in ("segments_sg.parquet", "origin_eid.npy", "study_polygon.geojson")},
       "representation": rep, "worst_implausible_selected_links": worst, "sha256": {f: sha(f"{PROC}/{f}") for f in files}}
json.dump(man, open(f"{PROC}/selection_manifest_sg.json", "w"), indent=1)
print("DONE", round(time.time() - t0, 1))
