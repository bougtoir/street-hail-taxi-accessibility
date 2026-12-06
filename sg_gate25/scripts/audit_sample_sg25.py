#!/usr/bin/env python3
"""SG Gate 2.5 phase B (outcome-blind): reproducible manual-audit sample (T = 15 m) and map panels.
Strata (drawn in this order, without replacement across strata, default_rng(20261205)):
  O-IMP  all Gate-2-flagged origin links (census; fewer than 50 exist)
  S-IMP  50 random Gate-2-flagged selected links
  S-LEG  25 selected links with the largest attachment leg (any flag status)
  S-BAR  25 selected links with the largest barrier score (2*divided + street crossings + 2*(water|rail|barrier) + building_m/5 + 2*grade mismatch);
         the grade term uses the rule in force when the sample was drawn (tunnel=building_passage counted as underground), so the frozen sample is reproduced
  S-OK   25 random Gate-2-plausible selected links (false-negative control)
  E-IMP  25 random Gate-2-flagged entry (candidate decision-set) links
Panels show only OSM geometry; no taxi-availability file is opened."""
import os, numpy as np, pandas as pd, shapely, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from common25 import *
T = 15; rng = np.random.default_rng(20261205); OUT = f"{ROOT}/sg_gate25/audit_panels"; os.makedirs(OUT, exist_ok=True)
L = {k: pd.read_parquet(f"{PROC25}/links_{k}_t{T}.parquet") for k in ("origin", "selected", "entry")}
for k, d in L.items(): d["link_id"] = [f"{k[0].upper()}{i:05d}" for i in range(len(d))]
s = L["selected"]; s["barrier_score"] = (2 * s.crosses_divided_highway + s.n_street_crossings + 2 * (s.crosses_water | s.crosses_rail | s.crosses_barrier)
                                          + s.building_overlap_m / 5 + 2 * s.grade_mismatch_sampling)
taken = set(); rows = []
def take(df, idx, stratum):
    for i in idx:
        r = df.iloc[i]; key = (r.cand, r.node)
        if key in taken: continue
        taken.add(key); rows.append({"stratum": stratum, **r.to_dict()})
o = L["origin"]; take(o, np.where(o.implausible_g2)[0], "O-IMP")
def rand(df, mask, n, st):
    pool = np.where(mask)[0]; pool = [i for i in rng.permutation(pool) if (df.cand.iloc[i], df.node.iloc[i]) not in taken][:n]; take(df, pool, st)
rand(s, s.implausible_g2.to_numpy(), 50, "S-IMP")
take(s, [i for i in np.argsort(-s.leg_m.to_numpy(), kind="stable") if (s.cand.iloc[i], s.node.iloc[i]) not in taken][:25], "S-LEG")
take(s, [i for i in np.argsort(-s.barrier_score.to_numpy(), kind="stable") if (s.cand.iloc[i], s.node.iloc[i]) not in taken][:25], "S-BAR")
rand(s, ~s.implausible_g2.to_numpy(), 25, "S-OK")
e = L["entry"]; rand(e, e.implausible_g2.to_numpy(), 25, "E-IMP")
A = pd.DataFrame(rows); A.insert(0, "audit_id", [f"A{i:03d}" for i in range(len(A))])
A.to_csv(f"{PROC25}/audit_sample_t15.csv", index=False); print(A.stratum.value_counts().to_dict(), len(A))

# ---- panels ----
G, X, ids, wm, ngrade, nmixed, nhw, Wund, X0, wedges = load_walk(); de = load_drive(); bar = load_barriers()
seg = pd.read_parquet(f"{PROC}/segments_sg.parquet"); cand = seg[seg.hail_ok].reset_index(drop=True)
ci = cand.merge(de.reset_index()[["u", "v", "key", "index"]], on=["u", "v", "key"], how="left")["index"].to_numpy().astype(int)
cand_m = to_m(np.c_[cand.mx, cand.my])
wg = shapely.transform(np.array([d.get("geometry") or shapely.LineString([X0[u], X0[v]]) for u, v, d in wedges], dtype=object), lambda a: to_m(a))
wgr = np.array([way_grade(d) for u, v, d in wedges]); wtr = shapely.STRtree(wg); dtr = shapely.STRtree(de.geom_m.values)
btr = {k: shapely.STRtree(v) for k, v in bar.items() if len(v)}
def draw(ax, geoms, **kw):
    for g in geoms:
        if g.geom_type in ("Polygon", "MultiPolygon"):
            for p in getattr(g, "geoms", [g]): x, y = p.exterior.xy; ax.fill(x, y, **kw)
        else:
            for l in getattr(g, "geoms", [g]): x, y = l.xy; ax.plot(x, y, **kw)
H = 25
for pg in range(int(np.ceil(len(A) / 12))):
    fig, axs = plt.subplots(3, 4, figsize=(20, 15))
    for ax, (_, r) in zip(axs.ravel(), A.iloc[pg * 12:(pg + 1) * 12].iterrows()):
        c, n = int(r.cand), int(r.node); cx, cy = cand_m[c]; box = shapely.box(cx - H, cy - H, cx + H, cy + H)
        if "building" in btr: draw(ax, bar["building"][btr["building"].query(box)], color="#dddddd", lw=0)
        for k, col in (("water", "#9ecae1"),): 
            if k in btr: draw(ax, bar[k][btr[k].query(box)], color=col, lw=0)
        if "waterway" in btr: draw(ax, bar["waterway"][btr["waterway"].query(box)], color="#4292c6", lw=2)
        for i in dtr.query(box):
            g = de.geom_m.values[i]; gr = de.grade.values[i]; hw = de.hw.values[i]
            lw = 5 if hw in ("primary", "secondary", "trunk", "motorway") else 3
            draw(ax, [g], color={"surface": "#555555", "bridge": "#2171b5", "tunnel": "#999999"}[gr], lw=lw, ls="--" if gr == "tunnel" else "-", alpha=0.6, solid_capstyle="butt")
        draw(ax, [de.geom_m.values[ci[c]]], color="orange", lw=7, alpha=0.8)
        for i in wtr.query(box):
            draw(ax, [wg[i]], color={"surface": "#31a354", "bridge": "#08519c", "tunnel": "#7a0177"}[wgr[i]], lw=1.2, ls=":" if wgr[i] == "tunnel" else "-")
        if "barrier" in btr: draw(ax, bar["barrier"][btr["barrier"].query(box)], color="red", lw=1.5)
        if "rail" in btr: draw(ax, bar["rail"][btr["rail"].query(box)], color="black", lw=2, ls="-.")
        nx_, ny_ = wm[n]; g = de.geom_m.values[ci[c]]; p = shapely.line_interpolate_point(g, shapely.line_locate_point(g, shapely.Point(nx_, ny_)))
        ax.plot([cx, nx_], [cy, ny_], color="magenta", lw=2.5); ax.plot([p.x, nx_], [p.y, ny_], color="cyan", lw=1.5, ls="--")
        ax.plot(cx, cy, "*", color="darkorange", ms=16, mec="k"); ax.plot(nx_, ny_, "o", color="lime", ms=9, mec="k"); ax.plot(p.x, p.y, "x", color="k", ms=9)
        fl = "".join(t for t, k in (("X", "crosses_street"), ("D", "crosses_divided_highway"), ("S", "crosses_same_name_carriageway"), ("J", "crosses_junction_neighbour"),
                                    ("N", "nonadjacent_street"), ("L", "leaves_study_area"), ("G", "grade_mismatch"), ("B", "crosses_building"), ("W", "crosses_water"), ("F", "crosses_barrier")) if r[k])
        ax.set_title(f"{r.audit_id} {r.stratum} {r.highway} '{str(r['name'])[:22]}'\nleg {r.leg_m:.1f} m seg {r.seg_leg_m:.1f} m flags[{fl}] node:{str(r.node_highways)[:28]}", fontsize=9)
        ax.set_xlim(cx - H, cx + H); ax.set_ylim(cy - H, cy + H); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for ax in axs.ravel()[len(A.iloc[pg * 12:(pg + 1) * 12]):]: ax.axis("off")
    fig.suptitle("orange=candidate segment, star=midpoint, x=nearest point on segment, lime=attached walk node; magenta=Gate 2 link, cyan=segment link; "
                 "grey=drive (blue bridge, dashed tunnel), green=walk (purple dotted indoor/tunnel), red=barrier, light grey=building, blue=water. 50 m window", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{OUT}/audit_panels_{pg:02d}.png", dpi=75); plt.close(fig)
print("panels", pg + 1)
