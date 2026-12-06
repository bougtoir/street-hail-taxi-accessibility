#!/usr/bin/env python3
"""NYC Gate 1, stage D: external outcome evaluation of the pre-locked selections (selection_manifest.json)
against the TLC pickup surface (stage C). Every number reported for Gate 1 is written to
analysis/nyc_gate1_canonical_results.json and nyc_gate1/NYC_GATE1_DISTANCE_FRONTIER.csv."""
import os, json, hashlib, platform, subprocess, datetime, numpy as np, pandas as pd
from scipy.stats import wilcoxon, spearmanr
from scipy.spatial import cKDTree

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROC, OUT = f"{ROOT}/data/processed/nyc_gate1", f"{ROOT}/nyc_gate1"
RADII = [100, 200, 300, 500]; HOURS = [8, 13, 17, 21, 23]
PERIODS = [f"{wd}_{h:02d}" for wd in ["weekday", "weekend"] for h in HOURS]
SPECS = ["ROAD", "ATTR", "PROXY", "COMB"]; PRIMARY = "COMB"
B, B_DAY, SEED, WALK_M_PER_MIN = 5000, 200, 42, 75.0
MONTH, REPL = os.environ.get("MONTH", "2016-06"), "2016-04"
CANON = os.environ.get("CANON_OUT", f"{ROOT}/analysis/nyc_gate1_canonical_results.json")
FRONT = os.environ.get("FRONTIER_OUT", f"{OUT}/NYC_GATE1_DISTANCE_FRONTIER.csv")
rng = np.random.default_rng(SEED)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()

man = json.load(open(f"{PROC}/selection_manifest.json"))
bad = [f for f, h in man["sha256"].items() if sha(f"{PROC}/{f}") != h]
assert not bad, f"selection files changed after lock: {bad}"
import subprocess
_g = lambda *a: subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()
_pre = _g("log", "--format=%H", "--grep=pre-registration lock", "-1")
_pre_man = _g("show", f"{_pre}:{os.path.relpath(f'{PROC}/selection_manifest.json', _g('rev-parse', '--show-toplevel'))}")
SEL_MATCHES_PREREG = bool(_pre_man) and json.loads(_pre_man)["sha256"] == man["sha256"]
assert SEL_MATCHES_PREREG or os.environ.get("ALLOW_UNREGISTERED_SELECTION") == "1", "selections differ from the pre-registration commit"
seg = pd.read_parquet(f"{PROC}/segments_nyc.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True)
nc = len(cand); O = np.load(f"{PROC}/origin_eid.npy"); NO = len(O)
L100 = np.maximum(cand.length.to_numpy(), 25.0) / 100.0
useg_ix = {u: i for i, u in enumerate(pd.unique(cand.useg))}; cu = cand.useg.map(useg_ix).to_numpy()

def load_sel(suffix=""):
    s = pd.read_parquet(f"{PROC}/selections_nyc{suffix}.parquet")
    pi = {p: a for a, p in enumerate(PERIODS)}
    E = {(sp, r): np.full((10, NO), -1) for sp in SPECS for r in RADII}; NM = {r: np.full((10, NO), -1) for r in RADII}
    G = {(sp, r): np.full((10, NO), np.nan) for sp in SPECS for r in RADII}; K = {r: np.full(NO, -1) for r in RADII}
    for (sp, r), g in s.groupby(["spec", "radius"]):
        a = g.period.map(pi).to_numpy(); o = g.origin.to_numpy()
        E[(sp, r)][a, o] = g.eid; G[(sp, r)][a, o] = g.G
        if sp == PRIMARY:
            NM[r][a, o] = g.eid_nm; K[r][o] = g.k
    return s, E, NM, G, K
sel, E, NM, G, K = load_sel()

def surface(month):
    c = pd.read_parquet(f"{PROC}/counts_{month}.parquet"); k = pd.read_parquet(f"{PROC}/kernel_{month}.parquet")
    dates = sorted(pd.unique(pd.concat([c.date, k.date]))); di = {d: i for i, d in enumerate(dates)}
    wk = np.array([pd.Timestamp(d).dayofweek >= 5 for d in dates])
    arr = {}
    for name, df, col in [("n50", c, "n50"), ("n25", c, "n25"), ("k50", k[k.sigma == 50], "k"), ("k100", k[k.sigma == 100], "k")]:
        A = np.zeros((len(useg_ix), len(dates), len(HOURS)))
        df = df[df.useg.isin(useg_ix)]
        A[df.useg.map(useg_ix).to_numpy(), df.date.map(di).to_numpy(), df.hour.map({h: i for i, h in enumerate(HOURS)}).to_numpy()] = df[col].to_numpy()
        arr[name] = A
    return arr, np.array(dates), wk

def Ymat(arr, wk, var="n50", w=None, per_length=True):
    w = np.ones(len(wk)) if w is None else w
    Y = np.zeros((10, nc))
    for a, p in enumerate(PERIODS):
        dm = (wk if p.startswith("weekend") else ~wk) * w; h = HOURS.index(int(p[-2:]))
        per_u = (arr[var][:, :, h] * dm).sum(1) / dm.sum()
        Y[a] = per_u[cu] / (L100 if per_length and var in ("n50", "n25") else 1.0)
    return Y

def dY(Y, Es):
    J = np.where(Es >= 0, Es, 0); d = np.take_along_axis(Y, J, 1) - Y[:, O]
    return np.where(Es >= 0, d, np.nan)

def boot_ratio(num_o, den_o, n=B):
    idx = rng.integers(0, NO, (n, NO)); return np.percentile(num_o[idx].sum(1) / den_o[idx].sum(1), [2.5, 97.5]).tolist()

def endpoints(d, Y, ci=True):
    v = np.isfinite(d); pos, neg = (d > 0) & v, (d < 0) & v
    n_o, pos_o, neg_o = v.sum(0), pos.sum(0), neg.sum(0)
    sd = np.nanstd(Y, axis=1, keepdims=True); std = d / sd
    om = np.where(n_o > 0, np.nansum(d, 0) / np.maximum(n_o, 1), np.nan); om = om[np.isfinite(om)]
    out = {"n_origin_periods": int(v.sum()), "n_origins": int((n_o > 0).sum()),
           "P_improve": float(pos.sum() / v.sum()), "P_worse": float(neg.sum() / v.sum()),
           "P_tie": float(1 - (pos.sum() + neg.sum()) / v.sum()),
           "net_improve": float((pos.sum() - neg.sum()) / v.sum()),
           "mean_dY": float(np.nanmean(d)), "median_dY": float(np.nanmedian(d)), "mean_std_dY": float(np.nanmean(std)),
           "dz_origin_mean": float(om.mean() / (om.std(ddof=1) + 1e-12)),
           "wilcoxon_p_origin_mean": float(wilcoxon(om[om != 0]).pvalue) if (om != 0).sum() > 10 else None}
    if ci:
        out["P_improve_ci"] = boot_ratio(pos_o.astype(float), n_o.astype(float))
        out["net_improve_ci"] = boot_ratio((pos_o - neg_o).astype(float), n_o.astype(float))
        out["mean_dY_ci"] = boot_ratio(np.nansum(np.where(v, d, 0), 0), n_o.astype(float))
    return out

arr, dates, wk = surface(MONTH); Y = Ymat(arr, wk)
res = {"_provenance": {}, "config": {}, "study_area": {}, "proxy": {}, "selection": {}, "outcome": {}, "primary": {},
       "specs": {}, "nulls": {}, "heuristic": {}, "random": {}, "analytical": {}, "periods": {}, "sensitivity": {},
       "transfer": {}, "association": {}, "uncertainty_day_bootstrap": {}}
rows = []
for sp in SPECS:
    for r in RADII:
        d = dY(Y, E[(sp, r)]); e = endpoints(d, Y, ci=True)
        e["proxy_gain_mean"] = float(np.nanmean(G[(sp, r)])); e["proxy_self_improve"] = float(np.nanmean(G[(sp, r)] > 1e-12))
        w = sel[(sel.spec == sp) & (sel.radius == r)]
        e["walk_m_mean"] = float(w.walk_m.mean()); e["walk_min_mean"] = e["walk_m_mean"] / WALK_M_PER_MIN
        e["candidates_mean"] = float(w.drop_duplicates("origin").n_set.mean()); e["k_mean"] = float(w.drop_duplicates("origin").k.mean())
        e["best_is_origin"] = float(w.best_is_origin.mean()); e["best_is_major"] = float(w.best_is_major.mean())
        res["specs"][f"{sp}_{r}"] = e
# nulls (primary selector)
for kind in ["global", "band"]:
    J = np.load(f"{PROC}/perm_choice_{kind}.npy", mmap_mode="r"); res["nulls"][kind] = {}
    for b, r in enumerate(RADII):
        nul = []
        for p in range(J.shape[0]):
            d = dY(Y, np.asarray(J[p, :, b, :])); v = np.isfinite(d)
            nul.append((((d > 0) & v).sum() / v.sum(), (((d > 0) & v).sum() - ((d < 0) & v).sum()) / v.sum()))
        nul = np.array(nul); e = res["specs"][f"{PRIMARY}_{r}"]; obs, obs_net = e["P_improve"], e["net_improve"]
        selfp = float(np.mean([(np.asarray(J[p, :, b, :]) != O).mean() for p in range(0, J.shape[0], 10)]))
        res["nulls"][kind][str(r)] = {"null_mean": float(nul[:, 0].mean()), "null_q": np.percentile(nul[:, 0], [2.5, 50, 97.5]).tolist(),
                                     "obs": obs, "p_one_sided": float((1 + (nul[:, 0] >= obs).sum()) / (1 + len(nul))),
                                     "net_null_mean": float(nul[:, 1].mean()), "net_null_q": np.percentile(nul[:, 1], [2.5, 50, 97.5]).tolist(),
                                     "net_obs": obs_net, "net_p_one_sided": float((1 + (nul[:, 1] >= obs_net).sum()) / (1 + len(nul))),
                                     "null_proxy_self_improve": selfp}
# heuristic + random + oracle + analytical
reach = [{int(k): v for k, v in rr.items()} for rr in json.load(open(f"{PROC}/reach_nyc.json"))]
for r in RADII:
    dP = dY(Y, E[(PRIMARY, r)]); dN = dY(Y, NM[r]); diff = dP - dN; v = np.isfinite(diff)
    n_o = v.sum(0).astype(float); s_o = np.where(v, diff, 0).sum(0)
    dNf = np.where(NM[r] >= 0, dN, 0.0)
    res["heuristic"][str(r)] = {"coverage": float((NM[r] >= 0).mean()), "nm_endpoints": endpoints(dN, Y, ci=False),
        "mean_proxy_minus_nm": float(np.nanmean(diff)), "mean_proxy_minus_nm_ci": boot_ratio(s_o, n_o),
        "P_proxy_gt_nm": float(np.nanmean(np.where(v, diff > 0, np.nan))), "P_nm_gt_proxy": float(np.nanmean(np.where(v, diff < 0, np.nan))),
        "nm_with_origin_fallback_P_improve": float((dNf > 0).mean()),
        "same_segment_share": float(np.nanmean(np.where(v, E[(PRIMARY, r)] == NM[r], np.nan)))}
    pr, ng, orc, kk = [], [], [], []
    for i in range(NO):
        js = np.array([j for j, dd in reach[i].items() if dd <= r], dtype=int)
        if len(js) == 0: continue
        yj, yo = Y[:, js], Y[:, [O[i]]]
        pr.append((yj > yo).mean(1)); ng.append((yj < yo).mean(1)); orc.append((yj > yo).any(1)); kk.append(len(js))
    pr, ng, orc, kk = map(np.array, (pr, ng, orc, kk))
    res["random"][str(r)] = {"P_improve_exact": float(pr.mean()), "P_worse_exact": float(ng.mean()), "oracle_any_improve": float(orc.mean())}
    k = K[r][K[r] >= 0]; Gp = G[(PRIMARY, r)]
    p_self = float(np.nanmean(Gp > 1e-12))
    res["analytical"][str(r)] = {"k_mean": float(k.mean()), "k_median": float(np.median(k)), "k0_share": float((k == 0).mean()),
        "theory_improve_k_over_k1": float((k / (k + 1)).mean()), "proxy_self_improve": p_self,
        "null_self_improve_global": res["nulls"]["global"][str(r)]["null_proxy_self_improve"],
        "external_P_improve": res["specs"][f"{PRIMARY}_{r}"]["P_improve"],
        "k_eff_descriptive_only": p_self / (1 - p_self) if p_self < 1 else None}
# period strata
for a, p in enumerate(PERIODS):
    res["periods"][p] = {str(r): endpoints(dY(Y, E[(PRIMARY, r)])[[a]], Y[[a]], ci=False)["P_improve"] for r in RADII}
# association, autocorrelation
_nb = cKDTree(np.c_[cand.mx * 0.757, cand.my]).query(np.c_[cand.mx * 0.757, cand.my], k=10)[1]
nb = np.array([[j for j in row if j != i][:8] for i, row in enumerate(_nb)])
def moran(x):
    x = x - x.mean(); return float((x[:, None] * x[nb]).mean() / (x ** 2).mean())
for a, p in enumerate(PERIODS):
    res["association"][p] = {"spearman_COMB_Y": float(spearmanr(cand[f"A_C_{p}"], Y[a]).statistic),
                             "spearman_ROAD_Y": float(spearmanr(cand.S_ROAD, Y[a]).statistic),
                             "spearman_ATTR_Y": float(spearmanr(cand.S_ATTR, Y[a]).statistic),
                             "spearman_PROXY_Y": float(spearmanr(cand[f"A_A_{p}"], Y[a]).statistic),
                             "moran8_Y": moran(Y[a]), "moran8_COMB": moran(cand[f"A_C_{p}"].to_numpy())}
# day-block bootstrap
bd = {r: [] for r in RADII}; drng = np.random.default_rng(SEED + 7)
for _ in range(B_DAY):
    w = np.zeros(len(dates))
    for m in (wk, ~wk):
        ix = np.where(m)[0]; np.add.at(w, drng.choice(ix, len(ix)), 1)
    Yb = Ymat(arr, wk, w=w)
    for r in RADII:
        d = dY(Yb, E[(PRIMARY, r)]); v = np.isfinite(d); bd[r].append(((d > 0) & v).sum() / v.sum())
res["uncertainty_day_bootstrap"] = {str(r): np.percentile(bd[r], [2.5, 97.5]).tolist() for r in RADII}
# sensitivities (primary selector)
def sens(Ys, Es=E):
    return {str(r): {k: v for k, v in endpoints(dY(Ys, Es[(PRIMARY, r)]), Ys, ci=False).items() if k in ("P_improve", "P_worse", "net_improve", "mean_dY")} for r in RADII}
res["sensitivity"]["S1_count_no_length"] = sens(Ymat(arr, wk, "n50", per_length=False))
res["sensitivity"]["S2_kernel_sigma50"] = sens(Ymat(arr, wk, "k50"))
res["sensitivity"]["S3_kernel_sigma100"] = sens(Ymat(arr, wk, "k100"))
res["sensitivity"]["S4_snap25"] = sens(Ymat(arr, wk, "n25"))
sel_lit, E_lit, _, G_lit, _ = load_sel("_literal"); res["sensitivity"]["S5_literal_eligibility"] = sens(Y, E_lit)
# POST-HOC diagnostic (not pre-specified; explains S5): under the literal rule the origin segment itself is usually
# not an eligible candidate, so j* is a forced move. Split by origin eligibility, and apply a stay-if-not-better rule.
lit = sel_lit[sel_lit.spec == PRIMARY]; pi = {p: a for a, p in enumerate(PERIODS)}
res["posthoc_diagnostics"] = {"label": "POST HOC (not pre-specified); does not change the classification", "S5_literal": {}}
for r in RADII:
    g = lit[lit.radius == r]; M = np.zeros((10, NO), bool); M[g.period.map(pi).to_numpy(), g.origin.to_numpy()] = g.origin_in_set.to_numpy()
    d = dY(Y, E_lit[(PRIMARY, r)]); stay = np.where(G_lit[(PRIMARY, r)] > 1e-12, d, np.where(np.isfinite(d), 0.0, np.nan))
    f = lambda x: {k: v for k, v in endpoints(x, Y, ci=False).items() if k in ("n_origin_periods", "P_improve", "P_worse", "net_improve")}
    res["posthoc_diagnostics"]["S5_literal"][str(r)] = {"origin_in_set_share": float(M[np.isfinite(d)].mean()),
        "origin_in_set": f(np.where(M, d, np.nan)), "origin_not_in_set": f(np.where(~M, d, np.nan)), "stay_if_not_better": f(stay)}
odd = np.array([int(d[-2:]) % 2 == 1 for d in dates]).astype(float)
Yo, Ye = Ymat(arr, wk, w=odd), Ymat(arr, wk, w=1 - odd)
res["sensitivity"]["S6_odd_days"] = sens(Yo); res["sensitivity"]["S6_even_days"] = sens(Ye)
res["sensitivity"]["S6_split_half_spearman"] = {p: float(spearmanr(Yo[a], Ye[a]).statistic) for a, p in enumerate(PERIODS)}
cl_p = f"{PROC}/outcome_{REPL}_cleaning.json"
if os.path.exists(cl_p) and json.load(open(cl_p)).get("complete") is True and os.path.exists(f"{PROC}/counts_{REPL}.parquet"):
    a2, d2, w2 = surface(REPL); res["sensitivity"]["S7_april_2016"] = sens(Ymat(a2, w2))
else:
    res["sensitivity"]["S7_april_2016"] = "not available (month not completely acquired)"
# transfer
tr = pd.read_parquet(f"{PROC}/transfer_nyc.parquet")
res["transfer"] = {f"{a}->{b}_{r}": {"mean_TG": float(g.TG.mean()), "P_TG_pos": float((g.TG > 0).mean())}
                   for (a, b, r), g in tr.groupby(["selector", "evaluator", "radius"])}
# pre-specified classification
crit = {}
for r in RADII:
    e = res["specs"][f"{PRIMARY}_{r}"]
    crit[str(r)] = {"i_net_improve_ci_gt0": e["net_improve_ci"][0] > 0,
                    "ii_perm_global_net_p_lt_05": res["nulls"]["global"][str(r)]["net_p_one_sided"] < 0.05,
                    "ii_perm_band_net_p_lt_05": res["nulls"]["band"][str(r)]["net_p_one_sided"] < 0.05,
                    "iii_beats_nearest_major_ci_gt0": res["heuristic"][str(r)]["mean_proxy_minus_nm_ci"][0] > 0}
i_ii = [c["i_net_improve_ci_gt0"] and c["ii_perm_global_net_p_lt_05"] and c["ii_perm_band_net_p_lt_05"] for c in crit.values()]
allc = [all(c.values()) for c in crit.values()]
cls = "SUPPORT" if all(allc) else ("PARTIAL SUPPORT" if any(i_ii) else "NOT VALIDATED")
res["primary"] = {"selector": PRIMARY, "month": MONTH, "criteria": crit, "evidential_classification": cls}
# frontier csv
fr = []
for sp in SPECS:
    prev = None
    for r in RADII:
        e = res["specs"][f"{sp}_{r}"]
        row = {"spec": sp, "radius_m": r, "walk_min_at_radius": r / WALK_M_PER_MIN, **{k: (json.dumps(v) if isinstance(v, list) else v) for k, v in e.items()}}
        if sp == PRIMARY:
            row.update({"perm_global_null_P": res["nulls"]["global"][str(r)]["null_mean"], "perm_global_p": res["nulls"]["global"][str(r)]["p_one_sided"], "perm_global_net_null": res["nulls"]["global"][str(r)]["net_null_mean"], "perm_global_net_p": res["nulls"]["global"][str(r)]["net_p_one_sided"], "perm_band_net_p": res["nulls"]["band"][str(r)]["net_p_one_sided"],
                        "perm_band_null_P": res["nulls"]["band"][str(r)]["null_mean"], "perm_band_p": res["nulls"]["band"][str(r)]["p_one_sided"],
                        "nearest_major_P_improve": res["heuristic"][str(r)]["nm_endpoints"]["P_improve"],
                        "proxy_minus_nm_mean": res["heuristic"][str(r)]["mean_proxy_minus_nm"],
                        "proxy_minus_nm_ci": json.dumps(res["heuristic"][str(r)]["mean_proxy_minus_nm_ci"]),
                        "random_P_improve_exact": res["random"][str(r)]["P_improve_exact"],
                        "theory_k_over_k1": res["analytical"][str(r)]["theory_improve_k_over_k1"],
                        "day_bootstrap_P_ci": json.dumps(res["uncertainty_day_bootstrap"][str(r)])})
        if prev:
            for k in ["P_improve", "net_improve", "mean_dY", "walk_m_mean", "k_mean"]:
                row[f"marginal_{k}"] = e[k] - prev[k]
            row["marginal_P_improve_per_100m"] = (e["P_improve"] - prev["P_improve"]) / ((r - prev["_r"]) / 100)
        prev = {**e, "_r": r}; fr.append(row)
pd.DataFrame(fr).to_csv(FRONT, index=False)
# provenance
info = json.load(open(f"{PROC}/segments_nyc_info.json")); cl = json.load(open(f"{PROC}/outcome_{MONTH}_cleaning.json"))
res["proxy"]["segments"] = info; res["selection"] = {k: v for k, v in man.items() if k != "sha256"}
res["selection"]["literal"] = {k: v for k, v in json.load(open(f"{PROC}/selection_manifest_literal.json")).items() if k != "sha256"}
res["outcome"][MONTH] = {"cleaning": cl, "n_dates": int(len(dates)), "n_weekday": int((~wk).sum()), "n_weekend": int(wk.sum()),
                         "Y_mean_by_period": {p: float(Y[a].mean()) for a, p in enumerate(PERIODS)},
                         "Y_zero_share_by_period": {p: float((Y[a] == 0).mean()) for a, p in enumerate(PERIODS)}}
if os.path.exists(f"{PROC}/outcome_{REPL}_cleaning.json"):
    res["outcome"][REPL] = {"cleaning": json.load(open(f"{PROC}/outcome_{REPL}_cleaning.json"))}
import geopandas as gpd
z = gpd.read_file(f"{PROC}/study_zones.geojson"); poly = gpd.read_file(f"{PROC}/study_polygon.geojson").to_crs(32618)
res["study_area"] = {"n_zones": int(len(z)), "area_km2": float(poly.area.iloc[0] / 1e6), "bounds": [float(x) for x in gpd.read_file(f"{PROC}/study_polygon.geojson").total_bounds]}
res["config"] = {"radii_m": RADII, "periods": PERIODS, "primary_selector": PRIMARY, "bootstrap_origin": B, "bootstrap_day": B_DAY,
                 "n_perm": man["n_perm"], "seed": SEED, "walk_speed_m_per_min": WALK_M_PER_MIN, "month": MONTH, "replication_month": REPL}
led = f"{ROOT}/data/raw/nyc_gate1/acquisition_ledger.jsonl"
git = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
import osmnx, scipy, geopandas
res["_provenance"] = {"generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "git_head": git("rev-parse", "HEAD"), "selection_matches_preregistration": SEL_MATCHES_PREREG, "preregistration_commit": git("log", "--format=%H %cI", "--grep=pre-registration lock", "-1"),
    "selection_manifest_sha256": man["sha256"], "acquisition_ledger_sha256": sha(led),
    "osm_snapshot": "2016-06-15T00:00:00Z (Overpass attic, maps.mail.ru)", "tlc_dataset": "NYC Open Data uacg-pexx (2016 Yellow Taxi Trip Data)",
    "python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
    "osmnx": osmnx.__version__, "geopandas": geopandas.__version__}
json.dump(res, open(CANON, "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(cls); print(pd.DataFrame(fr)[["spec", "radius_m", "P_improve", "P_worse", "net_improve", "mean_dY"]].round(3).to_string())
