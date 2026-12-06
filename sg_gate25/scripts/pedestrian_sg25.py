#!/usr/bin/env python3
"""SG Gate 2.5 (outcome-blind): pedestrian route audit of every repaired selected (origin, destination) pair (T = 15 m, H),
and network-detour comparison with the Gate 2 representation. NO TAXI-AVAILABILITY FILE IS OPENED HERE."""
import json, numpy as np, pandas as pd, networkx as nx
from common25 import *
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True)
O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O); cand_m = to_m(np.c_[cand.mx, cand.my])
G, X, ids, wm, ngrade, nmixed, nhw, Wund, X0, wedges = load_walk()
z = np.load(f"{PROC25}/sel25_t15.npz"); E, D, ND, LG, J, att, on, ol, H = (z[k] for k in ("E", "D", "NODE", "LEG", "J_stay", "attached", "origin_node", "origin_leg_m", "H"))
ap = np.load(f"{PROC25}/access_pairs_t15.npz"); mode = dict(zip(zip(ap["C"].tolist(), ap["N"].tolist()), ap["MODE"].tolist()))
rows = []
for b, r in enumerate(RADII):
    for a in range(10):
        j = J[a, b]
        for i in np.where((j >= 0) & (j != O))[0]:
            k = int(np.argmax(E[i] == j[i])); rows.append((i, int(j[i]), r, PERIODS[a], int(ND[i, k]), float(LG[i, k]), float(D[i, k])))
P = pd.DataFrame(rows, columns=["origin_i", "cand", "radius", "period", "node", "cand_leg_m", "walk_m"])
U = P.groupby(["origin_i", "cand", "node", "cand_leg_m", "walk_m"]).agg(n_selections=("radius", "size"), min_radius=("radius", "min")).reset_index()
out = []
for i, g in U.groupby("origin_i"):
    dist, path = nx.single_source_dijkstra(G, ids[on[i]], cutoff=CUTOFF, weight="length")
    for _, r in g.iterrows():
        n = ids[int(r.node)]; ex = n in dist; pth = path.get(n, []); ed = [G[u][v] for u, v in zip(pth[:-1], pth[1:])]
        Lr = sum(e["length"] for e in ed); ped = sum(e["length"] for e in ed if set(str(e["hw"]).split("|")) & PED_WAYS)
        gr = [e["gr"] for e in ed]; gch = int(sum(1 for x, y in zip(gr[:-1], gr[1:]) if x != y))
        eu = float(np.linalg.norm(cand_m[O[i]] - cand_m[int(r.cand)]))
        out.append({"origin_i": int(i), "origin_useg": cand.useg[O[i]], "dest_cand": int(r.cand), "dest_useg": cand.useg[int(r.cand)], "dest_highway": cand.highway1[int(r.cand)],
                    "route_exists": bool(ex), "network_m": float(dist.get(n, np.nan)), "origin_leg_m": float(ol[i]), "dest_leg_m": float(r.cand_leg_m), "walk_m": float(r.walk_m),
                    "euclid_midpoint_m": eu, "detour_ratio": float(r.walk_m / eu) if eu > 0 else np.nan,
                    "share_pedestrian_ways": ped / Lr if Lr > 0 else np.nan, "share_carriageway_ways": 1 - ped / Lr if Lr > 0 else np.nan,
                    "steps_m": float(sum(e["length"] for e in ed if "steps" in str(e["hw"]))), "grade_changes": gch,
                    "uses_underground": "tunnel" in gr, "uses_bridge": "bridge" in gr,
                    "origin_access_mode": ["on-segment", "sidewalk"][mode[(int(O[i]), int(on[i]))]], "dest_access_mode": ["on-segment", "sidewalk"][mode[(int(r.cand), int(r.node))]],
                    "access_links_barrier_crossings": 0, "dest_hail_feasible_H": bool(H[int(r.cand)]), "n_selections": int(r.n_selections), "min_radius_m": int(r.min_radius)})
F = pd.DataFrame(out); F.to_csv(f"{ROOT}/sg_gate25/SG_GATE25_PEDESTRIAN_FEASIBILITY.csv", index=False)
assert abs(F.network_m + F.origin_leg_m + F.dest_leg_m - F.walk_m).max() < 1e-6 and F.route_exists.all() and F.dest_hail_feasible_H.all()
# network detour by radius: repaired (walk incl. legs) and Gate 2 (network to attachment node, legs not added)
g2 = np.load(f"{PROC}/sel_t15.npz"); q = lambda x: dict(mean=float(np.mean(x)), median=float(np.median(x)), p90=float(np.percentile(x, 90)), n=int(len(x))) if len(x) else None
det = {}
for rep, (JJ, DD) in {"repaired": (J, z["Dj_stay"]), "gate2": (g2["J_stay"], g2["Dj_stay"])}.items():
    det[rep] = {}
    for b, r in enumerate(RADII):
        m = (JJ[:, b] >= 0) & (JJ[:, b] != O[None]); ii = np.broadcast_to(np.arange(NO), m.shape)[m]; jj = JJ[:, b][m]; dd = DD[:, b][m]
        eu = np.linalg.norm(cand_m[O[ii]] - cand_m[jj], axis=1); ok = eu > 0
        det[rep][str(r)] = {"walk_m": q(dd), "euclid_m": q(eu), "detour_ratio": q(dd[ok] / eu[ok]), "walk_over_radius_mean": float(np.mean(dd) / r) if len(dd) else None}
json.dump({"pairs": int(len(F)), "route_exists_all": bool(F.route_exists.all()), "hail_feasible_all": bool(F.dest_hail_feasible_H.all()),
           "share_pedestrian_ways_mean": float(F.share_pedestrian_ways.mean()), "pairs_with_grade_change": int((F.grade_changes > 0).sum()),
           "pairs_with_steps": int((F.steps_m > 0).sum()), "dest_access_mode": F.dest_access_mode.value_counts().to_dict(),
           "origin_access_mode": F.drop_duplicates("origin_i").origin_access_mode.value_counts().to_dict(), "detour": det},
          open(f"{PROC25}/pedestrian_summary_sg25.json", "w"), indent=1)
print(len(F), json.dumps(det["repaired"]["100"]), json.dumps(det["gate2"]["100"]))
