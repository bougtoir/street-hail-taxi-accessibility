#!/usr/bin/env python3
"""SG Gate 2.5 phase C (outcome-blind): repaired candidate sets and selections.
Frozen: proxy scores (A_C, S_ROAD), origin sample (origin_eid.npy, default_rng(42)), candidate universe (hail_ok segments), radii,
500 m walk cutoff, permutation seeds/counts. Changed (geometry only): barrier-aware access rule common25.access_pairs, origin access
node = rule-valid access node of the origin segment with the smallest access cost from its midpoint, walking cost = origin access cost + network + candidate access cost
(access cost = kerb leg + distance along the segment between the node's projection and the segment midpoint),
hail-feasible destination set H (hail_ok & not tunnel=yes & access not no/private & not on an LTA named no-pickup road).
NO TAXI-AVAILABILITY FILE IS OPENED HERE."""
import json, time, hashlib, datetime, numpy as np, pandas as pd, networkx as nx, shapely
from common25 import *
t0 = time.time(); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest(); NPERM = int(os.environ.get("NPERM", "500"))
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O); assert (O == np.random.default_rng(SEED).choice(nc, size=N_ORIGINS, replace=False)).all()
cand_m = to_m(np.c_[cand.mx, cand.my]); SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); major = cand.w_road.to_numpy() >= 0.99
G, X, ids, wm, ngrade, nmixed, nhw, Wund, X0, wedges = load_walk(); de = load_drive(); bar = load_barriers(); NN = len(ids)
POS = {n: j for j, n in enumerate(ids)}
ci = cand.merge(de.reset_index()[["u", "v", "key", "index"]], on=["u", "v", "key"], how="left")["index"].to_numpy().astype(int)
cgeom, cgrade, cus = de.geom_m.values[ci], de.grade.values[ci], de.useg.values[ci]  # undirected drive-edge key (u, v, key); independent of the segments table ID format
acc = de.access1.values[ci]; acc_bad = np.array([any(x in {"no", "private"} for x in str(a).split("|")) for a in acc])
restricted = cand.name1.map(norm_name).isin({norm_name(n) for n in CBD_NO_PICKUP}).to_numpy()
H0 = (cgrade != "tunnel") & ~acc_bad; H = H0 & ~restricted
print("H", int(H.sum()), "H0", int(H0.sum()), "of", nc, "tunnel", int((cgrade == "tunnel").sum()), "access", int(acc_bad.sum()), "cbd", int(restricted.sum()), flush=True)

def choose(scores, E, D, r):
    m = (E >= 0) & (D <= r); S = np.where(m, scores[np.clip(E, 0, None)], -np.inf); S = np.where(np.isfinite(S), S, -np.inf)
    b = S.argmax(1); ix = np.arange(len(E)); ok = np.isfinite(S[ix, b]); return np.where(ok, E[ix, b], -1), np.where(ok, D[ix, b], np.nan)
def nearest_major(E, D, r):
    mm = (E >= 0) & (D <= r) & major[np.clip(E, 0, None)]; has = mm.any(1); j = np.where(mm, D, np.inf).argmin(1); ix = np.arange(len(E))
    return np.where(has, E[ix, j], -1), np.where(has, D[ix, j], np.nan)

manifest, files = {}, []
for hname, HM in (("H", H), ("H0", H0)):
  for T in (TOLS if hname == "H" else [PRIMARY_TOL]):
    t1 = time.time(); C, N, LEG0, MODE, ALONG = access_pairs(cgeom, cgrade, cus, wm, ngrade, nmixed, de, bar, T, cand_m)
    LG = LEG0 + ALONG   # access cost: kerb leg + walk along the segment to its midpoint (where the outcome is measured)
    np.savez_compressed(f"{PROC25}/access_pairs_t{T}.npz", C=C, N=N, LEG=LEG0, ALONG=ALONG, LG=LG, MODE=MODE) if hname == "H" else None
    o_ = np.argsort(N, kind="stable"); Ns, Cs, Ls = N[o_], C[o_], LG[o_]; st = np.searchsorted(Ns, np.arange(NN)); en = np.searchsorted(Ns, np.arange(NN), "right")
    # origin access node: valid access node of the origin segment with the smallest access cost from its midpoint (ties: lowest node index)
    on, ol, att = np.full(NO, -1), np.full(NO, np.nan), np.zeros(NO, bool)
    byc = pd.DataFrame({"c": C, "n": N, "l": LG}).groupby("c")
    for i, o in enumerate(O):
        if o not in byc.groups or not HM[o]: continue
        g = byc.get_group(o); k = np.lexsort((g.n.to_numpy(), g.l.to_numpy()))[0]
        on[i], ol[i], att[i] = g.n.iloc[k], g.l.iloc[k], True
    R, cache = [], {}
    for i in range(NO):
        if not att[i]: R.append((np.zeros(0, np.int64), np.zeros(0), np.zeros(0, np.int64), np.zeros(0))); continue
        if on[i] not in cache:
            L = nx.single_source_dijkstra_path_length(G, ids[on[i]], cutoff=CUTOFF, weight="length")
            cache[on[i]] = (np.fromiter((POS[n] for n in L), np.int64, len(L)), np.fromiter(L.values(), float, len(L)))
        ni, dv = cache[on[i]]; cnt = en[ni] - st[ni]; rp = np.repeat(np.arange(len(ni)), cnt)
        ix = np.repeat(st[ni] - np.r_[0, np.cumsum(cnt)[:-1]], cnt) + np.arange(cnt.sum())
        c, d, nd, lg = Cs[ix], ol[i] + dv[rp] + Ls[ix], ni[rp], Ls[ix]
        keep = HM[c] & (c != O[i]) & (d <= CUTOFF); c, d, nd, lg = c[keep], d[keep], nd[keep], lg[keep]
        o2 = np.lexsort((nd, d, c)); c, d, nd, lg = c[o2], d[o2], nd[o2], lg[o2]
        f = np.r_[True, c[1:] != c[:-1]] if len(c) else np.zeros(0, bool); c, d, nd, lg = c[f], d[f], nd[f], lg[f]
        o3 = np.lexsort((c, d)); R.append((c[o3], d[o3], nd[o3], lg[o3]))
    maxk = max(len(r[0]) for r in R) + 1
    E = np.full((NO, maxk), -1, np.int32); D = np.full((NO, maxk), np.inf); ND = np.full((NO, maxk), -1, np.int64); LGm = np.full((NO, maxk), np.nan)
    for i, (c, d, nd, lg) in enumerate(R): E[i, 1:len(c) + 1], D[i, 1:len(c) + 1], ND[i, 1:len(c) + 1], LGm[i, 1:len(c) + 1] = c, d, nd, lg
    E[:, 0] = np.where(att, O, -1); D[:, 0] = np.where(att, 0.0, np.inf); ND[:, 0] = on; LGm[:, 0] = ol   # column 0 = explicit stay option
    J = np.full((10, 4, NO), -1, np.int32); Dj = np.full((10, 4, NO), np.nan); NM = np.full((4, NO), -1, np.int32); Dn = np.full((4, NO), np.nan)
    for b, r in enumerate(RADII):
        NM[b], Dn[b] = nearest_major(E, D, r)
        for a in range(10): J[a, b], Dj[a, b] = choose(SC[a], E, D, r)
    kC = np.stack([((E[:, 1:] >= 0) & (D[:, 1:] <= r)).sum(1) for r in RADII])
    tag = f"t{T}" if hname == "H" else f"t{T}_H0"
    out = {"E": E, "D": D, "NODE": ND, "LEG": LGm, "J_stay": J, "Dj_stay": Dj, "NM_stay": NM, "Dnm_stay": Dn, "k_alt": kC, "attached": att,
           "origin_node": on, "origin_leg_m": ol, "H": HM}
    if NPERM and hname == "H":
        prng = np.random.default_rng(SEED); fidx = np.where(np.isfinite(SC[0]))[0]; JP = np.full((NPERM, 10, 4, NO), -1, np.int16)
        for p in range(NPERM):
            perm = np.arange(nc); perm[fidx] = fidx[prng.permutation(len(fidx))]
            for a in range(10):
                for b, r in enumerate(RADII): JP[p, a, b] = choose(SC[a][perm], E, D, r)[0]
        np.save(f"{PROC25}/perm_{tag}.npy", JP); files.append(f"perm_{tag}.npy")
        band = cand.band.to_numpy(); groups = [g[np.isfinite(SC[0][g])] for g in (np.where(band == k)[0] for k in np.unique(band))]
        JZ = np.full((NPERM, 10, 4, NO), -1, np.int16)
        for p in range(NPERM):
            perm = np.arange(nc)
            for g in groups: perm[g] = g[prng.permutation(len(g))]
            for a in range(10):
                for b, r in enumerate(RADII): JZ[p, a, b] = choose(SC[a][perm], E, D, r)[0]
        np.save(f"{PROC25}/permzone_{tag}.npy", JZ); files.append(f"permzone_{tag}.npy")
    np.savez_compressed(f"{PROC25}/sel25_{tag}.npz", **out); files.append(f"sel25_{tag}.npz")
    candrep = np.isin(np.arange(nc), C)
    manifest[tag] = {"T": T, "hail_set": hname, "n_access_pairs": int(len(C)), "pairs_on_segment": int((MODE == 0).sum()), "pairs_sidewalk": int((MODE == 1).sum()),
                     "candidates_represented": int(candrep.sum()), "candidates_represented_and_H": int((candrep & HM).sum()), "candidates_on_segment": int(np.isin(np.arange(nc), C[MODE == 0]).sum()),
                     "attached_origins": int(att.sum()), "origins_failing_H": int((~HM[O]).sum()), "origins_no_access": int((HM[O] & ~att).sum()),
                     "max_candidates": int(maxk - 1), "seconds": round(time.time() - t1, 1)}
    print(tag, json.dumps(manifest[tag]), flush=True)
json.dump({"stage": "SG Gate 2.5 repaired selection (outcome-blind)", "created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "seed": SEED, "n_perm": NPERM, "tolerances_m": TOLS, "primary_tol_m": PRIMARY_TOL, "radii": RADII, "periods": PERIODS, "walk_cutoff_m": CUTOFF,
           "H_counts": {"H": int(H.sum()), "H0": int(H0.sum()), "tunnel": int((cgrade == "tunnel").sum()), "access_no_private": int(acc_bad.sum()), "cbd_named": int(restricted.sum())},
           "inputs_sha256": {f: sha(f"{PROC}/{f}") for f in ("segments_sg.parquet", "origin_eid.npy", "study_polygon.geojson")},
           "manifest": manifest, "sha256": {f: sha(f"{PROC25}/{f}") for f in files}}, open(f"{PROC25}/selection_manifest_sg25.json", "w"), indent=1)
print("DONE", round(time.time() - t0, 1))
