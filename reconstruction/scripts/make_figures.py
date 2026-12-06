#!/usr/bin/env python3
"""Figures for the reconstructed manuscript; every plotted value is read from
analysis/manuscript_reconstruction_canonical_results.json."""
import os, json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
OUT = os.environ.get("FIG_OUT", f"{ROOT}/reconstruction/figures")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"],
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": int(os.environ.get("FIG_DPI", "300")),
                     "figure.facecolor": "white"})
R = REG["radii_m"]; x = np.arange(len(R))
T, N, S = REG["tokyo"]["by_radius"], REG["nyc"]["by_radius"], REG["singapore"]["by_radius"]
C = {"sel": "#1b4f72", "theory": "#b03a2e", "null": "#7f8c8d", "rand": "#a6acaf", "nm": "#d68910", "road": "#239b56"}

def save(fig, name):
    fig.savefig(f"{OUT}/{name}.png", bbox_inches="tight"); plt.close(fig)

# Figure 1: evidential hierarchy and city roles
fig, ax = plt.subplots(figsize=(7.0, 4.4)); ax.axis("off"); ax.set_xlim(0, 10.7); ax.set_ylim(0, 6.6)
levels = [("Level 0", "Representation and computational correctness", "all cities; semantic code audit, clean-clone reproduction"),
          ("Level 1", "Self-optimization: selector improves its own score", "Tokyo, NYC, Singapore (expected by construction)"),
          ("Level 2", "Search-space null: gain beyond k/(k+1) and permuted scores", "Tokyo (primary case); NYC"),
          ("Level 3", "Internal structure: components, kernels, ablations", "Tokyo"),
          ("Level 4", "Independent outcome validation", "NYC realized pickups; Singapore vacant-taxi supply"),
          ("Level 5", "Operational or causal validity", "not established")]
for i, (lv, name, city) in enumerate(levels):
    y = 0.25 + i * 1.05
    face = "#f2f3f4" if i < 4 else ("#d6eaf8" if i == 4 else "#fdedec")
    ax.add_patch(FancyBboxPatch((0.1, y), 9.8, 0.85, boxstyle="round,pad=0.02", fc=face, ec="#566573", lw=0.8))
    ax.text(0.3, y + 0.55, lv, weight="bold", va="center"); ax.text(1.5, y + 0.55, name, va="center")
    ax.text(1.5, y + 0.22, city, va="center", style="italic", color="#34495e", fontsize=8)
ax.annotate("", xy=(10.3, 6.25), xytext=(10.3, 0.4), arrowprops=dict(arrowstyle="->", color="#566573", lw=1.0))
ax.text(10.55, 3.3, "stronger evidential claim", rotation=90, va="center", ha="center", fontsize=8, color="#566573")
save(fig, "fig1_evidence_hierarchy")

# Figure 2: Tokyo self-improvement against theory and permutation null
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
obs = [T[str(r)]["self_improve"] for r in R]; lo = [T[str(r)]["self_improve_ci"][0] for r in R]; hi = [T[str(r)]["self_improve_ci"][1] for r in R]
th = [T[str(r)]["theory_k_over_k1"] for r in R]
axs[0].errorbar(x, obs, yerr=[np.subtract(obs, lo), np.subtract(hi, obs)], fmt="o-", color=C["sel"], label="Observed (frozen COMB)", capsize=3)
axs[0].plot(x, th, "s--", color=C["theory"], label="Zero-order k/(k+1)")
for s, mk in [("weekday_17", "^"), ("weekend_23", "v")]:
    axs[0].plot(x, [T[str(r)]["perm"][s]["null_frac"] for r in R], mk + ":", color=C["null"], label=f"Permutation null ({s.replace('_', ' ')}:00)")
axs[0].set_xticks(x, [f"{r} m" for r in R]); axs[0].set_ylabel("Share of origins with proxy gain > 0"); axs[0].set_xlabel("Search radius")
axs[0].legend(fontsize=7, frameon=False); axs[0].set_title("(a) Probability of self-improvement", loc="left", fontsize=9)
w = 0.35
for j, s in enumerate(["weekday_17", "weekend_23"]):
    axs[1].bar(x - w / 2 + j * w / 2, [T[str(r)]["perm"][s]["obs_gain"] for r in R], w / 2, color=C["sel"], alpha=1 - 0.4 * j,
               label=f"Observed ({s.replace('_', ' ')}:00)")
    axs[1].bar(x + w / 2 + j * w / 2 - w / 4, [T[str(r)]["perm"][s]["null_gain"] for r in R], w / 2, color=C["null"], alpha=1 - 0.4 * j,
               label=f"Permutation null ({s.replace('_', ' ')}:00)")
axs[1].set_xticks(x, [f"{r} m" for r in R]); axs[1].set_ylabel("Mean proxy gain (SD units)"); axs[1].set_xlabel("Search radius")
axs[1].legend(fontsize=7, frameon=False); axs[1].set_title("(b) Magnitude of self-improvement", loc="left", fontsize=9)
fig.tight_layout(); save(fig, "fig2_tokyo_search_space")

# Figure 3: independent outcome validation, cities in separate panels (no pooling)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True)
def ext(ax, net, ci, rnd, nullm, nullhi, title, nulllab):
    ax.errorbar(x, net, yerr=[np.subtract(net, [c[0] for c in ci]), np.subtract([c[1] for c in ci], net)], fmt="o-", color=C["sel"], capsize=3, label="Frozen selector")
    ax.plot(x, rnd, "d--", color=C["rand"], label="Random feasible choice")
    ax.fill_between(x, nullm, nullhi, color=C["null"], alpha=0.3, label=nulllab)
    ax.axhline(0, color="k", lw=0.6); ax.set_xticks(x, [f"{r} m" for r in R]); ax.set_xlabel("Search radius")
    ax.set_title(title, loc="left", fontsize=9); ax.legend(fontsize=7, frameon=False, loc="upper left")
ext(axs[0], [N[str(r)]["net_improve"] for r in R], [N[str(r)]["net_improve_ci"] for r in R], [N[str(r)]["random_net"] for r in R],
    [N[str(r)]["perm_net_q"][0] for r in R], [N[str(r)]["perm_net_q"][1] for r in R], "(a) NYC: realized pickup intensity", "Permuted-score null (central 95%)")
ext(axs[1], [S[str(r)]["net"] for r in R], [S[str(r)]["net_ci"] for r in R], [S[str(r)]["random_net"] for r in R],
    [S[str(r)]["perm_global"]["null_mean"] for r in R], [S[str(r)]["perm_global"]["null_p95"] for r in R], "(b) Singapore: vacant-taxi supply", "Permuted-score null (mean to 95th pct.)")
axs[0].set_ylabel("Net improvement, P(better) - P(worse)")
fig.tight_layout(); save(fig, "fig3_external_validation")

# Figure 4: distance frontier (selected walking distance, not search radius)
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.8), sharey=True)
for ax, net, walk, stay, title in [
        (axs[0], [N[str(r)]["net_improve"] for r in R], [N[str(r)]["walk_m_mean"] for r in R], [N[str(r)]["stay_share"] for r in R], "(a) NYC"),
        (axs[1], [S[str(r)]["net"] for r in R], [S[str(r)]["mean_walk_m"] for r in R], [S[str(r)]["stay_fraction"] for r in R], "(b) Singapore")]:
    ax.plot(walk, net, "o-", color=C["sel"])
    for r, wv, nv, sv in zip(R, walk, net, stay):
        ax.annotate(f"{r} m radius\nstay {sv:.0%}", (wv, nv), textcoords="offset points", xytext=(4, -16), fontsize=7)
    ax.set_xlabel("Mean selected walking distance (m), stays included"); ax.set_title(title, loc="left", fontsize=9)
    ax.set_xlim(0, max(walk) * 1.25); ax.set_ylim(min(net) - 0.07, max(net) + 0.04)
axs[0].set_ylabel("Net improvement")
fig.tight_layout(); save(fig, "fig6_distance_frontier")

# Figure 5: comparison with simple and null selectors
fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9), sharey=True)
w = 0.2
def bars(ax, series, title):
    for j, (lab, vals, col) in enumerate(series):
        ax.bar(x + (j - (len(series) - 1) / 2) * w, vals, w, label=lab, color=col)
    ax.axhline(0, color="k", lw=0.6); ax.set_xticks(x, [f"{r} m" for r in R]); ax.set_xlabel("Search radius")
    ax.set_title(title, loc="left", fontsize=9); ax.legend(fontsize=7, frameon=False, loc="upper left")
bars(axs[0], [("Frozen selector", [N[str(r)]["net_improve"] for r in R], C["sel"]),
              ("Nearest major road", [N[str(r)]["nm_net"] for r in R], C["nm"]),
              ("Random feasible", [N[str(r)]["random_net"] for r in R], C["rand"]),
              ("Permutation mean", [N[str(r)]["perm_net_mean"] for r in R], C["null"])], "(a) NYC")
bars(axs[1], [("Frozen selector", [S[str(r)]["net"] for r in R], C["sel"]),
              ("Road class only", [S[str(r)]["ROAD_net"] for r in R], C["road"]),
              ("Nearest major road", [S[str(r)]["nearest_major_net"] for r in R], C["nm"]),
              ("Random feasible", [S[str(r)]["random_net"] for r in R], C["rand"])], "(b) Singapore")
axs[0].set_ylabel("Net improvement")
fig.tight_layout(); save(fig, "fig4_heuristics_nulls")

# Figure 6: representation robustness
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True)
for tol, v in REG["nyc"]["tolerance_net"].items():
    axs[0].plot(x, v, "o-", lw=1.8 if tol == str(REG["nyc"]["primary_tolerance_m"]) else 0.8, label=f"{tol} m", ms=3)
axs[0].set_title("(a) NYC: attachment tolerance", loc="left", fontsize=9)
for d, v in REG["nyc"]["densification_net_stay"].items():
    axs[1].plot(x, v, "o-", lw=1.8 if d == "10" else 0.8, label="none" if d == "0" else f"{d} m", ms=3)
axs[1].set_title("(b) NYC: walk-graph densification", loc="left", fontsize=9)
lab = {"repaired_tol10": "repaired, 10 m", "repaired_primary": "repaired, 15 m", "repaired_tol25": "repaired, 25 m", "repaired_H0_no_named_road": "repaired, no CBD rule"}
for k, v in REG["singapore"]["tolerance_net"].items():
    axs[2].plot(x, v, "o-", lw=1.8 if k == "repaired_primary" else 0.8, label=lab[k], ms=3)
axs[2].plot(x, [REG["singapore"]["gate2_original"][str(r)]["net"] for r in R], "x:", color="k", lw=0.8, label=os.environ.get("FIG_UNREPAIRED_LABEL", "unrepaired (superseded)"))
axs[2].set_title("(c) Singapore: geometry", loc="left", fontsize=9)
for ax in axs:
    ax.set_xticks(x, [f"{r}" for r in R]); ax.set_xlabel("Search radius (m)"); ax.axhline(0, color="k", lw=0.5); ax.legend(fontsize=6, frameon=False)
axs[0].set_ylabel("Net improvement")
fig.tight_layout(); save(fig, "fig5_representation_robustness")
print(sorted(os.listdir(OUT)))
