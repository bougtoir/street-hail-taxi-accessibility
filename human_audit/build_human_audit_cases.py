#!/usr/bin/env python3
"""Blinded human geometry audit: build the 188 case panels, manifest, randomization and app case file.

Reads only geometry from the frozen Singapore Gate 2.5 audit sample (sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv:
audit_id, cand, node and coordinates) and the cached OSM layers used by sg_gate25/scripts/audit_sample_sg25.py.
The drawing code is that script's panel code with the label-bearing title removed. No label, flag, stratum,
proxy score or taxi-availability value is written to the app directory."""
import os, sys, json, hashlib, numpy as np, pandas as pd, shapely, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "sg_gate25", "scripts"))
from common25 import ROOT, PROC, to_m, load_walk, load_drive, load_barriers, way_grade

SEED = 20261206
N_CASES = 188
VIEWS = {"local": 25.0, "context": 100.0}          # half-width (m); "local" is the window of the original Devin panels
SCALE_BAR = {"local": 10, "context": 50}
SOURCE_CSV = f"{ROOT}/sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv"
APP = f"{HERE}/human_geometry_audit_app"; PANELS = f"{APP}/cases/panels"
GEOM_COLS = ["audit_id", "cand", "node", "useg", "cand_lon", "cand_lat", "node_lon", "node_lat", "map_panel"]
sha = lambda b: hashlib.sha256(b).hexdigest()
fsha = lambda p: sha(open(p, "rb").read())

def main():
    os.makedirs(PANELS, exist_ok=True)
    src = pd.read_csv(SOURCE_CSV)[GEOM_COLS]
    assert len(src) == N_CASES and src.audit_id.is_unique
    order = np.random.default_rng(SEED).permutation(N_CASES)          # order[d] = source row shown at display position d+1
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

    def render(c, n, view, path):
        H = VIEWS[view]; k = 25.0 / H                                    # line widths/markers scaled from the original 50 m window
        fig, ax = plt.subplots(figsize=(8, 8))
        cx, cy = cand_m[c]; box = shapely.box(cx - H, cy - H, cx + H, cy + H)
        if "building" in btr: draw(ax, bar["building"][btr["building"].query(box)], color="#dddddd", lw=0)
        if "water" in btr: draw(ax, bar["water"][btr["water"].query(box)], color="#9ecae1", lw=0)
        if "waterway" in btr: draw(ax, bar["waterway"][btr["waterway"].query(box)], color="#4292c6", lw=2)
        for i in dtr.query(box):
            g = de.geom_m.values[i]; gr = de.grade.values[i]; hw = de.hw.values[i]
            lw = 5 if hw in ("primary", "secondary", "trunk", "motorway") else 3
            draw(ax, [g], color={"surface": "#555555", "bridge": "#2171b5", "tunnel": "#999999"}[gr], lw=max(lw * k, 1.5), ls="--" if gr == "tunnel" else "-", alpha=0.6, solid_capstyle="butt")
        draw(ax, [de.geom_m.values[ci[c]]], color="orange", lw=max(7 * k, 3), alpha=0.8)
        for i in wtr.query(box):
            draw(ax, [wg[i]], color={"surface": "#31a354", "bridge": "#08519c", "tunnel": "#7a0177"}[wgr[i]], lw=1.2, ls=":" if wgr[i] == "tunnel" else "-")
        if "barrier" in btr: draw(ax, bar["barrier"][btr["barrier"].query(box)], color="red", lw=1.5)
        if "rail" in btr: draw(ax, bar["rail"][btr["rail"].query(box)], color="black", lw=2, ls="-.")
        nx_, ny_ = wm[n]; g = de.geom_m.values[ci[c]]; p = shapely.line_interpolate_point(g, shapely.line_locate_point(g, shapely.Point(nx_, ny_)))
        ax.plot([cx, nx_], [cy, ny_], color="magenta", lw=2.5); ax.plot([p.x, nx_], [p.y, ny_], color="cyan", lw=1.5, ls="--")
        ms = 1.0 if view == "local" else 0.7
        ax.plot(cx, cy, "*", color="darkorange", ms=16 * ms, mec="k"); ax.plot(nx_, ny_, "o", color="lime", ms=9 * ms, mec="k"); ax.plot(p.x, p.y, "x", color="k", ms=9 * ms)
        if view == "context":
            ax.add_patch(plt.Rectangle((cx - 25, cy - 25), 50, 50, fill=False, ec="k", lw=0.8, ls=":"))
        L = SCALE_BAR[view]; x0, y0 = cx - 0.92 * H, cy - 0.92 * H
        ax.plot([x0, x0 + L], [y0, y0], color="k", lw=3, solid_capstyle="butt"); ax.text(x0 + L / 2, y0 + 0.03 * H, f"{L} m", ha="center", va="bottom", fontsize=11)
        ax.annotate("N", xy=(cx + 0.9 * H, cy + 0.9 * H), xytext=(cx + 0.9 * H, cy + 0.72 * H), ha="center", fontsize=11, arrowprops=dict(arrowstyle="->", lw=1.5))
        ax.set_xlim(cx - H, cx + H); ax.set_ylim(cy - H, cy + H); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        fig.tight_layout(); fig.savefig(path, dpi=110, metadata={"Software": None}); plt.close(fig)
        return p

    cases, man, rnd = [], [], []
    src_csv_sha = fsha(SOURCE_CSV)
    for d, row_i in enumerate(order, start=1):
        r = src.iloc[row_i]; c, n = int(r.cand), int(r.node); label = f"Case {d:03d}"
        panel_files, panel_sha = {}, {}
        for v in VIEWS:
            fn = f"case_{d:03d}_{v}.png"; p = render(c, n, v, f"{PANELS}/{fn}")
            panel_files[v] = fn; panel_sha[v] = fsha(f"{PANELS}/{fn}")
        seg_wkt = shapely.to_wkt(de.geom_m.values[ci[c]], rounding_precision=3)
        node_xy = tuple(np.round(wm[n], 3)); mid_xy = tuple(np.round(cand_m[c], 3))
        geom = json.dumps({"segment_m": seg_wkt, "midpoint_m": mid_xy, "node_m": node_xy, "nearest_on_segment_m": (round(p.x, 3), round(p.y, 3))}, sort_keys=True)
        rev = sha((geom + panel_sha["local"] + panel_sha["context"]).encode())[:16]
        cases.append({"display_order": d, "case_label": label, "panels": panel_files, "artifact_revision": rev})
        mon, idx = str(r.map_panel).split("#")
        man.append({"case_id": r.audit_id, "blinded_case": label, "display_order": d, "cand_index": c, "walk_node_index": n, "candidate_segment": r.useg,
                    "source_lon": r.cand_lon, "source_lat": r.cand_lat, "attachment_lon": r.node_lon, "attachment_lat": r.node_lat,
                    "rebuilt_source_lon": float(cand.mx.iloc[c]), "rebuilt_source_lat": float(cand.my.iloc[c]),
                    "rebuilt_attachment_lon": float(X[ids[n]][0]), "rebuilt_attachment_lat": float(X[ids[n]][1]),
                    "geometry_sha256": sha(geom.encode()), "panel_local_file": panel_files["local"], "panel_local_sha256": panel_sha["local"],
                    "panel_context_file": panel_files["context"], "panel_context_sha256": panel_sha["context"], "artifact_revision": rev,
                    "source_csv": "sg_gate25/SG_GATE25_MANUAL_GEOMETRY_AUDIT.csv", "source_csv_sha256": src_csv_sha,
                    "source_panel": mon, "source_panel_index": int(idx), "source_panel_sha256": fsha(f"{ROOT}/{mon}")})
        rnd.append({"seed": SEED, "case_id": r.audit_id, "source_row": int(row_i), "display_order": d, "blinded_case": label})
    json.dump({"n_cases": N_CASES, "cases": cases}, open(f"{APP}/cases/cases.json", "w"), indent=1)
    pd.DataFrame(man).to_csv(f"{HERE}/HUMAN_AUDIT_CASE_MANIFEST.csv", index=False)
    pd.DataFrame(rnd).to_csv(f"{HERE}/HUMAN_AUDIT_RANDOMIZATION.csv", index=False)
    print("cases", len(cases))

if __name__ == "__main__":
    main()
