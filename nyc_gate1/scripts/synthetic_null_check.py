#!/usr/bin/env python3
"""Code check with a synthetic outcome (no TLC data): Poisson pickups with rate proportional to segment length,
independent of every proxy. A correct pipeline must return NOT VALIDATED and permutation p-values that are
not systematically small. Writes nyc_gate1/NYC_GATE1_SYNTHETIC_NULL_CHECK.json; temporary files are removed."""
import os, sys, json, subprocess, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = f"{ROOT}/data/processed/nyc_gate1"
s = pd.read_parquet(f"{P}/segments_nyc.parquet").drop_duplicates("useg"); u = s.useg.to_numpy()
L = np.maximum(s.length.to_numpy(), 25) / 100; rng = np.random.default_rng(1); rows = []
for d in [f"2016-06-{d:02d}" for d in range(1, 31)]:
    for h in [8, 13, 17, 21, 23]:
        n = rng.poisson(2 * L); rows.append(pd.DataFrame({"useg": u, "date": d, "hour": h, "n50": n, "n25": np.round(n * 0.7)}))
c = pd.concat(rows); c = c[c.n50 > 0]; c.to_parquet(f"{P}/counts_SYNTH.parquet")
k = c.rename(columns={"n50": "k"})[["useg", "date", "hour", "k"]]
pd.concat([k.assign(sigma=50.0), k.assign(sigma=100.0)]).to_parquet(f"{P}/kernel_SYNTH.parquet")
json.dump({"synthetic": True}, open(f"{P}/outcome_SYNTH_cleaning.json", "w"))
tmp = f"{P}/_synth_canon.json"
subprocess.run([sys.executable, f"{ROOT}/nyc_gate1/scripts/evaluate_nyc.py"], check=True,
               env={**os.environ, "MONTH": "SYNTH", "CANON_OUT": tmp, "FRONTIER_OUT": f"{P}/_synth_frontier.csv"})
r = json.load(open(tmp))
out = {"classification": r["primary"]["evidential_classification"], "criteria": r["primary"]["criteria"],
       "COMB": {k: {m: r["specs"][f"COMB_{k}"][m] for m in ["P_improve", "P_worse", "net_improve"]} for k in ["100", "200", "300", "500"]},
       "nulls": {kind: {k: {m: v[m] for m in ["null_mean", "obs", "p_one_sided", "net_null_mean", "net_obs", "net_p_one_sided"]}
                        for k, v in r["nulls"][kind].items()} for kind in ["global", "band"]}}
json.dump(out, open(f"{ROOT}/nyc_gate1/NYC_GATE1_SYNTHETIC_NULL_CHECK.json", "w"), indent=1)
for f in ["counts_SYNTH.parquet", "kernel_SYNTH.parquet", "outcome_SYNTH_cleaning.json", "_synth_canon.json", "_synth_frontier.csv"]:
    os.remove(f"{P}/{f}")
print(json.dumps(out, indent=1))
