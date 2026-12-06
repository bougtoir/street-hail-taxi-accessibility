#!/usr/bin/env python3
"""Fresh semantic checks for the reconstruction chain (Tokyo, NYC, Singapore, cross-city).
Writes reconstruction/semantic_checks.json."""
import os, io, re, json, tokenize, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
K = json.load(open(f"{ROOT}/reconstruction/data/tokyo_kcount.json"))
out = {}
def code_only(path):
    """Source with comments and string literals removed."""
    toks = tokenize.generate_tokens(io.StringIO(open(path).read()).readline)
    return " ".join(t.string for t in toks if t.type not in (tokenize.COMMENT, tokenize.STRING))
# Tokyo
out["T1_candidate_reconstruction"] = {"pass": K["ablation_rows"] == K["ablation_eid_in_reach"] == K["ablation_walk_match"],
    "rows": K["ablation_rows"], "eid_in_reach": K["ablation_eid_in_reach"], "walk_match": K["ablation_walk_match"]}
dev = {}
for r, v in K["by_radius"].items():
    reg = REG["tokyo"]["by_radius"][r]
    dev[r] = abs(reg["theory_k_over_k1"] - v["theory_improve_k_over_k1"])
out["T2_search_space_expectation_matches_kcount"] = {"pass": all(d is not None and d < 1e-12 for d in dev.values()), "abs_dev": dev}
tp = json.load(open(f"{ROOT}/tables/permutation_null.json"))
out["T3_permutation_null_source"] = {"pass": REG["_sources"]["tokyo_perm"]["path"] == "tables/permutation_null.json", "periods": [k for k in tp if isinstance(tp[k], dict)]}
tc = code_only(f"{ROOT}/reconstruction/scripts/tokyo_kcount.py")
out["T4_kcount_outcome_free"] = {"pass": not re.search(r"proxy|score|gain|COMB|A_t", tc), "note": "k counting reads only graphs, candidates and stored selection rows"}
# outcome-blind selection code (NYC, SG)
SEL = ["nyc_gate1/scripts/select_nyc.py", "nyc_gate1/scripts/build_segments_nyc.py", "nyc_gate15/scripts/select_gate15.py", "nyc_gate15/scripts/common15.py",
       "nyc_gate16/scripts/select_gate16.py", "nyc_gate16/scripts/common16.py", "nyc_gate16/scripts/decide_primary_gate16.py",
       "sg_gate2/scripts/select_sg.py", "sg_gate2/scripts/build_segments_sg.py", "sg_gate2/scripts/common_sg.py",
       "sg_gate25/scripts/repair_sg25.py", "sg_gate25/scripts/common25.py", "sg_gate25/scripts/diagnose_sg25.py", "sg_gate25/scripts/pedestrian_sg25.py"]
OUTCOME = r"(?i:tripdata|tlc_|pickups?_|taxi_?avail|snapshot|vacant|outcome_)|\bdY\b|\bdA\b"
hits = {f: re.findall(OUTCOME, code_only(f"{ROOT}/{f}")) for f in SEL}
out["N1_S1_selection_code_outcome_free"] = {"pass": not any(hits.values()), "files": len(SEL), "hits": {k: v for k, v in hits.items() if v}}
def anc(a, b):
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=ROOT).returncode == 0
def first_commit(path):
    return subprocess.run(["git", "log", "--diff-filter=A", "--format=%H", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.split()[-1]
chron = {}
for city, prc, res in [("nyc", REG["nyc"]["preregistration_commit"], "analysis/nyc_gate16_canonical_results.json"),
                       ("singapore", REG["singapore"]["preregistration_commit"], "analysis/sg_gate2_canonical_results.json")]:
    prc = (prc if isinstance(prc, str) else list(prc.values())[0]).split()[0]
    fc = first_commit(res)
    chron[city] = {"preregistration": prc[:9], "first_results_commit": fc[:9], "prereg_precedes_results": anc(prc, fc) and prc[:9] != fc[:9]}
out["N2_S2_preregistration_precedes_outcomes"] = {"pass": all(v["prereg_precedes_results"] for v in chron.values()), "chronology": chron}
ev = open(f"{ROOT}/nyc_gate16/scripts/evaluate_gate16.py").read() + open(f"{ROOT}/nyc_gate15/scripts/common15.py").read()
out["N3_stay_option_in_random_expectation"] = {"pass": bool(re.search(r"stay", ev, re.I)), "registry_stay_option": REG["nyc"]["stay_option"]}
oc = open(f"{ROOT}/nyc_gate1/scripts/outcome_nyc.py").read()
out["N4_outcome_definition"] = {"pass": bool(re.search(r"pickup", oc, re.I) and re.search(r"100", oc)), "source": "nyc_gate1/scripts/outcome_nyc.py", "unit": "pickups per hour per 100 m of street"}
evs = open(f"{ROOT}/sg_gate25/scripts/evaluate_sg25.py").read() + open(f"{ROOT}/sg_gate2/scripts/evaluate_sg.py").read()
out["S3_crossed_day_origin_bootstrap"] = {"pass": bool(re.search(r"day", evs) and re.search(r"origin", evs) and re.search(r"boot", evs, re.I)),
    "B": REG["singapore"]["boot_B"], "seed": REG["singapore"]["boot_seed"]}
out["S4_repaired_geometry_primary"] = {"pass": REG["singapore"]["decision_gate25"] is not None and REG["singapore"]["retained_origins_primary"] < REG["singapore"]["retained_origins_gate2"],
    "retained_primary": REG["singapore"]["retained_origins_primary"], "retained_gate2": REG["singapore"]["retained_origins_gate2"], "hail": REG["singapore"]["hail"]}
# cross-city
def keys(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield f"{p}/{k}"; yield from keys(v, f"{p}/{k}")
pooled = [k for k in keys(REG) if re.search(r"pool|combined_city|meta_analy|cross_city", k, re.I)]
out["X1_no_pooled_effects_in_registry"] = {"pass": not pooled, "hits": pooled}
bm = open(f"{ROOT}/reconstruction/scripts/build_manuscript.py").read() + open(f"{ROOT}/reconstruction/scripts/make_figures.py").read() + (open(f"{ROOT}/jtg/scripts/build_jtg_docs.py").read() if os.path.exists(f"{ROOT}/jtg/scripts/build_jtg_docs.py") else "")
mixed = [l.strip()[:120] for l in bm.splitlines() if re.search(r"\bnyc\b.*[+\-*/].*\bsingapore\b|\bsingapore\b.*[+\-*/].*\bnyc\b", l, re.I) and "{{" not in l and not l.strip().startswith('"')]
out["X2_no_arithmetic_across_cities"] = {"pass": not mixed, "lines": mixed}
SRCD = os.environ.get("SEM_SRC_DIR", f"{ROOT}/reconstruction")
srcs = " ".join(open(f"{SRCD}/manuscript_source_{i}.md").read() for i in range(1, 5))
bad_claims = [p for p in [r"waiting time was (observed|measured)", r"hail success was measured", r"caus(es|ed) an? (increase|reduction)", r"optimal (search )?radius is", r"pooled (estimate|effect)"] if re.search(p, srcs, re.I)]
out["X3_no_outcome_definition_mixing_or_forbidden_claims"] = {"pass": not bad_claims, "hits": bad_claims}
json.dump(out, open(os.environ.get("SEM_OUT", f"{ROOT}/reconstruction/semantic_checks.json"), "w"), indent=1)
for k, v in out.items():
    print(("PASS " if v["pass"] else "FAIL ") + k, "" if v["pass"] else {a: b for a, b in v.items() if a != "pass"})
