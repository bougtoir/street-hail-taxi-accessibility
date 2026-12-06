#!/usr/bin/env python3
"""Title page, Highlights and cover letter for the JTG submission. Numbers come from the
manuscript registry; author metadata from analysis/author_meta.json."""
import os, re, json
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
AM = json.load(open(f"{ROOT}/analysis/author_meta.json"))
OUT = f"{ROOT}/jtg/build"
TITLE = open(f"{ROOT}/jtg/src/manuscript_source_1.md").readline().replace("%TITLE", "").strip()
TRACE = {}

def get(path):
    v = REG
    for k in path.split("/"):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return v

def fmt(m):
    path, f = m.group(1), m.group(2)
    v = get(path); TRACE[m.group(0)] = v
    if f in ("f2", "f3"): return f"{v:.{f[1]}f}"
    if f == "int": return f"{int(v):,}"
    if f == "pct0": return f"{100 * v:.0f}%"
    raise ValueError(f)

def fill(s): return re.sub(r"\{\{([^|}]+)\|([a-z0-9]+)\}\}", fmt, s)

def new_doc():
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12); st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    cp = d.core_properties; cp.author = ""; cp.last_modified_by = ""; cp.comments = ""; cp.title = ""; cp.keywords = ""
    return d

def para(d, text, bold=False):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.color.rgb = RGBColor(0, 0, 0)
    return p

HIGHLIGHTS = [
    "Searching more reachable candidates inflates a spatial selector's self-improvement",
    "Tokyo self-improvement tracked the k/(k+1) expectation set by reachable-set size",
    "A frozen proxy chose segments with more NYC pickups and Singapore vacant taxis",
    "Random and permuted choices from the same reachable sets gave near-zero gains",
    "Road hierarchy carried much of the signal; no universal optimal radius emerged",
]

COVER = [
    "Dear Editor,",
    "I am pleased to submit the manuscript entitled \u201c{TITLE}\u201d for consideration as a research article in the Journal of Transport Geography.",
    "Spatial decision-support tools for mobility usually work by searching the locations a traveler can reach and recommending the one with the highest score. The manuscript addresses a problem that this creates. When a score is maximized over a reachable set, improvement in that score is nearly guaranteed: if an origin and k exchangeable candidates are compared, a candidate beats the origin with probability k/(k+1). Because k is determined by the search radius, the density and hierarchy of the street network and the rules that decide which locations a pedestrian can reach, the apparent gain of a selector is partly a property of transport geography rather than of the information in the score. Self-improvement under the constructing score is therefore an internal property of optimization, not evidence of transport usefulness.",
    "I use street-hail relocation, in which a traveler walks a short distance before hailing a taxi, to separate this search effect from information that survives into independently observed transport outcomes. A proxy for street-level taxi opportunity was built in Tokyo from public inputs and frozen before it was applied elsewhere. In Tokyo, where no street-level outcome exists, the selector improved its own score for {{tokyo/by_radius/100/self_improve|pct0}}\u2013{{tokyo/by_radius/500/self_improve|pct0}} of origins, close to the expectation computed from reconstructed candidate counts and to a permutation null. In New York City the selected segments had higher realized yellow-taxi pickup intensity (net improvement {{nyc/by_radius/100/net_improve|f2}}\u2013{{nyc/by_radius/500/net_improve|f2}} across 100\u2013500 m search radii), and in Singapore they had more observed vacant taxis (net improvement {{singapore/by_radius/100/net|f2}}\u2013{{singapore/by_radius/500/net|f2}}). Random choices and permuted scores searching the same reachable sets gave values near zero. The two external outcomes measure different things, realized matches and vacant supply, so the cities are used as complementary urban transport outcomes rather than as replications.",
    "The results are reported with their limits. External gains rose with search radius at diminishing rates while selected walking distances rose, but the location of the bend depended on network representation, so no universal optimal radius is proposed. Road hierarchy carried much of the external signal, and the combined score added to it mainly at longer radii. The NYC effect size depended on how candidates were attached to the walk network, and the Singapore primary analysis uses a conservative, rule-based definition of pedestrian access that a blinded human audit showed to be stricter than human judgment. Waiting times and hail success were not observed, and no causal effect of relocation is claimed.",
    "I believe the manuscript fits the Journal of Transport Geography because its central argument is geographical: the value of searching farther depends on the geography of reachable mobility opportunities, the network that connects them and whether a spatial selector improves independent transport outcomes rather than merely its own score. It contributes to the journal's interests in the geography of urban mobility, accessibility and walking distance, the spatial organization of taxi operation, and geospatial methods applied to digital mobility data across cities.",
    "All analyses are scripted, and every number in the manuscript, tables and figures is generated from a canonical results registry. The code, derived data, canonical results and acquisition ledgers for third-party data are deposited in a public repository, with the link provided on the title page.",
    "This manuscript is original, has not been published previously and is not under consideration for publication elsewhere. I have no competing interests to declare, and this research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors. The use of an AI software agent in preparing the work is described in the declaration in the manuscript. I intend to publish under the journal's standard subscription route.",
    "Thank you for considering this submission.",
    "Sincerely,",
]

def main():
    # Title page
    d = new_doc()
    para(d, TITLE, bold=True)
    para(d, f"{AM['author']}\u1d43")
    para(d, f"\u1d43 {AM['affiliation']}")
    para(d, f"Corresponding author: {AM['author']}. Email: {AM['email']}. ORCID: https://orcid.org/{AM['orcid']}. Postal address: Data Science and AI Innovation Research Promotion Center, Shiga University, 1-1-1 Banba, Hikone, Shiga 522-8522, Japan.")
    para(d, "Acknowledgments", bold=True); para(d, "None.")
    para(d, "Declaration of competing interests", bold=True); para(d, "The author declares no competing interests.")
    para(d, "Funding", bold=True); para(d, "This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.")
    para(d, "Data and code availability", bold=True); para(d, "Public repository: https://github.com/bougtoir/street-hail-taxi-accessibility")
    d.save(f"{OUT}/JTG_TITLE_PAGE.docx")
    # Highlights
    for h in HIGHLIGHTS: assert len(h) <= 85, (len(h), h)
    d = new_doc(); para(d, "Highlights", bold=True)
    for h in HIGHLIGHTS: para(d, "\u2022 " + h)
    d.save(f"{OUT}/JTG_highlights.docx")
    # Cover letter
    d = new_doc(); body = [fill(c.replace("{TITLE}", TITLE)) for c in COVER]
    for b in body: para(d, b)
    para(d, AM["author"]); para(d, AM["affiliation"]); para(d, AM["email"])
    d.save(f"{OUT}/JTG_COVER_LETTER_FINAL.docx")
    words = sum(len(b.split()) for b in body)
    json.dump({"highlight_chars": [len(h) for h in HIGHLIGHTS], "cover_letter_words_body": words,
               "cover_values": TRACE, "title": TITLE}, open(f"{OUT}/jtg_docs_manifest.json", "w"), indent=1)
    print(json.dumps({"highlight_chars": [len(h) for h in HIGHLIGHTS], "cover_words": words}))

if __name__ == "__main__":
    main()
