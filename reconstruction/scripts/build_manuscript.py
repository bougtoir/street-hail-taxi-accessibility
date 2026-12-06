#!/usr/bin/env python3
"""Build the reconstructed manuscript (DOCX, PDF, plain text), editable figure/table PPTX and table DOCX.
Every number is read from analysis/manuscript_reconstruction_canonical_results.json through {{path|fmt}} placeholders."""
import os, re, json, glob, hashlib, subprocess, copy, datetime
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RC = f"{ROOT}/reconstruction"
REGP = f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"
REG = json.load(open(REGP))
CV = json.load(open(f"{RC}/lit/crossref_verified.json"))
ND = json.load(open(f"{RC}/lit/nondoi_refs.json"))
if os.environ.get("MS_EXTRA_CV"):
    CV.update(json.load(open(os.environ["MS_EXTRA_CV"])))
AM = json.load(open(f"{ROOT}/analysis/author_meta.json"))
FIGDIR = os.environ.get("MS_FIG_DIR", f"{RC}/figures")
# Journal-specific builds (e.g. jtg/) override source, output, citation style and anonymization by environment.
SRCDIR = os.environ.get("MS_SRC_DIR", RC)
OUTDIR = os.environ.get("MS_OUT_DIR", RC)
PREFIX = os.environ.get("MS_PREFIX", "RECONSTRUCTED")
STYLE = os.environ.get("MS_CITE_STYLE", "vancouver")
BLIND = os.environ.get("MS_BLIND", "0") == "1"
ADMETA = json.load(open(os.environ["MS_AUTHORDATE_META"])) if STYLE == "authordate" else {}
TRACE = []

# ---------------- canonical placeholders ----------------
def get(path):
    node = REG
    for p in path.split("/"):
        if isinstance(node, list):
            node = node[int(p)]
        elif isinstance(node, dict) and p in node:
            node = node[p]
        else:
            raise SystemExit(f"FAIL-LOUD: registry path missing: {path}")
    return node

def num(v, d):
    s = f"{v:.{d}f}"
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace("-", "\u2212")

FMT = {
    "f1": lambda v: num(v, 1), "f2": lambda v: num(v, 2), "f3": lambda v: num(v, 3),
    "pct0": lambda v: f"{100 * v:.0f}%", "pct1": lambda v: f"{100 * v:.1f}%",
    "int": lambda v: f"{int(round(v)):,}",
    "ci3": lambda v: f"[{num(v[0], 3)}, {num(v[1], 3)}]", "ci2": lambda v: f"[{num(v[0], 2)}, {num(v[1], 2)}]",
    "neg3": lambda v: num(-v, 3), "raw": lambda v: str(v),
}

def fill(text, where="text"):
    def rep(m):
        path, fmt = m.group(1), m.group(2)
        v = get(path)
        out = FMT[fmt](v)
        TRACE.append({"where": where, "path": path, "fmt": fmt, "value": v, "rendered": out})
        return out
    return re.sub(r"\{\{([^|}]+)\|(\w+)\}\}", rep, text)

# ---------------- source ----------------
SRC = "\n\n".join(open(f).read() for f in sorted(glob.glob(f"{SRCDIR}/manuscript_source_*.md")))

# citations: Vancouver numbering by first appearance
ORDER = []
for m in re.finditer(r"\[(@[^\]]+)\]", SRC):
    for k in m.group(1).split(";"):
        k = k.strip().lstrip("@")
        if k not in ORDER:
            ORDER.append(k)
NUMOF = {k: i + 1 for i, k in enumerate(ORDER)}

def cite_str(keys):
    ns = sorted(NUMOF[k] for k in keys)
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
            j += 1
        out.append(f"{ns[i]}\u2013{ns[j]}" if j - i >= 2 else (f"{ns[i]},{ns[j]}" if j == i + 1 else f"{ns[i]}"))
        i = j + 1
    return "[" + ",".join(out) + "]"

def ad_key(k):
    if k in ADMETA:
        return ADMETA[k]["cite"], ADMETA[k]["year"]
    e = CV[k]; fams = [f for f, g in e["authors"]]
    lab = fams[0] if len(fams) == 1 else (f"{fams[0]} and {fams[1]}" if len(fams) == 2 else f"{fams[0]} et al.")
    return lab, str(e["year"])

if STYLE == "authordate":
    ORDER = sorted(ORDER, key=lambda k: (ad_key(k)[0].lower(), ad_key(k)[1], k))
    SUFFIX, seen = {}, {}
    for k in ORDER:
        seen.setdefault(ad_key(k), []).append(k)
    for grp in seen.values():
        for i, k in enumerate(grp):
            SUFFIX[k] = "abcdefghij"[i] if len(grp) > 1 else ""

    def cite_str(keys):
        ks = sorted(keys, key=lambda k: (ad_key(k)[1], ad_key(k)[0].lower()))
        return "(" + "; ".join(f"{ad_key(k)[0]}, {ad_key(k)[1]}{SUFFIX[k]}" for k in ks) + ")"

SRC = re.sub(r"\[(@[^\]]+)\]", lambda m: cite_str([k.strip().lstrip("@") for k in m.group(1).split(";")]), SRC)

# figure / table numbering by first textual citation
FMAP, TMAP = {}, {}
for m in re.finditer(r"Figure (\d)|Table (\d)|\[\[(FIG|TAB):(\w+)\]\]", SRC):
    if m.group(1) and f"fig{m.group(1)}" not in FMAP:
        FMAP[f"fig{m.group(1)}"] = len(FMAP) + 1
    elif m.group(2) and f"t{m.group(2)}" not in TMAP:
        TMAP[f"t{m.group(2)}"] = len(TMAP) + 1
    elif m.group(3):
        d = FMAP if m.group(3) == "FIG" else TMAP
        if m.group(4) not in d:
            raise SystemExit(f"FAIL-LOUD: {m.group(4)} placed before its first citation")
SRC = re.sub(r"Figure (\d)", lambda m: f"Figure {FMAP['fig' + m.group(1)]}", SRC)
SRC = re.sub(r"Table (\d)", lambda m: f"Table {TMAP['t' + m.group(1)]}", SRC)
SRC = fill(SRC)
for bad in ["{{", "}}", "[@", "**", "__"]:
    if bad in SRC:
        raise SystemExit(f"FAIL-LOUD: unresolved token {bad}")

# ---------------- references (Vancouver) ----------------
def vauthor(fam, giv):
    ini = "".join(p[0] for p in re.split(r"[\s\-\.]+", giv or "") if p)
    return f"{fam} {ini}".strip()

def vref(k):
    if k in ND:
        return ND[k]
    e = CV.get(k)
    if not e or not e.get("ok"):
        raise SystemExit(f"FAIL-LOUD: reference {k} not verified")
    au = [vauthor(f, g) for f, g in e["authors"]]
    au = (", ".join(au[:6]) + ", et al.") if len(au) > 6 else ", ".join(au)
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", e["title"])).strip().rstrip(".")
    cont = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", e["container"] or "").replace("&amp;", "&")).strip()
    if e["type"] in ("book", "monograph"):
        pub = e.get("publisher") or ""
        return f"{au}. {title}. {pub}; {e['year']}. doi:{e['doi']}"
    loc = f"{e['year']}"
    if e.get("volume"):
        loc += f";{e['volume']}"
        if e.get("issue"):
            loc += f"({e['issue']})"
    pg = e.get("page") or e.get("article")
    if pg:
        loc += ":" + pg.replace("-", "\u2013")
    return f"{au}. {title}. {cont}. {loc}. doi:{e['doi']}"

def aref(k):
    if k in ADMETA:
        return ADMETA[k]["ref"].replace("{YEAR}", ADMETA[k]["year"] + SUFFIX[k])
    e = CV.get(k)
    if not e or not e.get("ok"):
        raise SystemExit(f"FAIL-LOUD: reference {k} not verified")
    def nm(fam, giv):
        ini = ".".join(p[0] for p in re.split(r"[\s\-\.]+", giv or "") if p)
        return f"{fam}, {ini}." if ini else fam
    au = [nm(f, g) for f, g in e["authors"]]
    au = au[0] if len(au) == 1 else ", ".join(au[:-1]) + ", " + au[-1]
    title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", e["title"])).strip().rstrip(".")
    cont = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", e["container"] or "").replace("&amp;", "&")).strip()
    yr = f"{e['year']}{SUFFIX[k]}"
    if e["type"] in ("book", "monograph"):
        return f"{au}, {yr}. {title}. {e.get('publisher') or ''}. https://doi.org/{e['doi']}"
    loc = cont
    if e.get("volume"):
        loc += f" {e['volume']}" + (f" ({e['issue']})" if e.get("issue") else "")
    pg = e.get("page") or e.get("article")
    if pg:
        loc += ", " + pg.replace("-", "\u2013")
    return f"{au}, {yr}. {title}. {loc}. https://doi.org/{e['doi']}"

REFS = [aref(k) for k in ORDER] if STYLE == "authordate" else [vref(k) for k in ORDER]

# ---------------- math ----------------
GREEK = {"sigma": "\u03c3", "kappa": "\u03ba", "rho": "\u03c1", "Delta": "\u0394", "cup": "\u222a", "ge": "\u2265", "in": "\u2208",
         "le": "\u2264", "#": "#", "{": "{", "}": "}", "quad": "\u2003\u2003", ",": "\u2009"}
PLAINCMD = {"Pr", "max", "argmax"}
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"

def mel(tag):
    return OxmlElement(f"m:{tag}")

def mrun(t, plain=False):
    r = mel("r")
    if plain:
        rp = mel("rPr"); s = mel("sty"); s.set(qn("m:val"), "p"); rp.append(s); r.append(rp)
    wr = OxmlElement("w:rPr"); f = OxmlElement("w:rFonts")
    for a in ("w:ascii", "w:hAnsi"):
        f.set(qn(a), "Cambria Math")
    wr.append(f); r.append(wr)
    te = mel("t"); te.text = t; te.set(qn("xml:space"), "preserve"); r.append(te)
    return r

def tokenize(s):
    return re.findall(r"\\[a-zA-Z]+|\\[#{},]|[{}_^]|\s+|.", s)

def parse(toks, i=0, stop=None):
    out = []
    while i < len(toks):
        t = toks[i]
        if t == stop:
            return out, i + 1
        if t.isspace():
            i += 1; continue
        if t == "{":
            grp, i = parse(toks, i + 1, "}")
            atom = ("grp", grp)
        elif t in ("\\text", "\\mathrm"):
            j = i + 2; buf = ""
            while toks[j] != "}":
                buf += toks[j]; j += 1
            atom = ("plain", buf); i = j + 1
        elif t == "\\frac":
            a, i = parse(toks, i + 2, "}"); b, i = parse(toks, i + 1, "}")
            atom = ("frac", a, b)
        elif t.startswith("\\") and t[1:] in PLAINCMD:
            atom = ("op", "arg\u2009max" if t == "\\argmax" else t[1:]); i += 1
        elif t.startswith("\\"):
            atom = ("sym", GREEK[t[1:]]); i += 1
        elif t == "-":
            atom = ("sym", "\u2212"); i += 1
        else:
            atom = ("sym", t); i += 1
        if i < len(toks) and toks[i] in ("_", "^"):
            kind = toks[i]
            if toks[i + 1] == "{":
                sub, i = parse(toks, i + 2, "}")
            else:
                sub, i = [("sym", toks[i + 1])], i + 2
            if atom[0] == "op" and kind == "_":
                atom = ("lim", atom, sub)
            else:
                atom = ("sub" if kind == "_" else "sup", atom, sub)
        out.append(atom)
    return out, i

def omml(nodes):
    els = []
    for n in nodes:
        k = n[0]
        if k == "sym":
            els.append(mrun(n[1]))
        elif k in ("plain", "op"):
            els.append(mrun(n[1], plain=True))
        elif k == "grp":
            els.extend(omml(n[1]))
        elif k == "frac":
            f = mel("f"); a = mel("num"); b = mel("den")
            for x in omml(n[1]): a.append(x)
            for x in omml(n[2]): b.append(x)
            f.extend([a, b]); els.append(f)
        elif k in ("sub", "sup"):
            e = mel("sSub" if k == "sub" else "sSup"); base = mel("e")
            for x in omml([n[1]]): base.append(x)
            s = mel("sub" if k == "sub" else "sup")
            for x in omml(n[2]): s.append(x)
            e.extend([base, s]); els.append(e)
        elif k == "lim":
            e = mel("limLow"); base = mel("e")
            for x in omml([n[1]]): base.append(x)
            l = mel("lim")
            for x in omml(n[2]): l.append(x)
            e.extend([base, l]); els.append(e)
    return els

def omath(tex):
    o = mel("oMath")
    for e in omml(parse(tokenize(tex))[0]):
        o.append(e)
    return o

def plain_math(tex):
    s = re.sub(r"\\(text|mathrm)\{([^}]*)\}", r"\2", tex)
    s = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"\1/(\2)", s)
    s = s.replace("\\argmax", "argmax").replace("\\Pr", "Pr").replace("\\max", "max")
    for k, v in GREEK.items():
        s = s.replace("\\" + k, v if k not in ("{", "}") else k)
    s = s.replace("^{*}", "*").replace("^*", "*").replace("-", "\u2212")
    s = re.sub(r"_\{([^}]*)\}", r"_\1", s)
    return re.sub(r"\s+", " ", s).strip()

EQS = {
    "selection": r"j^{*}(o)=\argmax_{x\in\{o\}\cup C_r(o)} A(x),\quad G(o)=A(j^{*}(o))-A(o)",
    "kk1": r"\Pr[G(o)>0]=\frac{k}{k+1}",
    "detour": r"D_j=d(o,j)+d(j,q)-d(o,q)",
    "net": r"\mathrm{NI}_r=\Pr[\Delta Y_p>0]-\Pr[\Delta Y_p<0]",
}
EQNUM = {}
for m in re.finditer(r"\[\[EQ:(\w+)\]\]", SRC):
    EQNUM.setdefault(m.group(1), len(EQNUM) + 1)

# ---------------- captions and tables ----------------
R = REG["radii_m"]
FIGCAP = {
    "fig1": "Evidence hierarchy for constructed spatial selectors. Levels 1\u20133 can be established with the score alone; Level 4 requires an outcome that was not used to build, tune or select the score; Level 5 (operational or causal validity) was not established in this study.",
    "fig2": "Tokyo self-improvement against the search-space expectation. (a) Share of origins whose selection increased the frozen COMB score, with 95% origin-clustered bootstrap intervals; the zero-order expectation k/(k + 1) averaged over origins from reconstructed candidate counts; and score-permutation nulls (500 permutations) for two periods. (b) Mean score gain, in standard-deviation units, under the real and permuted scores.",
    "fig3": "External validation in NYC and Singapore, shown in separate panels because the outcomes differ. Net improvement is P(better) \u2212 P(worse) on (a) realized yellow-taxi pickup intensity (June 2016) and (b) vacant taxis within 100 m (November 2026, repaired geometry). Error bars are 95% bootstrap intervals (origin-clustered in NYC; day-by-origin crossed in Singapore). Random feasible choice is the exact expectation over the decision set; shaded bands show permuted-score nulls.",
    "fig6": "Net improvement against mean selected walking distance (stays included) in (a) NYC and (b) Singapore. Points are labeled with the search radius and the share of origin-periods in which the selector chose to stay. Outcome units differ between panels and are not comparable.",
    "fig4": "Frozen selector compared with a heuristic and nulls on the same decision sets in (a) NYC and (b) Singapore. Nearest major road chooses the nearest reachable segment of the highest road class; road class only (Singapore) is the ROAD specification used as a selector; random feasible is the exact expectation over the decision set.",
    "fig5": "Representation robustness of the external results. (a) NYC net improvement by attachment tolerance (primary 15 m in bold). (b) NYC net improvement by walk-graph densification with a stay option (primary 10 m in bold). (c) Singapore repaired representation at attachment tolerances of 10, 15 and 25 m and without the central business district origin restriction, with the superseded unrepaired estimate for comparison.",
}
FIGFILE = {k: f"{FIGDIR}/{f}" for k, f in [("fig1", "fig1_evidence_hierarchy.png"), ("fig2", "fig2_tokyo_search_space.png"),
           ("fig3", "fig3_external_validation.png"), ("fig6", "fig6_distance_frontier.png"), ("fig4", "fig4_heuristics_nulls.png"),
           ("fig5", "fig5_representation_robustness.png")]}

if os.environ.get("MS_CAPTIONS"):
    FIGCAP.update(json.load(open(os.environ["MS_CAPTIONS"])))

def T(s):
    return fill(s, where="table")

def table_defs():
    t = {}
    t["t1"] = ("Study architecture: roles, outcomes and support of the three city components.",
        ["City", "Role (evidence level)", "Independent outcome", "Period", "Analytic support", "Not addressed"],
        [["Tokyo", "Proxy construction; search-space and internal-structure case (Levels 1\u20133)", "None (constructed proxy only)", "Not applicable",
          T("{{tokyo/n_origins|int}} origins; {{tokyo/n_segments_hail_ok|int}} hail-feasible segments"), "Usefulness beyond the score"],
         ["NYC", "External validation (Level 4)", "Realized yellow-taxi pickups per hour per 100 m of street", os.environ.get("MS_NYC_PERIOD_LABEL", "June 2016 (April 2016 replication)"),
          T("{{nyc/n_attached_primary|int}} origins; {{nyc/outcome_cleaning/2016-06/rows_snapped_50m|int}} pickups"), "Separation of demand from supply; waiting time"],
         ["Singapore", "External validation (Level 4)", "Vacant taxis within 100 m of the segment midpoint", "November 2026",
          T("{{singapore/retained_origins_primary|int}} origins; {{singapore/support/n_blocks|int}} hourly blocks on {{singapore/support/n_days|int}} days"), "Demand, hail success, waiting time"]],
        "Levels refer to the evidence hierarchy in Figure 1. Origins are those analyzed in the primary representation.")
    t["t2"] = ("Elements of the proxy that were frozen and elements that were city-specific.",
        ["Element", "Tokyo (construction)", "NYC and Singapore"],
        [["Specifications and weights (ROAD, ATTR, PROXY, COMB)", "Defined", "Frozen; COMB primary"],
         ["Kernel bandwidth", T("{{tokyo/kernel_sigma_m|int}} m"), "Frozen"],
         ["Temporal profile", T("Tokyo Taxi Center user-monitor survey (n = {{tokyo/config/monitor_survey_n|int}})"), "Frozen (Tokyo profile retained)"],
         ["Periods, radii, origin sampling", T("10 periods; 100/200/300/500 m; {{tokyo/n_origins|int}} origins, seed {{tokyo/seed|int}}"), "Frozen"],
         ["Road network and points of interest", "OSM; stations from National Land Numerical Information", "City OSM snapshot dated to the outcome period; stations from OSM"],
         ["Walk-network representation", T("Attachment tolerance {{tokyo/attach_tolerance_m|int}} m; no stay option"), T("Audited per city: stay option; tolerance {{nyc/primary_tolerance_m|int}} m; NYC {{nyc/densification_m|int}} m densification; Singapore barrier-aware repair")],
         ["Hail feasibility", "Motorways, trunk roads and pedestrian ways excluded", "Same rule; Singapore restricted central business district roads excluded as origins"]],
        "OSM, OpenStreetMap. No outcome from NYC or Singapore was used to construct, weight or select the proxy.")
    rows = []
    for r in R:
        s = str(r)
        rows.append([f"{r} m", T(f"{{{{tokyo/by_radius/{s}/k_mean|f1}}}}"), T(f"{{{{tokyo/by_radius/{s}/theory_k_over_k1|f3}}}}"),
                     T(f"{{{{tokyo/by_radius/{s}/self_improve|f3}}}} {{{{tokyo/by_radius/{s}/self_improve_ci|ci3}}}}"),
                     T(f"{{{{tokyo/by_radius/{s}/perm/weekday_17/null_frac|f3}}}}"), T(f"{{{{tokyo/by_radius/{s}/perm/weekday_17/emp_p_frac|f3}}}}"),
                     T(f"{{{{nyc/k_alt_mean_primary/{s}|f1}}}}")])
    t["t3"] = ("Self-improvement and the search-space expectation.",
        ["Radius", "Tokyo mean k", "Tokyo k/(k + 1)", "Tokyo observed share [95% CI]", "Tokyo permutation null", "One-sided p", "NYC mean k"],
        rows, "k, number of reachable alternatives per origin; k/(k + 1) averaged over origins. Observed share: origins whose selection increased the COMB score. Permutation null and p: weekday 17:00 period, 500 permutations. NYC k: primary representation.")
    rows = []
    for city, key in [("NYC", "nyc"), ("Singapore", "singapore")]:
        rows.append([city, "", "", "", "", "", ""])
        for r in R:
            s = str(r)
            if key == "nyc":
                rows.append([f"{r} m", T(f"{{{{nyc/by_radius/{s}/net_improve|f3}}}} {{{{nyc/by_radius/{s}/net_improve_ci|ci3}}}}"),
                    T(f"{{{{nyc/by_radius/{s}/random_net|f3}}}}"), T(f"{{{{nyc/by_radius/{s}/perm_net_mean|f3}}}}"), T(f"{{{{nyc/by_radius/{s}/nm_net|f3}}}}"),
                    T(f"{{{{nyc/by_radius/{s}/stay_share|f3}}}}"), T(f"{{{{nyc/by_radius/{s}/walk_m_mean|int}}}}")])
            else:
                rows.append([f"{r} m", T(f"{{{{singapore/by_radius/{s}/net|f3}}}} {{{{singapore/by_radius/{s}/net_ci|ci3}}}}"),
                    T(f"{{{{singapore/by_radius/{s}/random_net|f3}}}}"), T(f"{{{{singapore/by_radius/{s}/perm_global/null_mean|f3}}}}"), T(f"{{{{singapore/by_radius/{s}/nearest_major_net|f3}}}}"),
                    T(f"{{{{singapore/by_radius/{s}/stay_fraction|f3}}}}"), T(f"{{{{singapore/by_radius/{s}/mean_walk_m|int}}}}")])
    t["t4"] = ("External results of the frozen selector by city and search radius.",
        ["Radius", "Net improvement [95% CI]", "Random feasible", "Permutation mean", "Nearest major road", "Stay share", "Mean walk (m)"],
        rows, T("Net improvement, P(better) \u2212 P(worse) on the city outcome; the two cities' values measure different outcomes and are not comparable or pooled. Permutation p = {{nyc/by_radius/100/perm_net_p|f3}} at every radius in both cities (global permutations). Mean walk includes stays."))
    t["t5"] = ("Evidence by level and city.",
        ["Level", "Tokyo", "NYC", "Singapore"],
        [["0 Representation and computation", "Candidate sets reconstructed; stored selections reproduced", "Densification, tolerance and stay option audited", "Geometry audited and repaired; rule-based, compared with a blinded human audit"],
         ["1 Self-optimization", "Near-universal at 200 m and beyond", "Expected by construction", "Expected by construction"],
         ["2 Search-space null", "Close to k/(k + 1) and the permutation null; gain below null", "Random and permuted selections near zero on outcome", "Random and permuted selections near zero on outcome"],
         ["3 Internal structure", "Specifications and bandwidths compared", "Not the purpose", "Not the purpose"],
         ["4 Independent outcome", "Not available", "Supported for realized pickups; road hierarchy carries much of it", "Supported for vacant-taxi supply; road hierarchy carries much of it"],
         ["5 Operational or causal", "Not established", "Not established", "Not established"]],
        "Entries summarize Sections 4.1\u20134.7. Supported means that the frozen selector improved the outcome with intervals above zero and exceeded random and permutation nulls at every radius.")
    return t

TABLES = table_defs()

# ---------------- DOCX helpers ----------------
def set_run_font(run, size=12, bold=None, italic=None):
    run.font.name = "Times New Roman"; run.font.size = Pt(size); run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr(); rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts"); rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(a), "Times New Roman")
    if bold is not None: run.bold = bold
    if italic is not None: run.italic = italic

def add_text(p, text, size=12, bold=None, italic=None):
    if "\n" in text or "\r" in text:
        raise SystemExit("FAIL-LOUD: hard line break inside run: " + repr(text[:120]))
    for i, seg in enumerate(re.split(r"\\\((.+?)\\\)", text)):
        if i % 2 == 0:
            if seg:
                set_run_font(p.add_run(seg), size, bold, italic)
        else:
            p._p.append(omath(seg))

def para(doc, text="", size=12, bold=None, italic=None, align=None, space_after=6, keep=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format; pf.space_after = Pt(space_after); pf.space_before = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.DOUBLE if size >= 12 else WD_LINE_SPACING.SINGLE
    if align: p.alignment = align
    if keep: pf.keep_with_next = True
    if text: add_text(p, text, size, bold, italic)
    return p

def page_number_footer(doc):
    p = doc.sections[0].footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(); set_run_font(r, 10)
    for t, txt in [("begin", None), (None, "PAGE"), ("end", None)]:
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._element.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._element.append(e)

def add_table(doc, key):
    cap, hdr, rows, note = TABLES[key]
    n = TMAP[key]
    p = para(doc, size=10, keep=True, space_after=3)
    set_run_font(p.add_run(f"Table {n}. "), 10, bold=True); add_text(p, cap, 10)
    tb = doc.add_table(rows=1 + len(rows), cols=len(hdr)); tb.style = "Table Grid"; tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(hdr):
        c = tb.rows[0].cells[j]; c.paragraphs[0].paragraph_format.space_after = Pt(0)
        add_text(c.paragraphs[0], h, 10, bold=True)
    tb.autofit = False
    lens = [max([len(hdr[j])] + [len(r[j]) for r in rows]) for j in range(len(hdr))]
    lens = [min(max(L, 6), 60) for L in lens]
    widths = [6.5 * L / sum(lens) for L in lens]
    for rw in tb.rows:
        for j, c in enumerate(rw.cells):
            c.width = Inches(widths[j])
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = tb.rows[i + 1].cells[j]; c.paragraphs[0].paragraph_format.space_after = Pt(0)
            add_text(c.paragraphs[0], v, 10, bold=(j == 0 and all(x == "" for x in row[1:])))
    para(doc, note, size=10, space_after=12)

def add_figure(doc, key):
    n = FMAP[key]
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(FIGFILE[key], width=Inches(6.0))
    c = para(doc, size=10, space_after=12)
    set_run_font(c.add_run(f"Figure {n}. "), 10, bold=True); add_text(c, FIGCAP[key], 10)

def add_eq(doc, name):
    p = doc.add_paragraph(); pf = p.paragraph_format
    pf.tab_stops.add_tab_stop(Inches(3.25), WD_TAB_ALIGNMENT.CENTER); pf.tab_stops.add_tab_stop(Inches(6.5), WD_TAB_ALIGNMENT.RIGHT)
    set_run_font(p.add_run("\t"), 12); p._p.append(omath(EQS[name])); set_run_font(p.add_run(f"\t({EQNUM[name]})"), 12)

# ---------------- build ----------------
def parse_src():
    blocks = [b.strip() for b in re.split(r"\n\s*\n", SRC) if b.strip()]
    meta, body, abstract, inabs = {}, [], [], False
    for b in blocks:
        if b.startswith("%TITLE "): meta["title"] = b[7:].strip(); continue
        if b.startswith("%ABSTRACT"):
            inabs = True; b = b[len("%ABSTRACT"):].strip()
            if not b: continue
        if inabs:
            if b.endswith("%END"):
                b = b[:-4].strip(); inabs = False
            if b: abstract.append(b)
            continue
        if b.startswith("%KEYWORDS "): meta["keywords"] = b[10:].strip(); continue
        body.append(b)
    for b in body + abstract:
        if "\n" in b and not b.startswith("#"):
            raise SystemExit(f"FAIL-LOUD: manual line break in paragraph: {b[:60]}")
    return meta, abstract, body

META, ABSTRACT, BODY = parse_src()

def build_docx(path):
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12); st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for s in doc.sections:
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Inches(1.0)
    page_number_footer(doc)
    para(doc, META["title"], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
    for line in ([] if BLIND else [AM["author"], AM["affiliation"], f"Correspondence: {AM['email']}; ORCID: https://orcid.org/{AM['orcid']}"]):
        para(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    para(doc, "", space_after=6)
    para(doc, "Abstract", bold=True, keep=True)
    for a in ABSTRACT: para(doc, a)
    p = para(doc); set_run_font(p.add_run("Keywords: "), 12, bold=True); add_text(p, META["keywords"], 12)
    doc.add_page_break()
    for b in BODY:
        if b == "%BACKMATTER": continue
        m = re.match(r"\[\[(EQ|FIG|TAB):(\w+)\]\]$", b)
        if m:
            {"EQ": add_eq, "FIG": add_figure, "TAB": add_table}[m.group(1)](doc, m.group(2)); continue
        if b.startswith("## "): para(doc, b[3:], bold=True, italic=True, keep=True); continue
        if b.startswith("# "): para(doc, b[2:], bold=True, keep=True); continue
        para(doc, b)
    para(doc, "References", bold=True, keep=True)
    for i, r in enumerate(REFS):
        p = para(doc, r if STYLE == "authordate" else f"{i + 1}. {r}", space_after=3)
        p.paragraph_format.left_indent = Inches(0.35); p.paragraph_format.first_line_indent = Inches(-0.35)
    if BLIND:
        doc.core_properties.author = ""; doc.core_properties.last_modified_by = ""
    doc.save(path)

def eq_plain(name):
    return f"{plain_math(EQS[name])}    ({EQNUM[name]})"

def table_plain(key):
    cap, hdr, rows, note = TABLES[key]
    out = [f"Table {TMAP[key]}. {cap}", " | ".join(hdr)] + [" | ".join(r) for r in rows] + [note]
    return "\n".join(plain_math_inline(x) for x in out)

def plain_math_inline(s):
    return re.sub(r"\\\((.+?)\\\)", lambda m: plain_math(m.group(1)), s)

def build_plain(path):
    L = [META["title"], ""] + ([] if BLIND else [AM["author"], AM["affiliation"], ""]) + ["Abstract", ""] + [plain_math_inline(a) + "\n" for a in ABSTRACT]
    L += ["Keywords: " + META["keywords"], ""]
    for b in BODY:
        if b == "%BACKMATTER": continue
        m = re.match(r"\[\[(EQ|FIG|TAB):(\w+)\]\]$", b)
        if m:
            k, v = m.groups()
            L.append(eq_plain(v) if k == "EQ" else (f"Figure {FMAP[v]}. {plain_math_inline(FIGCAP[v])}" if k == "FIG" else table_plain(v)))
        else:
            L.append(plain_math_inline(re.sub(r"^#+ ", "", b)))
        L.append("")
    L += ["References", ""] + [r if STYLE == "authordate" else f"{i + 1}. {r}" for i, r in enumerate(REFS)]
    open(path, "w").write("\n".join(L) + "\n")

def build_tables_docx(path):
    doc = Document(); st = doc.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
    for k in sorted(TMAP, key=TMAP.get):
        add_table(doc, k)
    if BLIND:
        doc.core_properties.author = ""; doc.core_properties.last_modified_by = ""
    doc.save(path)

def build_pptx(path):
    from pptx import Presentation
    from pptx.util import Inches as PI, Pt as PP
    from pptx.dml.color import RGBColor as PR
    prs = Presentation(); prs.slide_width = PI(13.333); prs.slide_height = PI(7.5)
    blank = prs.slide_layouts[6]
    def txt(sl, s, top, size=12, h=0.9):
        tb = sl.shapes.add_textbox(PI(0.5), PI(top), PI(12.3), PI(h)); tf = tb.text_frame; tf.word_wrap = True
        r = tf.paragraphs[0].add_run(); r.text = s; r.font.size = PP(size); r.font.name = "Times New Roman"; r.font.color.rgb = PR(0, 0, 0)
    for k in sorted(FMAP, key=FMAP.get):
        sl = prs.slides.add_slide(blank)
        pic = sl.shapes.add_picture(FIGFILE[k], PI(0.5), PI(0.3), height=PI(5.6))
        if pic.width > PI(12.3):
            ratio = PI(12.3) / pic.width; pic.width = PI(12.3); pic.height = int(pic.height * ratio)
        txt(sl, f"Figure {FMAP[k]}. {plain_math_inline(FIGCAP[k])}", 6.1, 12, 1.2)
    for k in sorted(TMAP, key=TMAP.get):
        cap, hdr, rows, note = TABLES[k]
        sl = prs.slides.add_slide(blank); txt(sl, f"Table {TMAP[k]}. {cap}", 0.2, 14, 0.6)
        sh = sl.shapes.add_table(len(rows) + 1, len(hdr), PI(0.5), PI(0.9), PI(12.3), PI(0.3 * (len(rows) + 1))).table
        for j, h in enumerate(hdr):
            sh.cell(0, j).text = plain_math_inline(h)
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                sh.cell(i + 1, j).text = plain_math_inline(v)
        for i in range(len(rows) + 1):
            for j in range(len(hdr)):
                for pgh in sh.cell(i, j).text_frame.paragraphs:
                    for r in pgh.runs:
                        r.font.size = PP(10 if len(rows) < 8 else 9); r.font.name = "Times New Roman"
        txt(sl, plain_math_inline(note), 6.6, 10, 0.8)
    prs.save(path)

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

if __name__ == "__main__":
    subprocess.run(["python3" if not os.path.exists(os.path.expanduser("~/venv_nyc/bin/python")) else os.path.expanduser("~/venv_nyc/bin/python"),
                    f"{RC}/scripts/make_figures.py"], check=True)
    D = f"{OUTDIR}/{PREFIX}_MANUSCRIPT.docx"
    build_docx(D)
    build_plain(f"{OUTDIR}/{PREFIX}_MANUSCRIPT_PLAIN.txt")
    build_tables_docx(f"{OUTDIR}/{PREFIX}_TABLES_EDITABLE.docx")
    build_pptx(f"{OUTDIR}/{PREFIX}_FIGURES_TABLES_EDITABLE.pptx")
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUTDIR, D], check=True, capture_output=True)
    main_words = 0; inmain = False
    for b in BODY:
        if b.startswith("# 1 "): inmain = True
        if b == "%BACKMATTER": inmain = False
        if inmain and not b.startswith("[["):
            main_words += len(plain_math_inline(re.sub(r"^#+ ", "", b)).split())
    man = {"generated_utc": datetime.datetime.utcnow().isoformat() + "Z", "registry_sha256": sha(REGP),
           "title": META["title"], "abstract_words": sum(len(plain_math_inline(a).split()) for a in ABSTRACT),
           "main_text_words_intro_to_conclusion": main_words, "n_references": len(REFS), "reference_order": ORDER,
           "figure_numbering": FMAP, "table_numbering": TMAP, "equation_numbering": EQNUM, "n_registry_values_rendered": len(TRACE),
           "outputs": {os.path.basename(p): sha(p) for p in [D, f"{OUTDIR}/{PREFIX}_MANUSCRIPT.pdf", f"{OUTDIR}/{PREFIX}_MANUSCRIPT_PLAIN.txt",
                       f"{OUTDIR}/{PREFIX}_TABLES_EDITABLE.docx", f"{OUTDIR}/{PREFIX}_FIGURES_TABLES_EDITABLE.pptx"]},
           "figures": {k: sha(v) for k, v in FIGFILE.items()}}
    json.dump(man, open(f"{OUTDIR}/manuscript_build_manifest.json", "w"), indent=1)
    json.dump(TRACE, open(f"{OUTDIR}/manuscript_value_trace.json", "w"), indent=1, default=str)
    print(json.dumps({k: man[k] for k in ("abstract_words", "main_text_words_intro_to_conclusion", "n_references", "figure_numbering", "table_numbering", "n_registry_values_rendered")}))
