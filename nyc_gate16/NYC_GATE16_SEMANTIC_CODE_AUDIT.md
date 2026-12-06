# NYC Gate 1.6 — Semantic code audit

All automated checks pass: **True**.

| Item | Implementation | Check |
|---|---|---|
| Units | metres throughout; tolerance, radii and network lengths in m | `candidate_leg_le_T`, `radius_ok_*` |
| CRS | links in a local equirectangular frame (lat0 = 40.76°); TLC snapping in EPSG:32618 | max relative error vs UTM 0.004 |
| Euclidean vs network | T is a Euclidean link length; radius r is a Dijkstra walk length to the attaching node (link length not added, as in Tokyo / Gate 1.5) | independent Dijkstra recomputation, max error 0.0 / 0.0 m at 10 / 50 m |
| Object types | origins and candidates are directed hail-feasible drive segments (midpoints); outcome per undirected `useg` | `chosen_all_hail_ok` |
| Nearest neighbour | origin: nearest walk node; candidate: all nodes ≤ T, min network distance; TLC: nearest edge ≤ T_y | T = 25 m reproduces the Gate 1.5 arrays bit-for-bit |
| Unmatched | origins beyond T excluded and counted (`attached`), never resampled; candidates beyond T absent; TLC beyond T_y dropped and counted | `attached_iff_origin_attach_le_T`, `unattached_excluded` |
| Ties | lexicographic (distance, query order); TLC first match | deterministic (bit-identical reproduction) |
| Barriers | not filtered (frozen rule); audited separately | geometric plausibility audit |
| Road class | candidates `hail_ok` only; nearest-major-road = w_road = 1 | `nm_major_*`, `chosen_all_hail_ok` |
| Stay option | origin prepended at distance 0 for every attached origin | `stay_option_exists_for_attached`; P_zero ≥ stay share |
| Candidate radius | D ≤ r on the stay-inclusive arrays | `radius_ok_*`, `nm_in_set_*`, `perm_in_set_*` |
| Outcome assignment | thresholded stored snaps; T_y = 50 / 25 reproduce Gate 1 counts | `outcome_counts_reproduce_gate1` |

Per-tolerance boolean checks (all tolerances): {'stay_option_exists_for_attached': True, 'unattached_excluded': True, 'attached_iff_origin_attach_le_T': True, 'radius_ok_100': True, 'nm_in_set_100': True, 'nm_major_100': True, 'perm_in_set_100': True, 'radius_ok_200': True, 'nm_in_set_200': True, 'nm_major_200': True, 'perm_in_set_200': True, 'radius_ok_300': True, 'nm_in_set_300': True, 'nm_major_300': True, 'perm_in_set_300': True, 'radius_ok_500': True, 'nm_in_set_500': True, 'nm_major_500': True, 'perm_in_set_500': True, 'chosen_all_hail_ok': True, 'candidate_leg_le_T': True}

| Global check | Value |
|---|---|
| T25_reproduces_gate15_primary.E | True |
| T25_reproduces_gate15_primary.D | True |
| T25_reproduces_gate15_primary.J_stay | True |
| T25_reproduces_gate15_primary.Dj_stay | True |
| T25_reproduces_gate15_primary.NM_stay | True |
| T25_reproduces_gate15_primary.k_alt | True |
| T25_reproduces_gate15_primary.origin_in_C | True |
| T25_permutations_equal_gate15 | True |
| crs_local_vs_utm.max_rel_err | 0.0042835603544435505 |
| crs_local_vs_utm.max_abs_err_m_within_100m | 0.3460581868718293 |
| network_distance_check.10.n_pairs | 150 |
| network_distance_check.10.max_abs_err_m | 0.0 |
| network_distance_check.50.n_pairs | 150 |
| network_distance_check.50.max_abs_err_m | 0.0 |
| outcome_refs_in_selector_code.select_gate16.py | [] |
| outcome_refs_in_selector_code.common16.py | [] |
| outcome_refs_in_selector_code.decide_primary_gate16.py | [] |
| stay_implies_zero_dY | True |
| outcome_counts_reproduce_gate1.n50 | True |
| outcome_counts_reproduce_gate1.n25 | True |
| all_checks_pass | True |
