# NYC Gate 1 — Simulation need decision

**SIMULATION NOT YET REQUIRED**

Reasons:
1. The question that theory would answer (how much of the improvement is generic search-space gain) is answered empirically on the observed surface: an exact random-candidate benchmark and 500 + 500 permuted-score selectors (ANALYTICAL_NULL).
2. The open issues are empirical, not theoretical: the candidate-eligibility port (S5), proxy versus nearest-major-road at short radii, and single-month dependence. Each needs data or a design decision, not a generative model.
3. Destination alignment cannot be observed with TLC. A hypothetical-origin simulation would only show the model's own assumptions, labelled SIMULATION / COUNTERFACTUAL. It is not needed to interpret Gate 1.
Trigger for revisiting: if a second validation (other months or Singapore supply) gives a radius frontier that disagrees with NYC, a simulation over candidate-set size × spatial correlation length becomes useful to explain the disagreement.
