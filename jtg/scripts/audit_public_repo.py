#!/usr/bin/env python3
"""Logged-out audit of the public mirror: accessibility, content needed by the JTG article, and secret hygiene."""
import os, re, json, subprocess, shutil, urllib.request, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = "bougtoir/street-hail-taxi-accessibility"; URL = f"https://github.com/{REPO}"; W = os.path.expanduser("~/jtg_public_repo_audit_clone")
env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", HOME="/nonexistent")
for k in list(env):
    if "TOKEN" in k or "GITHUB" in k: env.pop(k)
try:
    api = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/repos/{REPO}", headers={"User-Agent": "audit"}), timeout=30))
except Exception as e:
    api = {"api_error": str(e)}
try:
    web_status = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).status
except Exception as e:
    web_status = str(e)
shutil.rmtree(W, ignore_errors=True)
cl = subprocess.run(["git", "-c", "credential.helper=", "clone", "-q", URL + ".git", W], env=env, capture_output=True, text=True)
files = subprocess.run(["git", "ls-files"], cwd=W, capture_output=True, text=True).stdout.split() if cl.returncode == 0 else []
head = subprocess.run(["git", "log", "-1", "--format=%H %cI %s"], cwd=W, capture_output=True, text=True).stdout.strip()
REQUIRED = {"manuscript builder": "reconstruction/scripts/build_manuscript.py", "canonical registry (JTG article)": "analysis/manuscript_reconstruction_canonical_results.json",
            "JTG build wrapper": "jtg/scripts/build_jtg.sh", "NYC external validation code/results": "nyc_gate1/", "Singapore supply validation code/results": "sg_gate2/",
            "Singapore geometry repair": "sg_gate25/", "human geometry audit": "human_audit/"}
present = {k: any(f == v or f.startswith(v) for f in files) for k, v in REQUIRED.items()}
ledgers = [f for f in files if re.search(r"(?i)ledger", f)]
pat = re.compile(r"(ghp_|github_pat_|gho_)[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[bp]-[0-9A-Za-z-]{10,}|(?<![.…])token=[A-Za-z0-9._-]{20,}|sk-[A-Za-z0-9]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY|eyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.|sessionid=|csrftoken=|# Netscape HTTP Cookie")
hits, review_links = [], []
for f in files:
    p = f"{W}/{f}"
    if os.path.getsize(p) > 5_000_000: continue
    try: t = open(p, errors="ignore").read()
    except Exception: continue
    if f != "jtg/scripts/audit_public_repo.py":  # the scanner's own pattern literals
        hits += [(f, m.group(0)[:12] + "…") for m in pat.finditer(t)]
    review_links += [(f, m.group(0)[:60]) for m in re.finditer(r"https://anonymous\.4open\.science/[^\s)\"']+|https://[^\s)\"']*(?:reviewer|preview=1)[^\s)\"']*", t)]
priv = [f for f in files if f.startswith(("data/raw/journal", "data/raw/zenodo_review")) or re.search(r"(?i)(^|/)\.env$|cookies?\.txt$", f)]
wf = subprocess.run(["git", "show", "origin/master:.github/workflows/sync-to-repos.yml"], cwd=os.path.dirname(ROOT), capture_output=True, text=True).stdout
excl = re.search(r'EXCLUDE_MAP\["devin/1790678085-street-hail-taxi"\]="([^"]*)"', wf)
readme = open(f"{W}/README.md").read() if os.path.exists(f"{W}/README.md") else ""
out = {"audited_utc": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "url": URL, "public_api_private_flag": api.get("private"), "visibility": api.get("visibility"), "api_error": api.get("api_error"), "logged_out_web_status": web_status,
       "logged_out_clone": cl.returncode == 0, "head": head, "n_files": len(files), "license_present": "LICENSE" in files, "readme_present": bool(readme),
       "readme_describes_jtg_article": "search-space" in readme.lower() or "external validation" in readme.lower(), "required_content_present": present,
       "acquisition_ledgers": len(ledgers), "secret_pattern_hits": hits, "private_paths": priv, "review_links": review_links[:20], "n_review_links": len(review_links),
       "master_exclude_map": excl.group(1) if excl else None}
out["publicly_accessible"] = out["public_api_private_flag"] is False or (web_status == 200 and cl.returncode == 0)
out["security_pass"] = out["publicly_accessible"] and not hits and not priv and bool(excl) and all(x in excl.group(1) for x in ("data/raw/zenodo_review", "data/raw/journal"))
out["content_pass"] = out["logged_out_clone"] and out["license_present"] and out["readme_describes_jtg_article"] and all(present.values())
out["pass"] = out["security_pass"] and out["content_pass"]
json.dump(out, open(f"{ROOT}/jtg/qc/jtg_public_repo_audit.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("review_links",)}, indent=1, ensure_ascii=False)[:3000])
