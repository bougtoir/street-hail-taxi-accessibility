# SG Gate 2 — API completeness audit (rules: SG_GATE2_COMPLETENESS_RULE.md)

- Technically excluded snapshots: 0 ({"": 1800}).
- Complete blocks 150, incomplete 0 (complete by class: {"PUBLIC_HOLIDAY": 10, "WEEKDAY": 100, "WEEKEND": 40}).
- Anomaly candidates (retained): A1 count change > 25 % = 55; A2 grid Spearman < 0.6 = 225; A3 cell retention < 0.8 = 1646; A4 frozen payload = 0; any flag, retained = 1649.
- Spatial pattern of A1 count shocks: {"diffuse": 52, "near-uniform": 3}.
- Median relative 5-min count change 0.049; median grid Spearman vs previous snapshot 0.690; median occupied-cell retention 0.710.
- Sensitivity excluding all flagged snapshots: class NOT EVALUABLE.

Interpretation: count shocks are retained as measurement variation unless a technical criterion fails. Block means over 12 snapshots absorb them; the anomaly-excluded sensitivity shows whether they matter.
