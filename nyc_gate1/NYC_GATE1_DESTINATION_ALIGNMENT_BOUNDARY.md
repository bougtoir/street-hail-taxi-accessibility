# NYC Gate 1 — Destination-alignment boundary

TLC yellow records contain the pickup point j and the drop-off point d. They do **not** contain the pedestrian origin o where the traveller stood before walking to j, or whether the traveller walked at all.

Therefore Gate 1:
- does **not** claim observed passenger detours;
- does **not** claim observed destination-aligned walking;
- does **not** compute any observed detour D_j or directional penalty P_j, because both require an independently known origin o.

Allowed (not performed in Gate 1 unless stated in `NYC_GATE1_SIMULATION_NEED_DECISION.md`):
- descriptive destination geometry around observed pickups (e.g. drop-off bearing distributions by segment);
- hypothetical-origin simulation or synthetic origin perturbation;
- explicitly labelled counterfactual directional consistency.

Any such analysis must be labelled **SIMULATION / COUNTERFACTUAL** and kept out of the primary external-validation result. Gate 1's primary result uses only pickup locations and pickup times. Drop-off coordinates are read only for the cleaning rules (duration/distance validity), never for the outcome.
