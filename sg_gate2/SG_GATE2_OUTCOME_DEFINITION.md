# SG Gate 2 — Outcome definition (fixed before analysis)

Available-taxi points: GeoJSON MultiPoint coordinates (lon, lat; WGS84) of each snapshot, projected to SVY21 (EPSG:3414). No point is tracked over time (no vehicle ID).

Primary outcome (mean aggregation; the median over snapshots is a sensitivity only): for each complete day × anchor-hour block, the mean over its valid snapshots of #{available taxis within 100 m (Euclidean) of the midpoint of segment x}; A_100(x, p) = mean of those block surfaces over the days of period p (weekday/weekend × hour, 10 frozen periods). Block diagnostics recorded: median, SD, min, max, CV and the number of valid snapshots.

ΔA = A(j*, p) − A(o, p) for origin o, selected j* in J_r(o). Primary endpoint P[ΔA > 0]; also P[ΔA < 0], zero share, net improvement, mean, median.

Secondary outcomes:
1. Nearest available taxi distance: median over snapshots of the distance from the midpoint to the nearest available taxi; improvement = decrease.
2. Edge-attached density: points snapped to the nearest drive edge within 15 m, mean count per hour per 100 m (NYC-style per-segment intensity).

Interpretation: vacant hireable taxis nearby, as reported by operators. It does not measure demand, waiting time, or hail success.
