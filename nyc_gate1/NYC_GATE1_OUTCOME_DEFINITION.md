# NYC Gate 1 — Outcome definition and analysis plan (pre-specified)

Fixed before any TLC trip record was loaded into an analysis script. The proxy selections were computed and SHA-256-locked by `nyc_gate1/scripts/select_nyc.py` → `data/processed/nyc_gate1/selection_manifest.json` without opening any TLC file. The outcome stage (`nyc_gate1/scripts/outcome_nyc.py`) and the evaluation stage (`nyc_gate1/scripts/evaluate_nyc.py`) only *read* those selections. This file is committed to git before the outcome stage runs.

## Data
NYC TLC 2016 Yellow Taxi Trip Data (NYC Open Data `uacg-pexx`, which keeps pickup longitude/latitude for January–June 2016). The windows are the frozen Tokyo period hours h ∈ {08, 13, 17, 21, 23} (pickup time in [h:00, h+1:00), local time), on every day of **June 2016**. Weekday = Mon–Fri, weekend = Sat–Sun. June 2016 has no US federal holiday. Replication month (secondary, single-month dependence): **April 2016**, same hours. It is used only if it is completely acquired.

## Primary outcome (exactly one)
For frozen period p = (day type, hour h) and hail-feasible directed segment e with undirected street segment u(e):

Y_p(e) = [number of cleaned pickups snapped to u(e) in hour h on June-2016 days of that day type] / [number of such days] / [max(length(u), 25 m) / 100 m]

The unit is **pickups per hour per 100 m of street**. Snapping assigns each cleaned pickup to the nearest undirected drive-edge geometry inside the study area (all drive classes, including non-hail-feasible ones, so that expressway pickups are not credited to adjacent streets), if that edge is within **50 m**. Pickups farther than 50 m from any drive edge are excluded and counted. Directed twins of a two-way street share Y, because GPS cannot identify the curb side reliably. This is the finest granularity that TLC GPS supports with street-network semantics.

## Primary estimand
For each origin o (2,000 outcome-independent hail-feasible segments, seed 42) and frozen radius r ∈ {100, 200, 300, 500} m, j*(r) is the candidate that maximises the **COMB** (frozen A_C) score within walking distance r. This is the full frozen model and the one used for Tokyo's primary permutation null.

ΔY_p(r) = Y_p(j*(r)) − Y_p(o).    Primary endpoint: **P[ΔY > 0]**, pooled over origins × the 10 frozen periods (equal weight per origin-period).

Secondary endpoints: P[ΔY < 0]; net improvement N = P[ΔY>0] − P[ΔY<0]; mean and median ΔY; standardized ΔY (ΔY / SD of Y_p over hail-feasible segments); paired effect size d_z on origin-mean ΔY; Wilcoxon signed-rank on origin-mean ΔY.

## Comparators
- **C0 no relocation**: ΔY = 0 by construction. N and its CI test improvement against staying.
- **C1 global permutation null** (500): COMB scores permuted over hail-feasible candidates, j* re-chosen, observed Y re-evaluated. One-sided p = (1 + #{null ≥ observed}) / 501.
- **C2 coarse-geography permutation null** (500): permutation within 5 equal-count bands along the Manhattan axis (analogue of Tokyo's within-ward null).
- **C3 nearest-major-road heuristic**: the nearest (walking distance) segment with w_road = 1 within r. Paired contrast Y(j*) − Y(nm) on origin-periods where nm exists, and P[Y(j*) > Y(nm)].
- **C4 random reachable candidate**: exact expectation of P[Y_j > Y_o] over all reachable candidates (no RNG).
- Analytical search-space null: k/(k+1) with k = number of reachable alternatives; reported with the observed proxy self-improvement P[G > 0] (`NYC_GATE1_ANALYTICAL_NULL.md`).

## Uncertainty
95% intervals from an origin-clustered bootstrap (5,000 replicates, resampling origins with all their periods). Outcome-sampling uncertainty comes from a day-block bootstrap (200 replicates, resampling days within day type and recomputing Y).

## Pre-specified evidential classification (primary selector COMB, pooled periods)
- (i) net improvement N: 95% CI lower bound > 0;
- (ii) observed net improvement N = P[ΔY>0] − P[ΔY<0] exceeds both permutation nulls, one-sided p < 0.05 for C1 and for C2 (amendment A1);
- (iii) mean paired Y(j*) − Y(nm): 95% CI lower bound > 0.

**SUPPORT**: (i), (ii) and (iii) at all four radii. **PARTIAL SUPPORT**: (i) and (ii) hold at ≥ 1 radius, but SUPPORT is not met. **NOT VALIDATED**: (i) and (ii) do not both hold at any radius. No magnitude threshold is defined. Secondary specifications (ROAD, ATTR, PROXY), per-period results and sensitivities are reported and do not change the classification.

## Pre-specified sensitivities (secondary)
S1 count per segment (no length normalisation); S2 Gaussian kernel intensity at the segment midpoint, σ = 50 m (pickups/hour, Euclidean); S3 σ = 100 m; S4 snap tolerance 25 m; S5 literal Tokyo candidate-eligibility rule (no walk-graph densification); S6 split-half reliability (odd vs even June days); S7 replication month April 2016 (if complete). An NYC-local temporal profile is **outcome-informed**. If it is used, it is labelled as such and estimated on odd days, then evaluated on even days.

## Walking interpretation
Conventional walking speed 4.5 km/h (75 m/min): 100 m ≈ 1.3 min, 200 m ≈ 2.7 min, 300 m ≈ 4 min, 500 m ≈ 6.7 min. Pickup-intensity differences are **not** converted into waiting-time changes.

## Amendment A1 (made before any TLC outcome was evaluated)
Criterion (ii) originally tested P[ΔY>0] against the permutation nulls. A code check with a **synthetic** outcome (no TLC data; Poisson pickups with rate proportional to segment length and independent of every proxy; `nyc_gate1/scripts/synthetic_null_check.py`) showed that this statistic is biased. The permuted selectors pick tied candidates (directed twins and zero-count segments) at a different rate from the frozen selector. So permuted P[ΔY>0] is lower even when the proxy carries no information, and the permutation p-values were < 0.05 at 100–300 m under a true null. The net improvement N is symmetric under the null (E[N] = 0 for any outcome-independent selector), so (ii) now uses N. P[ΔY>0] remains the primary endpoint, and its permutation comparison is still reported. The result of the synthetic check is stored in `NYC_GATE1_SYNTHETIC_NULL_CHECK.json`. The amendment commit precedes the first evaluation on TLC data (see git history).
