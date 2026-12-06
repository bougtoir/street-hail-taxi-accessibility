#!/usr/bin/env python3
"""SG Gate 2.5 stage D: supply validation of the frozen, hashed repaired selections (rules: SG_GATE25_PREREGISTRATION.md).
Outcome, blocks, surfaces, statistics and bootstrap are copied unchanged from sg_gate2/scripts/evaluate_sg.py (primary metric cnt100).
Writes data/processed/sg_gate25/eval_sg25.json (merged into the canonical registry by render_sg25.py)."""
import json, hashlib, datetime, time, numpy as np, pandas as pd, geopandas as gpd
from scipy.spatial import cKDTree
from common25 import *
from common_sg import HOURS, B_BOOT, WALK_SPEED
t0 = time.time(); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
m25 = json.load(open(f"{PROC25}/selection_manifest_sg25.json")); m2 = json.load(open(f"{PROC}/selection_manifest_sg.json"))
for f, h in m25["sha256"].items(): assert sha(f"{PROC25}/{f}") == h, f"repaired selection changed: {f}"
for f, h in m2["sha256"].items(): assert sha(f"{PROC}/{f}") == h, f"Gate 2 selection changed: {f}"
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True); nc = len(cand)
O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O)
SC = np.stack([cand[f"A_C_{p}"].to_numpy() for p in PERIODS]); SROAD = cand.S_ROAD.to_numpy()
cxy = gpd.GeoSeries(gpd.points_from_xy(cand.mx, cand.my), crs=4326).to_crs(3414); cxy = np.c_[cxy.x, cxy.y]
P = np.load(f"{PROC}/points.npz"); xy, off = P["xy"], P["off"]; ns = len(off) - 1; sdate, shour = P["date"], P["hour"]
M = np.zeros((ns, nc), np.float32)
for k in range(ns): M[k] = cKDTree(xy[off[k]:off[k + 1]]).query_ball_point(cxy, r=100, return_length=True)
print("snapshot metrics", ns, round(time.time() - t0, 1), flush=True)
cal = pd.read_csv(f"{ROOT}/sg_gate2/SG_GATE2_CALENDAR_CLASSIFICATION.csv"); dcls = dict(zip(cal.date, cal.day_class)); DATES = sorted(set(sdate))
STRATA = {"weekday": "WEEKDAY", "weekend": "WEEKEND"}
rows, BS = [], []
for d in DATES:
    if dcls[d] not in ("WEEKDAY", "WEEKEND"): continue
    for h in HOURS:
        k = np.where((sdate == d) & (shour == h))[0]
        if len(k) < 9: continue
        BS.append(M[k].astype(np.float64).mean(0)); rows.append((d, h, dcls[d]))
meta, BS = pd.DataFrame(rows, columns=["date", "hour", "cls"]), np.array(BS)
def surfaces(w=None):
    S = np.full((len(PERIODS), nc), np.nan); ww = np.ones(len(meta)) if w is None else meta.date.map(w).fillna(0).to_numpy()
    for a, p in enumerate(PERIODS):
        st, h = p.split("_"); m = (meta.cls.to_numpy() == STRATA[st]) & (meta.hour.to_numpy() == int(h)) & (ww > 0)
        if m.any(): S[a] = (ww[m, None] * BS[m]).sum(0) / ww[m].sum()
    return S
S0 = surfaces()

# ---------- selections ----------
def gate2_sets(T):
    z = np.load(f"{PROC}/sel_t{T}.npz"); E, D = z["E"], z["D"]; dup = E == O[:, None]; E, D = np.where(dup, -1, E), np.where(dup, np.inf, D)
    return dict(Es=np.concatenate([O[:, None].astype(np.int32), E], 1), Ds=np.concatenate([np.zeros((NO, 1)), D], 1), att=z["attached"], J=z["J_stay"].astype(np.int32),
                Dj=z["Dj_stay"], NM=np.broadcast_to(z["NM_stay"][None], (10, 4, NO)).astype(np.int32), kalt=z["k_alt"],
                perm=f"{PROC}/perm_t{T}.npy", permzone=f"{PROC}/permzone_t{T}.npy")
def rep_sets(tag):
    z = np.load(f"{PROC25}/sel25_{tag}.npz")
    return dict(Es=z["E"], Ds=z["D"], att=z["attached"], J=z["J_stay"].astype(np.int32), Dj=z["Dj_stay"], NM=np.broadcast_to(z["NM_stay"][None], (10, 4, NO)).astype(np.int32),
                kalt=z["k_alt"], perm=f"{PROC25}/perm_{tag}.npy", permzone=f"{PROC25}/permzone_{tag}.npy", H=z["H"])
REP = {"gate2_original_t15": gate2_sets(15), "repaired_primary": rep_sets("t15"), "repaired_tol10": rep_sets("t10"), "repaired_tol25": rep_sets("t25"),
       "repaired_H0_no_named_road": rep_sets("t15_H0")}
def choose(score, Es, Ds, r):
    m = (Es >= 0) & (Ds <= r); S = np.where(m, score[np.clip(Es, 0, None)], -np.inf); b = S.argmax(1); ix = np.arange(len(Es)); ok = np.isfinite(S[ix, b])
    return np.where(ok, Es[ix, b], -1)
for k, c in REP.items():
    J = np.full((10, 4, NO), -1, np.int32)
    for b, r in enumerate(RADII): J[:, b] = choose(SROAD, c["Es"], c["Ds"], r)[None]
    J[:, :, ~c["att"]] = -1; c["ROAD"] = J; c["NM"] = np.where(c["att"][None, None], c["NM"], -1)
# ---------- statistics (as Gate 2) ----------
def dA(S, J):
    a = np.arange(10)[:, None, None]; Sj = S[a, np.clip(J, 0, None)]; So = S[np.arange(10)[:, None], O][:, None, :]
    v = (J >= 0) & np.isfinite(Sj) & np.isfinite(So); d = np.where(v, Sj - So, np.nan); d[np.abs(d) < 1e-9] = 0.0; return d
def summ(d, wo=None):
    out = []
    for b in range(4):
        x = d[:, b, :]; w = np.broadcast_to(np.ones(NO) if wo is None else wo, x.shape); v = np.isfinite(x) & (w > 0); W = w[v].sum()
        pp, pm = (w[v] * (x[v] > 0)).sum() / W, (w[v] * (x[v] < 0)).sum() / W
        out.append(dict(p_improve=pp, p_worse=pm, p_zero=1 - pp - pm, net=pp - pm, mean=(w[v] * x[v]).sum() / W, n=int(v.sum())))
    return out
def random_net(S, c, wo=None):
    Es, Ds, att = c["Es"], c["Ds"], c["att"]; res = []
    for b, r in enumerate(RADII):
        m = (Es >= 0) & (Ds <= r); tot = np.zeros(NO); pp = np.zeros(NO); pm = np.zeros(NO); md = np.zeros(NO)
        for a in range(10):
            dd = S[a][np.clip(Es, 0, None)] - S[a][O][:, None]; dd[np.abs(dd) < 1e-9] = 0; mm = m & np.isfinite(dd); k = mm.sum(1); ok = att & (k > 0) & np.isfinite(S[a][O])
            pp += np.where(ok, (mm & (dd > 0)).sum(1) / np.maximum(k, 1), 0); pm += np.where(ok, (mm & (dd < 0)).sum(1) / np.maximum(k, 1), 0)
            md += np.where(ok, np.where(mm, dd, 0).sum(1) / np.maximum(k, 1), 0); tot += ok
        w = (np.ones(NO) if wo is None else wo) * (tot > 0); W = (w * tot).sum()
        res.append(dict(p_improve=(w * pp).sum() / W, p_worse=(w * pm).sum() / W, net=(w * (pp - pm)).sum() / W, mean=(w * md).sum() / W))
    return res
def perm_nets(S, JP, wo=None): return np.array([[s["net"] for s in summ(dA(S, JP[p].astype(np.int32)), wo)] for p in range(len(JP))])
def describe(c, S, wo=None):
    d = dA(S, c["J"]); s = summ(d, wo); w = np.ones(NO) if wo is None else wo
    for b in range(4):
        x = d[:, b, :]; Jb = c["J"][:, b, :]; v = (Jb >= 0) & (w[None] > 0); s[b]["median"] = float(np.nanmedian(np.where(w[None] > 0, x, np.nan)))
        s[b]["stay_fraction"] = float((Jb[v] == np.broadcast_to(O, Jb.shape)[v]).mean()); dist = c["Dj"][:, b, :][v]
        s[b]["mean_walk_m"] = float(np.nanmean(dist)); s[b]["mean_walk_min"] = s[b]["mean_walk_m"] / (WALK_SPEED * 60)
        mv = dist > 0; s[b]["mean_walk_m_movers"] = float(dist[mv].mean()) if mv.any() else 0.0
        a = np.broadcast_to(np.arange(10)[:, None], Jb.shape)[v]; s[b]["proxy_gain_mean"] = float((SC[a, Jb[v]] - SC[a, np.broadcast_to(O, Jb.shape)[v]]).mean())
        s[b]["mean_candidates"] = float(c["kalt"][b][c["att"] & (w > 0)].mean())
        s[b]["selected_supply_mean"] = float(np.nanmean(S[np.broadcast_to(np.arange(10)[:, None], Jb.shape)[v], Jb[v]]))
    return s
res = {}
for k, c in REP.items():
    r = {"selector_COMB": describe(c, S0), "nearest_major": summ(dA(S0, c["NM"])), "ROAD": summ(dA(S0, c["ROAD"])), "random_expectation": random_net(S0, c),
         "n_attached": int(c["att"].sum())}
    pl = [(nm, perm_nets(S0, np.load(c[f]))) for nm, f in (("perm_global", "perm"), ("perm_zone", "permzone")) if os.path.exists(c[f])]
    for nm, pp in pl:
        r[nm] = [dict(null_mean=float(pp[:, b].mean()), null_p95=float(np.percentile(pp[:, b], 95)), p=float((1 + (pp[:, b] >= r["selector_COMB"][b]["net"]).sum()) / (1 + len(pp)))) for b in range(4)]
    res[k] = r; print(k, [round(x["net"], 3) for x in r["selector_COMB"]], round(time.time() - t0, 1), flush=True)
# common sample and failure subsets (origin weights)
g2, rp = REP["gate2_original_t15"], REP["repaired_primary"]; common = g2["att"] & rp["att"]
lk = pd.read_parquet(f"{PROC25}/links_selected_t15.parquet"); flagged = set(zip(lk.cand[lk.implausible_g2], lk.node[lk.implausible_g2]))
z2 = np.load(f"{PROC}/sel_t15.npz"); E2, N2 = z2["E"], z2["NODE"]; anyflag = np.zeros(NO, bool)
for b in range(4):
    for a in range(10):
        j = g2["J"][a, b]
        for i in np.where((j >= 0) & (j != O))[0]:
            if (int(j[i]), int(N2[i, np.argmax(E2[i] == j[i])])) in flagged: anyflag[i] = True
SUB = {"common_sample": common, "subset_gate2_plausible_links": common & ~anyflag, "subset_gate2_flagged_link": common & anyflag}
for sname, msk in SUB.items():
    wo = msk.astype(float); res[sname] = {"n_origins": int(msk.sum())}
    for k in ("gate2_original_t15", "repaired_primary"):
        c = REP[k]; res[sname][k] = {"selector_COMB": describe(c, S0, wo), "random_expectation": random_net(S0, c, wo), "ROAD": summ(dA(S0, c["ROAD"]), wo)}
    sameJ = (g2["J"] == rp["J"]) & (g2["J"] >= 0) & msk[None, None]
    res[sname]["same_selected_segment_share"] = [float(sameJ[:, b].sum() / ((g2["J"][:, b] >= 0) & (rp["J"][:, b] >= 0) & msk[None]).sum()) for b in range(4)]
    print(sname, int(msk.sum()), [round(x["net"], 3) for x in res[sname]["repaired_primary"]["selector_COMB"]], [round(x["net"], 3) for x in res[sname]["gate2_original_t15"]["selector_COMB"]], flush=True)
# selected-location stability (common sample, all periods)
cm = to_m(np.c_[cand.mx, cand.my]); stab = []
for b, r in enumerate(RADII):
    v = (g2["J"][:, b] >= 0) & (rp["J"][:, b] >= 0) & common[None]; j1, j2 = g2["J"][:, b][v], rp["J"][:, b][v]; a = np.broadcast_to(np.arange(10)[:, None], v.shape)[v]
    disp = np.linalg.norm(cm[j1] - cm[j2], axis=1); dw = rp["Dj"][:, b][v] - g2["Dj"][:, b][v]
    stab.append(dict(radius_m=r, n=int(v.sum()), same_segment=float((j1 == j2).mean()), within_10m=float((disp <= 10).mean()), within_25m=float((disp <= 25).mean()),
                     within_50m=float((disp <= 50).mean()), median_displacement_m=float(np.median(disp)), mean_displacement_m=float(disp.mean()),
                     mean_walk_change_m=float(np.nanmean(dw)), median_walk_change_m=float(np.nanmedian(dw)), mean_proxy_change=float((SC[a, j2] - SC[a, j1]).mean()),
                     mean_supply_change=float((S0[a, j2] - S0[a, j1]).mean()), share_supply_change_nonzero=float((np.abs(S0[a, j2] - S0[a, j1]) > 1e-9).mean())))
res["selected_location_stability"] = stab
# ---------- crossed day x origin bootstrap ----------
rng = np.random.default_rng(20261130); NB = int(os.environ.get("NBOOT", B_BOOT))
days_by = {cls: sorted(set(meta.date[meta.cls == cls])) for cls in ("WEEKDAY", "WEEKEND")}
BK = list(REP) + ["common_repaired", "common_gate2", "subset_plaus_repaired", "subset_flag_repaired"]
boot = {k: np.zeros((NB, 4)) for k in BK}; bmean = {k: np.zeros((NB, 4)) for k in BK}
bc = {k: np.zeros((NB, 4)) for k in ("minus_random", "minus_nearest_major", "minus_ROAD", "minus_perm_global_mean", "common_repaired_minus_gate2")}
for i in range(NB):
    w = {}
    for cls, ds in days_by.items():
        for d in rng.choice(ds, len(ds), replace=True): w[d] = w.get(d, 0) + 1
    S = surfaces(w); allo = np.arange(NO); wo_all = np.bincount(rng.choice(allo, NO, replace=True), minlength=NO).astype(float)
    for k, c in REP.items():
        s = summ(dA(S, c["J"]), wo_all * c["att"]); boot[k][i] = [x["net"] for x in s]; bmean[k][i] = [x["mean"] for x in s]
    for k, rep, msk in (("common_repaired", rp, common), ("common_gate2", g2, common), ("subset_plaus_repaired", rp, SUB["subset_gate2_plausible_links"]), ("subset_flag_repaired", rp, SUB["subset_gate2_flagged_link"])):
        s = summ(dA(S, rep["J"]), wo_all * msk); boot[k][i] = [x["net"] for x in s]; bmean[k][i] = [x["mean"] for x in s]
    wr = wo_all * rp["att"]; bp = boot["repaired_primary"][i]
    bc["minus_random"][i] = bp - [x["net"] for x in random_net(S, rp, wr)]; bc["minus_nearest_major"][i] = bp - [x["net"] for x in summ(dA(S, rp["NM"]), wr)]
    bc["minus_ROAD"][i] = bp - [x["net"] for x in summ(dA(S, rp["ROAD"]), wr)]; bc["common_repaired_minus_gate2"][i] = boot["common_repaired"][i] - boot["common_gate2"][i]
    if i % 200 == 0: print("boot", i, round(time.time() - t0, 1), flush=True)
ci = lambda a: [[float(np.percentile(a[:, b], 2.5)), float(np.percentile(a[:, b], 97.5))] for b in range(4)]
for k in REP:
    for b in range(4): res[k]["selector_COMB"][b]["net_ci"] = ci(boot[k])[b]; res[k]["selector_COMB"][b]["mean_ci"] = ci(bmean[k])[b]
for k, (sname, rk) in {"common_repaired": ("common_sample", "repaired_primary"), "common_gate2": ("common_sample", "gate2_original_t15"),
                       "subset_plaus_repaired": ("subset_gate2_plausible_links", "repaired_primary"), "subset_flag_repaired": ("subset_gate2_flagged_link", "repaired_primary")}.items():
    for b in range(4): res[sname][rk]["selector_COMB"][b]["net_ci"] = ci(boot[k])[b]; res[sname][rk]["selector_COMB"][b]["mean_ci"] = ci(bmean[k])[b]
pr = res["repaired_primary"]
for k, a in bc.items(): pr[f"contrast_{k}"] = [dict(ci=ci(a)[b]) for b in range(4)]
pr["contrast_minus_random"] = [dict(point=pr["selector_COMB"][b]["net"] - pr["random_expectation"][b]["net"], ci=pr["contrast_minus_random"][b]["ci"]) for b in range(4)]
pr["contrast_minus_nearest_major"] = [dict(point=pr["selector_COMB"][b]["net"] - pr["nearest_major"][b]["net"], ci=pr["contrast_minus_nearest_major"][b]["ci"]) for b in range(4)]
pr["contrast_minus_ROAD"] = [dict(point=pr["selector_COMB"][b]["net"] - pr["ROAD"][b]["net"], ci=pr["contrast_minus_ROAD"][b]["ci"]) for b in range(4)]
cs = res["common_sample"]
pr["contrast_common_repaired_minus_gate2"] = [dict(point=cs["repaired_primary"]["selector_COMB"][b]["net"] - cs["gate2_original_t15"]["selector_COMB"][b]["net"], ci=pr["contrast_common_repaired_minus_gate2"][b]["ci"]) for b in range(4)]
json.dump({"created_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "results": res, "B": NB, "boot_seed": 20261130,
           "support": {"n_blocks": int(len(meta)), "n_days": int(meta.date.nunique())}, "selection_manifest_sha256": sha(f"{PROC25}/selection_manifest_sg25.json"),
           "runtime_s": round(time.time() - t0, 1)}, open(f"{PROC25}/eval_sg25.json", "w"), indent=1, default=float)
print("DONE", round(time.time() - t0, 1))
