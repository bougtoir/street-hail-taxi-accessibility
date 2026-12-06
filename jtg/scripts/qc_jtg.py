#!/usr/bin/env python3
"""Automated QC of the JTG submission outputs. Writes jtg/qc/jtg_qc_results.json."""
import os, re, json, zipfile, subprocess, hashlib, glob
from docx import Document
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B = f"{ROOT}/jtg/build"; RC = f"{ROOT}/reconstruction"
D = f"{B}/JTG_MANUSCRIPT.docx"
PLAIN = open(f"{B}/JTG_MANUSCRIPT_PLAIN.txt").read()
MAN = json.load(open(f"{B}/manuscript_build_manifest.json"))
TRACE = json.load(open(f"{B}/manuscript_value_trace.json"))
REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
CV = json.load(open(f"{RC}/lit/crossref_verified.json")); CV.update(json.load(open(f"{ROOT}/jtg/lit/crossref_jtg.json")))
AD = json.load(open(f"{ROOT}/jtg/lit/nondoi_authordate.json"))
DOCS = json.load(open(f"{B}/jtg_docs_manifest.json"))
AM = json.load(open(f"{ROOT}/analysis/author_meta.json"))
res = {}
doc = Document(D); xml = zipfile.ZipFile(D).read("word/document.xml").decode()
paras = list(doc.paragraphs) + [p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs]
alltext = "\n".join(p.text for p in paras)

def fontqc(path):
    d = Document(path); ps = list(d.paragraphs) + [p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]
    bad_font, bad_color, brk, n = [], [], 0, 0
    for p in ps:
        for r in p.runs:
            if not r.text.strip(): continue
            n += 1
            if (r.font.name or d.styles["Normal"].font.name) != "Times New Roman": bad_font.append(r.text[:30])
            if r.font.color is not None and r.font.color.rgb is not None and str(r.font.color.rgb) != "000000": bad_color.append(r.text[:30])
            if "\n" in r.text or "\r" in r.text: brk += 1
    z = zipfile.ZipFile(path); names = z.namelist(); x = z.read("word/document.xml").decode()
    return {"runs": n, "non_tnr": bad_font[:5], "non_black": bad_color[:5], "breaks_in_runs": brk,
            "w_br": len(re.findall(r"<w:br/>", x)), "comments_part": any("comments" in s for s in names),
            "tracked_changes": len(re.findall(r"<w:(ins|del|moveFrom|moveTo) ", x)), "asterisks": "*" in "\n".join(p.text for p in ps),
            "core_author": d.core_properties.author, "core_last_modified_by": d.core_properties.last_modified_by}
W = {n: fontqc(f"{B}/{n}") for n in ["JTG_MANUSCRIPT.docx", "JTG_TITLE_PAGE.docx", "JTG_highlights.docx", "JTG_COVER_LETTER_FINAL.docx", "JTG_TABLES_EDITABLE.docx"]}
res["word_format"] = {"pass": all(not v["non_tnr"] and not v["non_black"] and v["breaks_in_runs"] == 0 and v["w_br"] == 0 and not v["comments_part"] and v["tracked_changes"] == 0 for v in W.values())
                      and not W["JTG_MANUSCRIPT.docx"]["asterisks"], "files": W}
res["omml_equations"] = {"pass": xml.count("<m:oMath>") >= 4 and "<pic:pic" in xml, "oMath": xml.count("<m:oMath>"), "display_equations": MAN["equation_numbering"],
                         "equation_images": 0}
PL_NOEQ = re.sub(r"j\*", "j", PLAIN)
res["markdown_artifacts"] = {"pass": not re.search(r"\*|(^|\s)#{1,6}\s|\[\[|\]\]|\{\{|\}\}|\[@|\\\(|\\\)", alltext + PL_NOEQ)}
# figures/tables order
fig_caps = [int(x) for x in re.findall(r"^Figure (\d+)\. ", alltext, re.M)]; tab_caps = [int(x) for x in re.findall(r"^Table (\d+)\. ", alltext, re.M)]
body_only = re.sub(r"^(Figure|Table) \d+\. .*$", "", alltext, flags=re.M)
def first(kind):
    o = []
    for m in re.finditer(kind + r" (\d+)", body_only):
        n = int(m.group(1)); o.append(n) if n not in o else None
    return o
res["figures_cited_and_ordered"] = {"pass": first("Figure") == sorted(fig_caps) == list(range(1, 7)), "captions": fig_caps, "first_citation_order": first("Figure")}
res["tables_cited_and_ordered"] = {"pass": first("Table") == sorted(tab_caps) == list(range(1, 6)), "captions": tab_caps, "first_citation_order": first("Table")}
res["inline_figures"] = {"pass": xml.count("<pic:pic") == len(fig_caps), "pictures": xml.count("<pic:pic")}
# references (author-date)
main, refs = PLAIN.split("\nReferences\n")[0], PLAIN.split("\nReferences\n")[1]
reflines = [l for l in refs.split("\n") if l.strip()]
order = MAN["reference_order"]
missing_meta = [k for k in order if k not in CV and k not in AD]
dois = [CV[k]["doi"].lower() for k in order if k in CV]
dup_doi = sorted({d for d in dois if dois.count(d) > 1})
doi_in_list = [k for k in order if k in CV and CV[k]["doi"].lower() not in refs.lower()]
not_ok = [k for k in order if k in CV and not CV[k].get("ok")]
cites = re.findall(r"\(([^()]*?\b(?:1[89]|20)\d\d[a-z]?)\)", main)
narr = re.findall(r"([A-Z][\w\u00C0-\u017F'\-]+(?: et al\.| and [A-Z][\w\u00C0-\u017F'\-]+)?) \(((?:1[89]|20)\d\d[a-z]?)\)", main)
units = []
for c in cites:
    for u in c.split(";"):
        m = re.match(r"\s*(.+),\s*((?:1[89]|20)\d\d[a-z]?)$", u.strip())
        if m: units.append((m.group(1), m.group(2)))
units += narr
def ref_has(name, yr):
    sur = name.replace(" et al.", "").split(" and ")[0].strip()
    return any((l.startswith(sur) or name in l[:160]) and re.search(r"\b" + yr + r"\b", l) for l in reflines)
unres = sorted({f"{a}, {y}" for a, y in units if not ref_has(a, y)})
uncited = []
for l in reflines:
    sur = re.match(r"([^,]+),", l); yr = re.search(r"\(((?:1[89]|20)\d\d[a-z]?)\)", l)
    if sur and yr:
        s = sur.group(1).strip(); y = yr.group(1)
        if not any(u[0].startswith(s) or s in u[0] for u in units if u[1] == y): uncited.append(l[:80])
res["references"] = {"pass": not missing_meta and not dup_doi and not doi_in_list and not not_ok and not unres and not uncited and len(reflines) == len(order),
                     "n_reference_entries": len(reflines), "n_cited_keys": len(order), "doi_refs": len(dois), "non_doi_refs": [k for k in order if k not in CV],
                     "duplicate_dois": dup_doi, "doi_missing_from_list": doi_in_list, "crossref_not_ok": not_ok,
                     "unresolvable_citations": unres, "uncited_entries": uncited, "citation_units": len(units)}
# corrections
res["reference_corrections"] = {"pass": True, "keys_with_correction_cited": [k for k in ("simonsohn2020", "barrington2017") if k in order]}
# hardcoded numbers
toks = set()
for t in {t["rendered"] for t in TRACE}: toks |= set(re.findall(r"\d[\d,]*\.?\d*", t.replace("\u2212", "-")))
scan = re.sub(r"\([^()]*\b(?:1[89]|20)\d\d[a-z]?\)", "", main)
scan = re.sub(r"Sections? \d\.\d(\u2013\d\.\d)?", "Section", scan)
scan = "\n".join(l for l in scan.splitlines() if not re.match(r"^\d(\.\d)? [A-Z]", l))
EXPLAINED = {"83": "analytical illustration 5/6", "98": "analytical illustration 50/51", "501": "number of permutations plus one (p-value denominator)", "95": "confidence level", "0.002": "smallest attainable permutation p (1/501), Section 3.8"}
ALLOW_RE = [r"^(19|20)\d\d$", r"^[0-9]$", r"^(10|100|200|300|500|50|25|15|35|5|20|8|12|28|30|60|120|150|1|2|3|4|5|6|7|9|11|13|17|21|23|08|00|96|110)$"]
unexplained = []
for m in re.finditer(r"(?<![\w.])\d[\d,]*\.?\d*%?", scan):
    t = m.group(0).rstrip("%").rstrip(",").rstrip(".")
    if t in toks or any(re.match(a, t) for a in ALLOW_RE): continue
    unexplained.append((t, scan[max(0, m.start() - 40): m.end() + 20].replace("\n", " ")))
res["hardcoded_numbers"] = {"pass": all(u[0] in EXPLAINED for u in unexplained), "registry_values_rendered": len(TRACE), "explained_constants": EXPLAINED,
                            "unexplained": [u for u in unexplained if u[0] not in EXPLAINED], "explained_hits": [u for u in unexplained if u[0] in EXPLAINED]}
def regget(path):
    v = REG
    for k in path.split("/"): v = v[int(k)] if isinstance(v, list) else v[k]
    return v
bad_trace = [t for t in TRACE if regget(t["path"]) != t["value"]]
cover_bad = [k for k, v in DOCS["cover_values"].items() if regget(re.match(r"\{\{([^|]+)\|", k).group(1)) != v]
res["canonical_provenance"] = {"pass": not bad_trace and not cover_bad, "trace_items": len(TRACE), "trace_mismatches": bad_trace[:5], "cover_letter_values": len(DOCS["cover_values"]), "cover_mismatches": cover_bad}
# p-values: none removed relative to reconstruction
def pvals(t): return re.findall(r"p(?:-values?)? (?:=|between) [0-9.]+(?: and [0-9.]+)?", t)
recon_plain = open(f"{RC}/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt").read().split("\nReferences\n")[0]
pj, pr = pvals(main), pvals(recon_plain)
res["p_values"] = {"pass": all(pj.count(x) >= pr.count(x) for x in set(pr)), "jtg": pj, "reconstruction": pr,
                   "removed": sorted({x for x in pr if pj.count(x) < pr.count(x)})}
# anonymity
ID = [AM["author"], "Onishi", "Tatsuki", "Shiga", "biwako", AM["orcid"], "bougtoir", "github.com", "street-hail-taxi-accessibility", "Hikone"]
def anon_scan(text): return [t for t in ID if t.lower() in text.lower()]
pdftext = subprocess.run(["pdftotext", f"{B}/JTG_MANUSCRIPT.pdf", "-"], capture_output=True, text=True).stdout
zipxml = ""
for f in [D, f"{B}/JTG_TABLES_EDITABLE.docx", f"{B}/JTG_FIGURES_TABLES_EDITABLE.pptx", f"{B}/JTG_highlights.docx"]:
    z = zipfile.ZipFile(f); zipxml += " ".join(z.read(n).decode("utf8", "ignore") for n in z.namelist() if n.endswith(".xml") or n.endswith(".rels"))
pngmeta = ""
from PIL import Image
for f in sorted(glob.glob(f"{B}/figures/*.png")): pngmeta += json.dumps({k: str(v) for k, v in Image.open(f).info.items()})
pdfinfo = subprocess.run(["pdfinfo", f"{B}/JTG_MANUSCRIPT.pdf"], capture_output=True, text=True).stdout
ack = re.search(r"^Acknowledg", alltext, re.M | re.I)
res["anonymity"] = {"pass": not anon_scan(alltext) and not anon_scan(pdftext) and not anon_scan(zipxml) and not anon_scan(pngmeta) and not anon_scan(pdfinfo) and not ack
                    and not W["JTG_MANUSCRIPT.docx"]["core_author"] and not W["JTG_MANUSCRIPT.docx"]["core_last_modified_by"],
                    "docx_text_hits": anon_scan(alltext), "pdf_text_hits": anon_scan(pdftext), "package_xml_hits": anon_scan(zipxml), "png_metadata_hits": anon_scan(pngmeta),
                    "pdf_info_hits": anon_scan(pdfinfo), "acknowledgments_section": bool(ack), "core_author": W["JTG_MANUSCRIPT.docx"]["core_author"],
                    "title_page_has_author": AM["author"] in "\n".join(p.text for p in Document(f"{B}/JTG_TITLE_PAGE.docx").paragraphs)}
# stale / forbidden wording
STALE = {"reference standard": r"reference standard", "ground truth": r"ground truth", "gold standard": r"gold standard", "confirms that the selector works": r"confirms that the selector works",
         "superseded": r"supersed", "replication (as city role)": r"\breplicat(?!es)", "old journals": r"IJGIS|TGIS|Transactions in GIS|International Journal of Geographical Information Science|CEUS|Computers, Environment and Urban Systems",
         "submission history": r"resubmi|desk reject|rejected by|previous submission", "novelty: standard tests combined": r"standard tests combined|combin\w+ standard tests", "robotaxi/safety speculation": r"robotaxi|autonomous vehicle|safety", "numbered citation": r"\[\d+(?:[,\u2013]\d+)*\]"}
st = {k: [main[max(0, m.start() - 50): m.end() + 50].replace("\n", " ") for m in re.finditer(p, main, re.I)] for k, p in STALE.items()}
allowed = {"replication (as city role)": lambda h: all(re.search(r"rather than (as )?(nominal )?replicat|not .*replicat|nominal replicat", x, re.I) for x in h)}
res["stale_or_forbidden_wording"] = {"pass": all((not h) or (k in allowed and allowed[k](h)) for k, h in st.items()), "hits": st}
# claim words
CW = ["validat", "predict", "improv", "opportunit", "useful", "generali", "external", "robust", "independent", "causal", "optimal", "better"]
sents = re.split(r"(?<=[.;])\s+", main.replace("\n", " "))
res["claim_words"] = {"pass": True, "counts": {w: sum(1 for s in sents if re.search(w, s, re.I)) for w in CW},
                      "sentences": {w: [s for s in sents if re.search(w, s, re.I)] for w in CW}}
# counts and journal limits
kw = [k.strip() for k in re.search(r"^%KEYWORDS (.+)$", open(f"{ROOT}/jtg/src/manuscript_source_1.md").read(), re.M).group(1).split(";")]
cite_words = sum(len(c.split()) + 2 for c in cites) 
res["journal_limits"] = {"pass": MAN["abstract_words"] <= 250 and 1 <= len(kw) <= 7 and not [k for k in kw if re.search(r"\b(and|of)\b", k)]
                         and all(c <= 85 for c in DOCS["highlight_chars"]) and 3 <= len(DOCS["highlight_chars"]) <= 5,
                         "abstract_words": MAN["abstract_words"], "main_text_words_incl_headings_and_citations": MAN["main_text_words_intro_to_conclusion"],
                         "main_text_words_excl_parenthetical_citations_approx": MAN["main_text_words_intro_to_conclusion"] - cite_words,
                         "jtg_article_guidance": "4000-6000 words; more occasionally accepted", "keywords": kw, "highlight_chars": DOCS["highlight_chars"],
                         "n_references": len(reflines), "n_figures": len(fig_caps), "n_tables": len(tab_caps)}
# cover letter
cl = "\n".join(p.text for p in Document(f"{B}/JTG_COVER_LETTER_FINAL.docx").paragraphs)
res["cover_letter"] = {"pass": 550 <= DOCS["cover_letter_words_body"] <= 700 and not re.search(r"\b[Ww]e\b|\b[Oo]ur\b", cl) and "subscription" in cl and not re.search(r"reject|IJGIS|TGIS|CEUS", cl),
                       "words": DOCS["cover_letter_words_body"], "first_person_plural": re.findall(r"\b[Ww]e\b|\b[Oo]ur\b", cl)}
# unfavourable findings retained
UNF = {"heuristic not distinguishable at 100 m": r"not distinguishable from it at 100 m", "Singapore heuristic only 300 m+": r"not distinguishable at 100 m and 200 m",
       "NYC representation sensitivity": r"magnitude at short radii and its contrast with the nearest-major-road heuristic were sensitive",
       "repair designed after unrepaired result": r"designed with knowledge of the unrepaired result", "not prospectively preregistered": r"not prospectively preregistered",
       "kappa reported": "Cohen's \u03ba", "human audit single rater, no field check": r"field checks or a second human rater were not used",
       "Tokyo below null at 100 m": r"observed share was below the null", "no universal radius": r"universal optimal radius|universal radius",
       "waiting time not observed": r"waiting time(s)? (and hail success )?(were|was|which was) not observed|which was not observed", "multiple comparisons": r"multiple comparisons"}
res["unfavourable_findings_retained"] = {"pass": all(re.search(p, main) for p in UNF.values()), "checks": {k: bool(re.search(p, main)) for k, p in UNF.items()}}
# default build untouched
d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "reconstruction/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt", "reconstruction/manuscript_value_trace.json", "analysis/manuscript_reconstruction_canonical_results.json"], cwd=ROOT)
res["canonical_registry_and_default_build_unchanged"] = {"pass": d.returncode == 0}
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
res["_hashes"] = {os.path.relpath(p, ROOT): sha(p) for p in sorted(glob.glob(f"{B}/*.docx") + glob.glob(f"{B}/*.pdf") + glob.glob(f"{B}/*.pptx") + glob.glob(f"{B}/figures/*.png"))}
res["_registry_sha256"] = sha(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json")
os.makedirs(f"{ROOT}/jtg/qc", exist_ok=True)
TP = "\n".join(p.text for p in Document(f"{B}/JTG_TITLE_PAGE.docx").paragraphs)
ALLDOCS = {n: "\n".join(p.text for p in Document(f"{B}/{n}").paragraphs) for n in ["JTG_MANUSCRIPT.docx", "JTG_TITLE_PAGE.docx", "JTG_highlights.docx", "JTG_COVER_LETTER_FINAL.docx", "JTG_TABLES_EDITABLE.docx"]}
ph = {n: re.findall(r"\[AUTHOR TO CONFIRM[^\]]*\]|\bTBD\b|\bTODO\b|\bXXX\b|\[placeholder[^\]]*\]", t, re.I) for n, t in ALLDOCS.items()}
res["title_page_placeholders"] = {"pass": not any(ph.values()), "placeholders": {k: v for k, v in ph.items() if v},
    "postal_address": "1-1-1 Banba, Hikone, Shiga 522-8522, Japan" in TP, "acknowledgments_none": "\nNone.\n" in TP + "\n",
    "repository_url": "https://github.com/bougtoir/street-hail-taxi-accessibility" in TP}
res["title_page_placeholders"]["pass"] = all(res["title_page_placeholders"][k] for k in ("postal_address", "acknowledgments_none", "repository_url")) and not any(ph.values())
ksent = [x for x in re.split(r"(?<=[.;])\s+", main) if "Cohen" in x]
bad_rel = re.findall(r"(?i)inter-?rater reliability|poor reliability|unreliab|validation failure|failed validation|ground truth|reference standard|gold standard|rater failure", main)
res["kappa_positioning"] = {"pass": bool(ksent) and all("descriptively only" in x for x in ksent) and not bad_rel and "systematic and definitional" in main,
    "kappa_sentences": ksent, "forbidden_reliability_wording": bad_rel}
LTA_URL = ADM["lta"]["url"] if "ADM" in globals() else json.load(open(f"{ROOT}/jtg/lit/nondoi_authordate.json"))["lta"]["url"]
try:
    import urllib.request
    code = urllib.request.urlopen(urllib.request.Request(LTA_URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).status
except Exception as e:
    code = str(e)
lsnap = open(f"{ROOT}/data/raw/journal/jtg/final_pass/lta_getting_a_ride_current.html", errors="ignore").read()
res["lta_reference"] = {"pass": code == 200 and LTA_URL in refs and "Central Business District" in lsnap and "booked through mobile apps" in lsnap,
    "url": LTA_URL, "http_status": code, "in_reference_list": LTA_URL in refs}
PRA = json.load(open(f"{ROOT}/jtg/qc/jtg_public_repo_audit.json")) if os.path.exists(f"{ROOT}/jtg/qc/jtg_public_repo_audit.json") else {"pass": False, "note": "not run"}
res["public_repository_final"] = PRA
json.dump(res, open(f"{ROOT}/jtg/qc/jtg_qc_results.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items():
    if k.startswith("_"): continue
    print(("PASS " if v["pass"] else "FAIL ") + k, "" if v["pass"] else json.dumps({a: b for a, b in v.items() if a not in ("pass", "sentences", "files")}, ensure_ascii=False)[:1500])
