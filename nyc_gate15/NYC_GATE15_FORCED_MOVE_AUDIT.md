# NYC Gate 1.5 — Forced-move artifact (literal graph, no stay option = Gate 1 literal sensitivity)

- "Forced" means that the origin is absent from C_r(o) and the optimizer relocates.
- "All moves worse" means that every available candidate has lower observed Y than the origin.
- Shares are of evaluable origin-periods, i.e. those with at least one candidate (literal, no stay). Shares of all origin-periods are given in brackets.

| radius | origin absent (origins) | forced | forced & proxy-worse | forced & all moves worse (n) | mean dY forced | mean dY forced & all worse | net | origin in C | net | origin absent |
|---|---|---|---|---|---|---|---|---|
| 100 m | 0.769 | 0.591 [0.333] | 0.267 | 0.266 [0.150] (n=2996) | -0.443 | -3.022 | 0.092 | -0.145 |
| 200 m | 0.769 | 0.704 [0.549] | 0.234 | 0.268 [0.209] (n=4182) | -0.383 | -3.403 | 0.133 | -0.091 |
| 300 m | 0.769 | 0.742 [0.661] | 0.177 | 0.224 [0.200] (n=4005) | -0.281 | -4.147 | 0.159 | -0.037 |
| 500 m | 0.769 | 0.764 [0.748] | 0.098 | 0.146 [0.142] (n=2847) | 0.064 | -5.322 | 0.258 | 0.037 |

Net improvement under the literal graph without vs with the stay option: 100 m -0.048 → 0.036; 200 m -0.025 → 0.067; 300 m 0.014 → 0.092; 500 m 0.089 → 0.129.
Under the primary 10 m graph: 100 m 0.215 → 0.213; 200 m 0.328 → 0.327; 300 m 0.382 → 0.381; 500 m 0.439 → 0.439.

**Interpretation**
- The forced-move artifact explains the negative literal-rule sign: with the stay option, the literal net improvement is positive at every radius.
- It does not explain the gap between the literal graph and the densified graphs.
- That gap is a candidate-representation effect: the literal graph attaches to only a fraction of segments (see the topology audit).
