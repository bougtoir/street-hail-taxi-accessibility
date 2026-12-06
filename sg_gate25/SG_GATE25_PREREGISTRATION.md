# SG Gate 2.5 — Pre-registration of repair, feasibility and decision rules

Committed before any repaired supply outcome is computed. The Gate 2 outcome itself (SG_GATE2_OUTCOME_DEFINITION.md) and the Gate 2 results are already known to the analyst; this is disclosed, and the rules below were chosen from the outcome-blind geometry audit only.

**Inputs frozen.** Gate 2 segments, proxy scores, origin sample, snapshots, blocks, calendar, bootstrap (crossed day × origin, B = 2,000, seed 20261130). Repaired selections and permutations: `data/processed/sg_gate25/sel25_*.npz`, `perm_*.npy`, `permzone_*.npy`, hashes in `selection_manifest_sg25.json` (committed with this file).

**Primary repaired analysis.** T = 15 m, hail set H, barrier-aware access, stay option, 100 m midpoint buffer, mean of hourly blocks, 28 primary days.

**Secondary analyses (all fixed now).** T = 10/25 m; H0 (no named-road condition); common sample (origins attached in both Gate 2 T = 15 and repaired T = 15/H; both representations evaluated on it); failure subsets (origins whose Gate 2 primary selections used only plausible links vs at least one Gate-2-flagged link) — descriptive only; selected-location stability; pedestrian route audit of every selected pair; random, global and within-subzone permutation, nearest-major-road and ROAD-only controls on the repaired sets; contrasts COMB − random / − nearest major / − ROAD by bootstrap.

**Criteria.**
- C1 mechanism diagnosed: manual audit gives the Gate 2 flag's true-positive rate and dominant categories.
- C2 repair justified: the repaired rule rejects ≥ 90 % of audited true-invalid links (in-sample, disclosed).
- C3 pedestrian feasibility: every repaired selected pair has a network route and rule-valid access links.
- C4 hail feasibility: every repaired selected destination is in H.
- C5 supply validation survives: repaired primary net-improvement 95 % CI > 0 at all four radii and COMB beats random and both permutation nulls (p < 0.05) at ≥ 3 radii (Gate 2 rule).
- C6 common sample agrees: on the common sample, net CI > 0 at all four radii under both representations.
- C7 controls inferior: COMB − random CI > 0 at all four radii.
- C8 clean reproduction passes.
- C9 no FATAL hostile-review issue.

**Decision.** `SINGAPORE GATE 2.5 GO` iff C1–C9 hold. `SINGAPORE GATE 2.5 NO-GO` if the repaired primary net CI fails to exclude 0 at ≥ 2 radii, or no permutation null is beaten at any radius, or a FATAL issue is found. Otherwise `SINGAPORE GATE 2.5 PARTIAL GO`. Tolerance sensitivity is classified with the Gate 2 rule (STABLE / MODERATELY SENSITIVE / UNSTABLE) and reported, not gating. COMB − ROAD and COMB − nearest-major are reported without a superiority requirement.

`MANUSCRIPT RECONSTRUCTION — GO` iff Gate 2.5 is GO; otherwise `MANUSCRIPT RECONSTRUCTION — HOLD`.
