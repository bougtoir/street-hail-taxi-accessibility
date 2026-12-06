#!/usr/bin/env python3
"""JTG reference audit inputs: fresh Crossref records for every DOI (existing 51-reference base + JTG citation-ecology
candidates) and snapshots of every non-DOI web reference. Raw responses -> data/raw/crossref_jtg/ (ledger), web -> data/raw/journal/jtg/web_refs/."""
import os, re, json, time, hashlib, datetime, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = f"{ROOT}/data/raw/crossref_jtg"; WEB = f"{ROOT}/data/raw/journal/jtg/web_refs"
os.makedirs(RAW, exist_ok=True); os.makedirs(WEB, exist_ok=True)
CAND = json.load(open(f"{ROOT}/jtg/lit/jtg_candidates.json"))
BASE = json.load(open(f"{ROOT}/reconstruction/lit/crossref_verified.json"))
dois = {k: v["doi"] for k, v in BASE.items()}
dois.update({k: v["doi"] for k, v in CAND.items()})
UA = {"User-Agent": "street-hail-jtg-audit (mailto:bougtoir@gmail.com)"}
now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
led, out = [], {}
for k, d in dois.items():
    fn = f"{RAW}/{k}.json"; url = "https://api.crossref.org/works/" + urllib.parse.quote(d, safe="")
    if not os.path.exists(fn):
        try:
            body = urllib.request.urlopen(urllib.request.Request(url + "?mailto=bougtoir@gmail.com", headers=UA), timeout=40).read(); st = 200
        except Exception as e:
            body = json.dumps({"error": str(e)}).encode(); st = getattr(e, "code", -1)
        open(fn, "wb").write(body); time.sleep(0.25)
        led.append({"key": k, "doi": d, "url": url, "status": st, "retrieved_utc": now(), "path": os.path.relpath(fn, ROOT),
                    "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "license": "Crossref metadata (CC0)"})
    j = json.load(open(fn))
    if "message" in j:
        m = j["message"]; a = m.get("author", [{}])
        out[k] = {"doi": d, "ok": True, "title": (m.get("title") or [""])[0], "container": (m.get("container-title") or [""])[0],
                  "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
                  "first_author": a[0].get("family", a[0].get("name", "")) if a else "", "n_authors": len(a),
                  "volume": m.get("volume"), "issue": m.get("issue"), "page": m.get("page"), "article": m.get("article-number"),
                  "authors": [(x.get("family", x.get("name", "")), x.get("given", "")) for x in a], "type": m.get("type"),
                  "publisher": m.get("publisher"), "doi_returned": m.get("DOI"), "is_retracted_or_updated": bool(m.get("update-to") or m.get("updated-by"))}
    else:
        out[k] = {"doi": d, "ok": False, "error": j.get("error")}
WEBREFS = json.load(open(f"{ROOT}/jtg/lit/nondoi_authordate.json"))
for k, v in WEBREFS.items():
    if not v.get("url"):
        continue
    fn = f"{WEB}/{k}.bin"
    if not os.path.exists(fn):
        try:
            r = urllib.request.urlopen(urllib.request.Request(v["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=60); body = r.read(); st = r.status
        except Exception as e:
            body = json.dumps({"error": str(e)}).encode(); st = getattr(e, "code", -1)
        open(fn, "wb").write(body)
        led.append({"key": k, "url": v["url"], "status": st, "retrieved_utc": now(), "path": os.path.relpath(fn, ROOT),
                    "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "license": "publisher terms; snapshot for citation verification only"})
with open(f"{RAW}/LEDGER.jsonl", "a") as f:
    for r in led:
        f.write(json.dumps(r) + "\n")
json.dump({k: v for k, v in out.items() if k in CAND}, open(f"{ROOT}/jtg/lit/crossref_jtg.json", "w"), indent=1, ensure_ascii=False)
json.dump(out, open(f"{ROOT}/jtg/lit/crossref_fresh_all.json", "w"), indent=1, ensure_ascii=False)
for r in led:
    print(r["key"], r["status"], r["bytes"])
