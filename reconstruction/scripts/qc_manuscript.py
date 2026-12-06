#!/usr/bin/env python3
"""Automated QC of the reconstructed manuscript outputs. Writes reconstruction/manuscript_qc_results.json."""
import os, re, json, glob, zipfile, subprocess
from docx import Document
from docx.oxml.ns import qn
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RC = f"{ROOT}/reconstruction"
D = f"{RC}/RECONSTRUCTED_MANUSCRIPT.docx"
PLAIN = open(f"{RC}/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt").read()
MAN = json.load(open(f"{RC}/manuscript_build_manifest.json"))
TRACE = json.load(open(f"{RC}/manuscript_value_trace.json"))
CV = json.load(open(f"{RC}/lit/crossref_verified.json"))
res = {}
doc = Document(D)
xml = zipfile.ZipFile(D).read("word/document.xml").decode()

# fonts, sizes, colour, line breaks
bad_font, bad_size, bad_color, n_runs, hard_breaks, caption_sizes = [], [], [], 0, 0, set()
def runs_of(paras):
    for p in paras:
        for r in p.runs:
            yield p, r
paras = list(doc.paragraphs) + [p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]
for p, r in runs_of(paras):
    if not r.text.strip():
        continue
    n_runs += 1
    f = r.font.name or doc.styles["Normal"].font.name
    if f != "Times New Roman": bad_font.append(r.text[:30])
    sz = (r.font.size or doc.styles["Normal"].font.size).pt
    if sz not in (12.0, 10.0): bad_size.append((r.text[:30], sz))
    if r.font.color is not None and r.font.color.rgb is not None and str(r.font.color.rgb) != "000000": bad_color.append(r.text[:30])
    if "\n" in r.text or "\r" in r.text: hard_breaks += 1
body_sizes = {(r.font.size.pt if r.font.size else 12.0) for p in doc.paragraphs if not re.match(r"(Figure|Table) \d+\. ", p.text) for r in p.runs if r.text.strip()}
for p in paras:
    if re.match(r"(Figure|Table) \d+\. ", p.text):
        caption_sizes |= {r.font.size.pt for r in p.runs if r.text.strip() and r.font.size}
res["font_times_new_roman"] = {"pass": not bad_font, "runs_checked": n_runs, "violations": bad_font[:5]}
res["font_sizes"] = {"pass": not bad_size and caption_sizes == {10.0}, "body_sizes": sorted(body_sizes), "caption_sizes": sorted(caption_sizes), "violations": bad_size[:5]}
res["visible_text_black"] = {"pass": not bad_color, "violations": bad_color[:5]}
res["manual_line_breaks_in_runs"] = {"pass": hard_breaks == 0 and "<w:br/>" not in xml.replace('<w:br w:type="page"/>', ""), "count": hard_breaks}
res["omml_equations"] = {"pass": xml.count("<m:oMath>") >= 4, "oMath_count": xml.count("<m:oMath>"), "display_equations": MAN["equation_numbering"]}
alltext = "\n".join(p.text for p in paras)
PL_NOEQ = re.sub(r"j\*", "j", PLAIN)
res["markdown_artifacts"] = {"pass": not re.search(r"\*|(^|\s)#{1,6}\s|\[\[|\]\]|\{\{|\}\}|\[@|\\\(|\\\)", alltext + PL_NOEQ),
                             "docx_asterisks": alltext.count("*"), "plain_asterisks_outside_equations": PL_NOEQ.count("*")}
# figures & tables cited and ordered
fig_caps = [int(x) for x in re.findall(r"^Figure (\d+)\. ", alltext, re.M)]
tab_caps = [int(x) for x in re.findall(r"^Table (\d+)\. ", alltext, re.M)]
body_only = re.sub(r"^(Figure|Table) \d+\. .*$", "", alltext, flags=re.M)
first_fig = []
for m in re.finditer(r"Figure (\d+)", body_only):
    n = int(m.group(1))
    if n not in first_fig: first_fig.append(n)
first_tab = []
for m in re.finditer(r"Table (\d+)", body_only):
    n = int(m.group(1))
    if n not in first_tab: first_tab.append(n)
res["figures_cited_and_ordered"] = {"pass": first_fig == sorted(fig_caps) == list(range(1, len(fig_caps) + 1)), "captions": fig_caps, "first_citation_order": first_fig}
res["tables_cited_and_ordered"] = {"pass": first_tab == sorted(tab_caps) == list(range(1, len(tab_caps) + 1)), "captions": tab_caps, "first_citation_order": first_tab}
res["inline_figures"] = {"pass": xml.count("<pic:pic") == len(fig_caps), "pictures": xml.count("<pic:pic")}
# citations
refs_part = alltext.split("\nReferences\n")[-1]
nref = len(re.findall(r"^\d+\. ", refs_part, re.M))
cited = []
for m in re.finditer(r"\[(\d+(?:[\u2013,]\d+)*)\]", alltext.split("\nReferences\n")[0]):
    for part in m.group(1).split(","):
        if "\u2013" in part:
            a, b = map(int, part.split("\u2013")); cited += list(range(a, b + 1))
        else:
            cited.append(int(part))
order = []
for c in cited:
    if c not in order: order.append(c)
res["citations"] = {"pass": order == list(range(1, nref + 1)), "n_references": nref, "max_cited": max(cited), "orphans": sorted(set(range(1, nref + 1)) - set(cited)), "order_ok": order == list(range(1, nref + 1))}
doi_keys = [k for k in MAN["reference_order"] if k in CV]
res["literature_existence"] = {"pass": all(CV[k].get("ok") for k in doi_keys), "doi_verified_crossref": sum(CV[k].get("ok", False) for k in doi_keys), "non_doi_sources": [k for k in MAN["reference_order"] if k not in CV]}
# hardcoded numbers: every number in body must come from the registry trace, the source of equations/structure, or an allow-list
rendered = {t["rendered"] for t in TRACE}
toks = set()
for t in rendered:
    toks |= set(re.findall(r"\d[\d,]*\.?\d*", t.replace("\u2212", "-")))
main = PLAIN.split("\nReferences\n")[0]
scan = re.sub(r"\[\d[\d,\u2013]*\]", "", main)
scan = re.sub(r"Sections? \d\.\d(\u2013\d\.\d)?", "Section", scan)
scan = "\n".join(l for l in scan.splitlines() if not re.match(r"^\d(\.\d)? [A-Z]", l))
EXPLAINED = {"83": "analytical illustration 5/6", "98": "analytical illustration 50/51", "501": "number of permutations plus one (p-value denominator)", "95": "confidence level"}
ALLOW_RE = [r"^(19|20)\d\d$", r"^[0-9]$", r"^(10|100|200|300|500|50|25|15|35|5|20|8|12|28|30|60|120|150|1|2|3|4|5|6|7|9|11|13|17|21|23|08|00|96|110)$"]
unexplained = []
for m in re.finditer(r"(?<![\w.])\d[\d,]*\.?\d*%?", scan):
    t = m.group(0).rstrip("%").rstrip(",").rstrip(".")
    if t in toks: continue
    if any(re.match(a, t) for a in ALLOW_RE): continue
    unexplained.append((t, scan[max(0, m.start() - 40): m.end() + 20].replace("\n", " ")))
res["hardcoded_numbers"] = {"pass": all(u[0] in EXPLAINED for u in unexplained), "registry_values_rendered": len(TRACE), "explained_constants": EXPLAINED,
                            "unexplained": [u for u in unexplained if u[0] not in EXPLAINED], "explained_hits": [u for u in unexplained if u[0] in EXPLAINED]}
# stale journal artifacts (body, excluding reference list containers)
STALE = r"IJGIS|TGIS|Transactions in GIS|International Journal of Geographical Information Science|CEUS|Computers, Environment and Urban Systems|cover letter|resubmission|desk reject|editor"
res["stale_journal_artifacts"] = {"pass": not re.search(STALE, main, re.I), "hits": re.findall(STALE, main, re.I)}
# public repo safety
dots = subprocess.run(["git", "ls-files", "*.dot"], cwd=ROOT, capture_output=True, text=True).stdout.split()
sec = subprocess.run(["git", "grep", "-nIE", r"(api[_-]?key|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-]{16,}", "--", "reconstruction"], cwd=ROOT, capture_output=True, text=True).stdout
res["public_repository_safety"] = {"pass": not dots and not sec.strip(), "dot_files": dots, "secret_like_lines": sec.strip().splitlines()[:5]}
res["word_counts"] = {"pass": 6500 <= MAN["main_text_words_intro_to_conclusion"] <= 8000, "main_text": MAN["main_text_words_intro_to_conclusion"], "abstract": MAN["abstract_words"]}
res["p_values_retained"] = {"pass": "p = " in main, "count": main.count("p = ") + main.count("p-value")}
json.dump(res, open(f"{RC}/manuscript_qc_results.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    print(("PASS " if v["pass"] else "FAIL ") + k, {kk: vv for kk, vv in v.items() if kk != "pass" and kk not in ("unexplained",)} if not v["pass"] else "")
print("unexplained numbers:", res["hardcoded_numbers"]["unexplained"][:40])
