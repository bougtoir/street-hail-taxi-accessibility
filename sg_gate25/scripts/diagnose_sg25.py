#!/usr/bin/env python3
"""SG Gate 2.5 phase A (outcome-blind): reconstruct every Gate 2 attachment link and decompose the Gate 2 plausibility flag
into mechanisms. Links: origin (origin midpoint -> nearest walk node), entry (every decision-set link of attached origins,
500 m), selected (COMB relocations, 10 periods x 4 radii). NO TAXI-AVAILABILITY FILE IS OPENED HERE."""
import json, time, numpy as np, pandas as pd, shapely, geopandas as gpd
from common25 import *
t0 = time.time()
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O); cand_m = to_m(np.c_[cand.mx, cand.my])
G, X, ids, wm, ngrade, nmixed, nhw, Wund, X0, wedges = load_walk()
de = load_drive(); bar = load_barriers()
from scipy.spatial import cKDTree
wt = cKDTree(wm); o_att, o_wi = wt.query(cand_m[O])
ci = cand.merge(de.reset_index()[["u", "v", "key", "index"]], on=["u", "v", "key"], how="left")["index"].to_numpy()
assert not np.isnan(ci.astype(float)).any(); ci = ci.astype(int)
# cus: Gate 2 segment identity (segments-table useg, "min_max_0.0" for every edge) so that the Gate 2 classifier is reproduced as run
cgeom = de.geom_m.values[ci]; cgrade = de.grade.values[ci]; cnm = de.nm.values[ci]; cus = cand.useg.to_numpy(); cuv = cand[["u", "v"]].to_numpy()
de_uv = de[["u", "v"]].to_numpy(); de_us = de.useg.to_numpy(); de_nm = de.nm.to_numpy(); DIV = {"motorway", "motorway_link", "trunk", "trunk_link"}
de_div = de.hw.isin(DIV).to_numpy(); de_hw = de.hw.astype(str).to_numpy(); dtree = shapely.STRtree(de.geom_m.values)
wgeom = shapely.transform(np.array([d.get("geometry") or shapely.LineString([X0[u], X0[v]]) for u, v, d in wedges], dtype=object), lambda a: to_m(a))
wtree = shapely.STRtree(wgeom); cpt = shapely.points(cand_m)
c_on_walk = shapely.distance(cpt, wgeom[wtree.query_nearest(cpt, all_matches=False)[1]]) <= 2.0
poly = shapely.transform(gpd.read_file(f"{PROC}/study_polygon.geojson").geometry.iloc[0], lambda a: to_m(a))
btrees = {k: shapely.STRtree(v) for k, v in bar.items() if len(v)}

def adjacent(nodes, cands):
    pts = shapely.points(wm[nodes]); pi, ei = dtree.query_nearest(pts, all_matches=True); adj = np.zeros(len(nodes), bool)
    a_, b_ = cuv[cands[pi], 0], cuv[cands[pi], 1]; ok = de_us[ei] == cus[cands[pi]]
    ok |= (de_uv[ei, 0] == a_) | (de_uv[ei, 0] == b_) | (de_uv[ei, 1] == a_) | (de_uv[ei, 1] == b_)
    np.logical_or.at(adj, pi, ok); return adj

def features(cands, nodes, start=None, tag=""):
    """Gate 2 classifier (identical rules) + mechanism attributes for links start->node (start defaults to candidate midpoint)."""
    st = cand_m[cands] if start is None else start
    lines = shapely.linestrings(np.stack([st, wm[nodes]], 1)); L = shapely.length(lines); zero = L < 1e-9
    li, ei = dtree.query(lines, predicate="crosses"); other = de_us[ei] != cus[cands[li]]; li, ei = li[other], ei[other]
    n = len(cands); f = {}
    cnt = np.bincount(li, minlength=n); f["crosses_street"] = cnt > 0; f["n_street_crossings"] = cnt
    f["crosses_divided_highway"] = np.zeros(n, bool); f["crosses_divided_highway"][li[de_div[ei]]] = True
    sn = (de_nm[ei] != "") & (de_nm[ei] == cnm[cands[li]]); f["crosses_same_name_carriageway"] = np.zeros(n, bool); f["crosses_same_name_carriageway"][li[sn]] = True
    jn = (de_uv[ei, 0] == cuv[cands[li], 0]) | (de_uv[ei, 0] == cuv[cands[li], 1]) | (de_uv[ei, 1] == cuv[cands[li], 0]) | (de_uv[ei, 1] == cuv[cands[li], 1])
    f["crosses_junction_neighbour"] = np.zeros(n, bool); f["crosses_junction_neighbour"][li[jn]] = True
    sv = np.isin(de_hw[ei], ["service", "living_street"]); f["crosses_service_only"] = f["crosses_street"].copy()
    nsv = np.zeros(n, bool); nsv[li[~sv]] = True; f["crosses_service_only"] &= ~nsv
    f["leaves_study_area"] = ~shapely.covers(poly, lines) & ~zero
    f["nonadjacent_street"] = ~adjacent(nodes, cands) & ~zero
    f["implausible_g2"] = f["crosses_street"] | f["leaves_study_area"] | f["nonadjacent_street"]
    for k in ["water", "waterway", "rail", "barrier"]:
        b = np.zeros(n, bool)
        if k in btrees: b[np.unique(btrees[k].query(lines, predicate="intersects")[0])] = True
        f[f"crosses_{k}"] = b & ~zero
    bl = np.zeros(n)
    if "building" in btrees:
        a, e = btrees["building"].query(lines, predicate="intersects")
        if len(a): np.add.at(bl, a, shapely.length(shapely.intersection(lines[a], bar["building"][e])))
    f["building_overlap_m"] = bl; f["crosses_building"] = bl > 1.0
    ng, nm_ = ngrade[nodes], nmixed[nodes]; cg = cgrade[cands]
    f["cand_grade"] = cg; f["node_grade"] = ng; f["node_mixed_grade"] = nm_; f["node_highways"] = nhw[nodes]
    f["grade_mismatch"] = (cg != ng) & ~nm_
    f["grade_mismatch_sampling"] = (de.grade_sampling.values[ci][cands] != LEGACY["ngrade"][nodes]) & ~LEGACY["nmixed"][nodes]  # frozen audit-sample rule
    f["leg_m"] = L
    return pd.DataFrame(f).add_prefix(tag)

def proj_start(cands, nodes):
    """Nearest point on the candidate's own segment geometry to the attaching node."""
    pts = shapely.points(wm[nodes]); g = cgeom[cands]; p = shapely.line_interpolate_point(g, shapely.line_locate_point(g, pts))
    return shapely.get_coordinates(p)

def link_table(cands, nodes, kind):
    df = pd.DataFrame({"kind": kind, "cand": cands, "node": nodes, "useg": cand.useg.to_numpy()[cands], "highway": cand.highway1.to_numpy()[cands],
                       "name": cnm[cands], "seg_len_m": cand.length.to_numpy()[cands], "cand_on_walk_graph": c_on_walk[cands],
                       "access": de.access1.values[ci][cands], "cand_lon": cand.mx.to_numpy()[cands], "cand_lat": cand.my.to_numpy()[cands],
                       "node_lon": [X[ids[k]][0] for k in nodes], "node_lat": [X[ids[k]][1] for k in nodes]})
    df = pd.concat([df, features(cands, nodes)], axis=1)
    ps = proj_start(cands, nodes); dfp = features(cands, nodes, start=ps, tag="seg_")
    return pd.concat([df, dfp[["seg_leg_m", "seg_crosses_street", "seg_n_street_crossings", "seg_crosses_divided_highway", "seg_crosses_same_name_carriageway",
                               "seg_crosses_water", "seg_crosses_rail", "seg_crosses_barrier", "seg_crosses_building", "seg_nonadjacent_street"]]], axis=1)

out = {}
for T in TOLS:
    z = np.load(f"{PROC}/sel_t{T}.npz"); E, ND, J, att = z["E"], z["NODE"], z["J_stay"], z["attached"]
    ent = (E >= 0) & att[:, None]; ii, kk = np.nonzero(ent); lk, inv = np.unique(np.c_[E[ii, kk], ND[ii, kk]], axis=0, return_inverse=True)
    sc, sn_ = [], []
    for b in range(4):
        for a in range(10):
            j = J[a, b]; mv = (j >= 0) & (j != O); col = np.argmax(E == j[:, None], 1); sc.append(j[mv]); sn_.append(ND[np.arange(NO), col][mv])
    sc, sn_ = np.concatenate(sc), np.concatenate(sn_); sl, sinv = np.unique(np.c_[sc, sn_], axis=0, return_inverse=True)
    oa = np.where(att)[0]
    tabs = {"origin": link_table(O[oa], o_wi[oa], "origin"), "entry": link_table(lk[:, 0], lk[:, 1], "entry"), "selected": link_table(sl[:, 0], sl[:, 1], "selected")}
    tabs["origin"]["origin_i"] = oa; tabs["entry"]["mult"] = np.bincount(inv.ravel(), minlength=len(lk)); tabs["selected"]["mult"] = np.bincount(sinv.ravel(), minlength=len(sl))
    for k, v in tabs.items(): v.to_parquet(f"{PROC25}/links_{k}_t{T}.parquet")
    w = lambda d: d["mult"].to_numpy() if "mult" in d else np.ones(len(d))
    out[str(T)] = {k: {"n_links": int(len(v)), "n_weighted": float(w(v).sum()),
                       **{c: float(np.average(v[c].astype(float), weights=w(v))) for c in v.columns if v[c].dtype == bool}} for k, v in tabs.items()}
    print(T, json.dumps({k: {c: round(x, 4) for c, x in d.items() if c in ("implausible_g2", "crosses_street", "nonadjacent_street", "seg_crosses_street", "cand_on_walk_graph", "grade_mismatch", "crosses_water", "crosses_rail", "crosses_barrier", "crosses_building")} for k, d in out[str(T)].items()}), flush=True)
json.dump({"stage": "SG Gate 2.5 phase A diagnosis (outcome-blind)", "shares": out, "cand_on_walk_graph_share": float(c_on_walk.mean()),
           "seconds": round(time.time() - t0, 1)}, open(f"{PROC25}/diagnosis_sg25.json", "w"), indent=1)
print("DONE", round(time.time() - t0, 1))
