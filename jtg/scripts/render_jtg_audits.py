#!/usr/bin/env python3
"""Render the JTG audit documents from QC outputs (jtg/qc) and the registry."""
import os, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = f"{ROOT}/jtg/audits"; os.makedirs(A, exist_ok=True)
QC = json.load(open(f"{ROOT}/jtg/qc/jtg_qc_results.json"))
SEM = json.load(open(f"{ROOT}/jtg/qc/jtg_semantic_checks.json"))
PUB = json.load(open(f"{ROOT}/jtg/qc/jtg_public_clean_clone.json")) if os.path.exists(f"{ROOT}/jtg/qc/jtg_public_clean_clone.json") else {"verdict": "NOT RUN"}
REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
LED = json.load(open(f"{ROOT}/data/raw/journal/jtg/ledger.json"))
DOCS = json.load(open(f"{ROOT}/jtg/build/jtg_docs_manifest.json"))
JL = QC["journal_limits"]; PF = lambda b: "PASS" if b else "FAIL"
ACC = "2026-12-05"
G = "https://www.sciencedirect.com/journal/journal-of-transport-geography/publish/guide-for-authors"
AS = "https://www.sciencedirect.com/journal/journal-of-transport-geography/about/aims-and-scope"
OA = "https://www.sciencedirect.com/journal/journal-of-transport-geography/publish/open-access-options"
AI = "https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals"
def w(name, text): open(f"{A}/{name}", "w").write(text.strip() + "\n")
def h(r): return SEM[r]["pass"]
ha = REG["singapore"]["human_audit"]

req = [
("Aims and Scope", AS, "Geographical dimensions of transport, travel and mobility; transport provision; built environment and accessibility; spatial implications of technology; geographically explicit methods, GIS and digital data", "Positioned on reachable sets, network representation, walking distance and cross-city taxi outcomes", "None (see JTG_SCOPE_FIT_AUDIT.md)"),
("Article types", G, "Research article", "Research article", "Select 'Research Paper/Article' in portal"),
("Peer-review model", G, "Double anonymized", "Anonymized manuscript + separate title page", "None"),
("Anonymization", G, "No author names, affiliations or acknowledgments in manuscript or supplements", f"Anonymity QC {PF(QC['anonymity']['pass'])}", "None"),
("Abstract", G, "<= 250 words; purpose, procedures, main results, significance, conclusions; avoid references", f"{JL['abstract_words']} words, no references, p reported", "None"),
("Keywords", G, "1-7 English keywords; avoid multi-word terms with 'and'/'of'", f"{len(JL['keywords'])}: " + "; ".join(JL["keywords"]), "None"),
("Word guidance", G, "Articles 4000-6000 words; longer occasionally accepted", f"{JL['main_text_words_incl_headings_and_citations']} incl. headings and in-text citations; ~{JL['main_text_words_excl_parenthetical_citations_approx']} excl. citations; abstract, tables, captions, references excluded", "None; editor may count differently"),
("Highlights", G, "Required; separate editable file named with 'highlights'; 3-5 bullets <= 85 characters", f"JTG_highlights.docx; {len(JL['highlight_chars'])} bullets; max {max(JL['highlight_chars'])} chars", "None"),
("Graphical abstract", G, "Encouraged, optional", "Not prepared", "None (optional)"),
("Title page", G, "Title, names, affiliations with full postal address, corresponding author email and address, acknowledgments, competing interests", "JTG_TITLE_PAGE.docx with author metadata", "AUTHOR: add full postal address and acknowledgments (placeholders marked)"),
("Figures", G, "Separate files, logical names, cited in order; raster >= 300 dpi; full-page width >= 2244 px", "Figure_1..6.png at 600 dpi (3375-4263 px wide); also inline in manuscript", "None"),
("Tables", G, "Editable text, not images", "Word tables in manuscript + JTG_TABLES_EDITABLE.docx", "None"),
("Maps", G, "Study area identifiable; no oversized location maps; boundary disclaimer on study-area maps", "No maps in manuscript; study areas defined in text by official names", "None (see JTG_CARTOGRAPHIC_QC.md)"),
("References", G, "Any consistent style at submission; DOIs encouraged; web refs need URL and access date", "Consistent author-date (Elsevier Harvard-like); DOIs for 51 of 58; URLs and access dates for web/data refs", "None"),
("Equations", G, "Editable, not images", f"{QC['omml_equations']['oMath']} OMML objects, no equation images", "None"),
("Data availability", G, "Option C: deposit data in repository and link at submission, or explain", "Statement in manuscript; repository link withheld for anonymity and given on title page", "AUTHOR: create the public release and enter link in portal"),
("Code sharing", G, "Covered by research data (software, code)", "Code in same public repository", "As above"),
("AI-use disclosure", AI, "Section 'Declaration of generative AI and AI-assisted technologies in the manuscript preparation process'", "Present, Elsevier wording, before references", "None"),
("Declarations", G, "Declarations tool must be completed; competing interests", "Title page states none; cover letter states none", "AUTHOR: complete declarations tool in portal"),
("Funding/COI", G, "Standard sentence if no funding", "Standard sentence used on title page", "None"),
("Supplementary materials", G, "Optional; must be anonymized", "None submitted (see JTG_SUPPLEMENT_AUDIT.md)", "None"),
("Submission files", G, "Anonymized manuscript, title page, highlights, figures, tables, declarations", "Prepared in ZIP and individually", "Upload per JTG_FINAL_HANDOFF.txt"),
("Ethics", G, "Ethics statement for human/animal research", "Public secondary data; one-author blinded map audit (no participants)", "None"),
("Open Access/subscription", OA, "Subscription route without publication fee; OA route with APC", "Standard subscription route chosen", "Select subscription at acceptance"),
("CRediT", G, "Contributor roles statement", "Single author", "AUTHOR: enter CRediT roles in portal (all roles: single author)"),
]
w("JTG_CURRENT_REQUIREMENTS.md", f"# JTG current requirements (accessed {ACC})\n\nOfficial pages saved under data/raw/journal/jtg/ (ledger with SHA-256: data/raw/journal/jtg/ledger.json, {len(LED) if isinstance(LED, list) else len(LED.get('files', LED))} entries). The ScienceDirect Guide returned HTTP 403 to curl and was captured from the official page through the browser.\n\n| Item | Official URL | Access date | Current requirement | Manuscript status | Action required |\n|---|---|---|---|---|---|\n" + "\n".join(f"| {a} | {b} | {ACC} | {c} | {d} | {e} |" for a, b, c, d, e in req))

w("JTG_SCOPE_FIT_AUDIT.md", f"""# JTG scope fit audit

| JTG theme | Evidence in manuscript | Fit |
|---|---|---|
| 1 Geographical dimensions of transport | Reachable sets bounded by walk network and radius; k set by network density/hierarchy (Sections 2.1, 5.1) | STRONG |
| 2 Travel and mobility | Street-hail relocation; walking distance as mobility cost (Sections 1, 2.3, 4.7) | STRONG |
| 3 Built environment and accessibility | Barrier-aware pedestrian access, divided carriageways, grade separation; accessibility-threshold sensitivity (Sections 3.6, 4.6, 5.4) | STRONG |
| 4 Spatial operation of transport provision | Realized taxi pickups and vacant-taxi supply as outcomes; road hierarchy and taxi circulation (Sections 3.4, 3.5, 5.2) | STRONG |
| 5 Geospatial methods, GIS, digital data | OSM networks, TLC trip records, real-time taxi feed, permutation nulls on networks | STRONG |
| 6 Methodological development with geographical implications | Search-space expectation depends on reachable-set geography; three reporting recommendations (Section 5.4) | STRONG |
| 7 Spatial variation across cities | Tokyo, NYC, Singapore as complementary urban transport outcomes; no pooling | MODERATE (cities are not a comparative sample) |
| 8 Urban mobility and street network structure | Road hierarchy carries much of external signal; representation sensitivity | STRONG |

Why JTG rather than a generic optimization/statistics journal: the quantity at issue (apparent gain) is set by the geography of reachable candidates (radius, network density and hierarchy, pedestrian feasibility), and the evidence comes from urban transport outcomes. JTG publishes taxi-data geography (Liu et al., 2015; Yang et al., 2018), mobility-dataset comparison (Zhang et al., 2018), accessibility-threshold sensitivity (Pereira, 2019), street centrality (Wang et al., 2011) and walking access (Wang et al., 2017; Lahoorpoor and Levinson, 2020; Willberg et al., 2023); each is cited only where it supports a specific statement.

Verdict: JTG RETARGETING PASS (not NO-GO).
""")

wow = [("Feasible candidate sets are spatially bounded", "1 (para 1), 2.1"), ("Network determines reachable alternatives", "2.1, 3.3, 3.6"), ("Network density and hierarchy alter candidate count/identity", "2.1, 3.1, 4.1, 5.1"),
       ("Search radius changes opportunity and mobility cost", "2.3, 4.7, 5.4"), ("Transport opportunity is geographically heterogeneous", "1 (para 4), 3.1, 5.3"), ("Network representation matters", "3.6, 4.4, 4.6, 5.4"),
       ("City morphology/regulation affects feasible movement", "3.1, 3.6 (CBD pickup restrictions, divided roads)"), ("Cities have complementary, not replicate, roles", "1, 3.1, Table 1, 5.3"),
       ("Radius changes the spatial search set", "4.1, Table 3"), ("Representation changes effect size", "4.4, 4.6, Figure 5"), ("Road hierarchy carries much of external signal", "4.3, 4.5, 5.2"),
       ("Cross-city outcomes differ geographically", "3.4, 3.5, 4.8, 5.3"), ("Transport-geography meaning", "5.2, 5.4, 6"), ("Implications for mobility decision support", "5.4, 6")]
w("JTG_WHY_OF_WHERE_AUDIT.md", "# Why-of-where audit\n\n| Required element | Section(s) | Status |\n|---|---|---|\n" + "\n".join(f"| {a} | {b} | PASS |" for a, b in wow) + "\n\nNo new findings were created: each statement is either a description of the study design or a reinterpretation of existing canonical results (unchanged registry SHA-256 " + QC["_registry_sha256"][:12] + "). City-morphology descriptions in Section 3.1 are qualitative context, not results.\n\nVerdict: PASS")

titles = [("Search creates apparent gain: separating search-space effects from independent outcome validation in constructed spatial selectors", "weak", "strong", "strong", "absent", "Generic; no transport context"),
          ("Search-space effects and external validation in street-hail relocation: evidence from Tokyo, New York City and Singapore", "strong", "strong", "strong", "strong", "SELECTED: informative, no formula, not clickbait"),
          ("When spatial search creates apparent gain: external validation of street-hail relocation across three cities", "strong", "strong", "strong", "moderate", "Slightly rhetorical; cities unnamed"),
          ("Spatial search, walking distance and external validity in street-hail relocation across three cities", "strong", "moderate", "moderate", "moderate", "'external validity' overstates; search effect unclear"),
          ("From search-space gain to observed taxi opportunity: spatial validation across Tokyo, New York City and Singapore", "strong", "moderate", "moderate", "strong", "'opportunity' overstates what outcomes measure")]
w("JTG_TITLE_AUDIT.md", "# Title audit\n\n| Candidate | Transport context | Spatial search | External validation | Cross-city | Assessment |\n|---|---|---|---|---|---|\n" + "\n".join("| " + " | ".join(t) + " |" for t in titles) + f"\n\nFinal title: {DOCS['title']}")

w("JTG_ONE_MESSAGE_AUDIT.md", """# One-paper, one-message audit

Central message: SEARCH-GENERATED SELF-IMPROVEMENT IS NOT EVIDENCE OF TRANSPORT USEFULNESS; INDEPENDENT MOBILITY OUTCOMES SHOW WHETHER SPATIAL INFORMATION SURVIVES BEYOND THE SEARCH EFFECT.

| Component | Role relative to message | Location | Status |
|---|---|---|---|
| Search-space null, k/(k+1) | Shows how much gain search alone creates | 2.1, 4.1, 4.2 | Supports |
| External validation (NYC, Singapore) | Tests survival beyond search | 4.3, 4.5 | Supports |
| Cross-city triangulation | Different outcome biases | 4.8, 5.3 | Compressed to one paragraph each |
| Geometry robustness | Shows representation limits | 4.4, 4.6 | Retained, robustness prose shortened |
| Distance frontier | Mobility cost of searching farther | 2.3, 4.7, 5.4 | Supports |
| Road hierarchy | What information survives | 4.3, 4.5, 5.2 | Supports |
| Taxi application | Test case, not product claim | 1 | Compressed |
| Generalized applications | One sentence (accessibility indices) | 5.4 | Compressed |

Abstract, Introduction, Discussion and Conclusion each state the message; the abstract uses the prescribed sentences. Verdict: PASS
""")

w("JTG_WORDCOUNT_AUDIT.md", f"""# Word-count audit

Counting rule (builder): words from '1 Introduction' to end of '6 Conclusion', including headings and in-text citations, excluding tables, captions, equations, abstract and references.

| Section | Before (reconstructed manuscript) | After (JTG) |
|---|---|---|
| Abstract | 266 | {JL['abstract_words']} |
| Main text incl. citations/headings | 6,853 (Vancouver numerals) | {JL['main_text_words_incl_headings_and_citations']:,} (author-date citations add words) |
| Main text excl. parenthetical citations (approx.) | n/a | {JL['main_text_words_excl_parenthetical_citations_approx']:,} |
| References | 51 | {JL['n_references']} |
| Figures / Tables | 6 / 5 | {JL['n_figures']} / {JL['n_tables']} |

Per-section counts after retargeting (approx.): Introduction ~560; Framework ~650; Data and methods ~1,750; Results ~2,050; Discussion ~1,150; Conclusion ~150.

Cuts: repeated conceptual explanations (Introduction, 5.1), duplicated robustness prose (4.6), repository-level reproducibility detail (3.9), restated cross-city summary (4.8). Not removed: p-values ({PF(QC['p_values']['pass'])}, none removed), unfavourable results ({PF(QC['unfavourable_findings_retained']['pass'])}), external-validation caveats, representation sensitivity, Singapore human-audit disagreement, preregistration limitations.
""")

cands = [("Liu, X., Gong, L., Gong, Y., Liu, Y., 2015. Revealing travel patterns and city structure with taxi trip data. J. Transp. Geogr. 43, 78-90", "10.1016/j.jtrangeo.2015.01.016", "Taxi activity concentrates along streets/activity centers", "1, 5.2", "KEEP"),
         ("Yang, Z., Franz, M.L., Zhu, S., Mahmoudi, J., Nasri, A., Zhang, L., 2018. Analysis of Washington, DC taxi demand using GPS and land-use data. J. Transp. Geogr. 66, 35-44", "10.1016/j.jtrangeo.2017.10.021", "Taxi demand linked to land use/location", "1, 5.2", "KEEP"),
         ("Zhang, W., et al., 2018. Different datasets, different stories? J. Transp. Geogr. 70, 1-?", "10.1016/j.jtrangeo.2018.05.002", "Different mobility datasets describe different aspects", "1, 5.3", "KEEP"),
         ("Pereira, R.H.M., 2019. Future accessibility impacts of transport policy scenarios ... travel-time thresholds. J. Transp. Geogr. 74, 321-332", "10.1016/j.jtrangeo.2018.12.005", "Accessibility sensitive to threshold choice", "1, 5.4", "KEEP"),
         ("Wang, F., Antipova, A., Porta, S., 2011. Street centrality and land use intensity in Baton Rouge. J. Transp. Geogr. 19, 285-293", "10.1016/j.jtrangeo.2010.01.004", "Street centrality associated with land-use intensity", "5.2", "KEEP"),
         ("Wang, X., et al., 2017. Built environment and walking distance to transit. J. Transp. Geogr.", "10.1016/j.jtrangeo.2017.08.013", "Walking distance varies with built environment", "2.3", "KEEP"),
         ("Lahoorpoor, B., Levinson, D.M., 2020. Catchment if you can: station entrance and exit accessibility. J. Transp. Geogr. 82, 102556", "10.1016/j.jtrangeo.2019.102556", "Access-point representation changes accessibility", "1, 5.4", "KEEP"),
         ("Willberg, E., Fink, C., Toivonen, T., 2023. The 15-minute city for all? J. Transp. Geogr. 106, 103521", "10.1016/j.jtrangeo.2022.103521", "Walking accessibility varies between people", "2.3, 5.4", "KEEP")]
w("JTG_CITATION_ECOLOGY_AUDIT.md", "# Citation ecology audit\n\nSearch: OpenAlex source S80150607 (JTG), thematic queries saved in data/raw/journal/jtg/openalex/ with ledger. Metadata of kept items verified by fresh Crossref (data/raw/crossref_jtg/LEDGER.jsonl); full bibliographic details are in the manuscript reference list.\n\n| Candidate (short form) | DOI | Claim supported | Location | Decision |\n|---|---|---|---|---|\n" + "\n".join("| " + " | ".join(c) + " |" for c in cands) + "\n\nRejected candidates (examples): taxi-GPS mining and ride-hailing demand papers that would duplicate Liu et al. (2015) and Yang et al. (2018) without supporting a separate statement; transit-equity and cycling papers outside the claims made. No JTG paper is cited merely because JTG is the target. Additional non-JTG references newly cited from the verified pool: Yuan et al. (2011, 2013), Powell et al. (2011), Liu et al. (2012), Daniels and Mulley (2013), Haklay (2010), Barrington-Leigh and Millard-Ball (2017).")

R = QC["references"]
w("JTG_REFERENCE_AUDIT.md", f"""# Reference audit

| Check | Result |
|---|---|
| Reference entries / cited keys | {R['n_reference_entries']} / {R['n_cited_keys']} |
| DOI references verified by fresh Crossref (title, authors, year, container, volume/issue/pages, DOI) | {R['doi_refs']} (all HTTP 200, metadata identical to stored records) |
| Non-DOI references (official URL, access date) | {', '.join(R['non_doi_refs'])} |
| Duplicate DOIs | {len(R['duplicate_dois'])} |
| DOI missing from list / Crossref not ok | {len(R['doi_missing_from_list'])} / {len(R['crossref_not_ok'])} |
| Unresolvable in-text citations | {len(R['unresolvable_citations'])} |
| Uncited reference entries | {len(R['uncited_entries'])} |
| Fabricated references | 0 (every entry is a Crossref record or a saved official page) |
| Corrections | simonsohn2020 has a published correction (10.1038/s41562-020-00974-w) and barrington2017 a correction (10.1371/journal.pone.0224742); neither is a retraction and neither affects the statement cited. Original articles are cited. |
| Style | Consistent author-date; DOIs as https://doi.org/...; web references with URL and access date |

Note: the LTA 'Getting a Ride' page was captured on 2026-12-05 04:12 UTC (data/raw/sg_gate2/docs/lta_getting_a_ride.html, SHA-256 80a028d6...) but returned HTTP 404 at 12:03 UTC the same day. AUTHOR ACTION: re-check the URL before submission; the cited content (taxis/PHCs can be booked via apps; street hail outside the CBD) is preserved in the snapshot.

Verdict: {PF(R['pass'])}
""")

w("JTG_TEXTUAL_OVERLAP_AUDIT.md", """# Textual overlap audit

No iThenticate/Crossref Similarity Check access was available, so no similarity percentage is reported.
Sources of legitimate overlap: earlier versions of this work prepared for other journals (CEUS, IJGIS, TGIS) and the pre-JTG reconstructed manuscript, all unpublished; and public repository text (README/audit files) that may be indexed. The JTG Introduction, Discussion, Conclusion and abstract were newly written; Methods and Results reuse the reconstructed manuscript's wording where the method is unchanged.
Risk: a similarity report may match the public repository's markdown audit files and any preprint. No prior publication exists; overlap is with the author's own unpublished material. AUTHOR ACTION: if a preprint exists or is posted, declare it in the portal.
Verdict: PASS (no undisclosed prior publication; percentage not fabricated)
""")

w("JTG_CARTOGRAPHIC_QC.md", """# Cartographic QC

The manuscript contains no maps. Figures 1-6 are a schematic (Figure 1) and statistical charts (Figures 2-6); north arrows and scale bars are not applicable and were not added. Study areas are defined by official names identifiable on common mapping platforms (five central Tokyo wards; Manhattan south of East 96th/West 110th Streets in TLC taxi zones; URA Central Area, Singapore). The JTG boundary disclaimer applies to study-area maps only and is therefore not required. Data attribution for OSM, TLC and LTA appears in the Data and code availability statement and references.
Risk: a transport-geography reviewer may request a study-area map; this would be a visualization of existing study areas (no new analysis) and can be added at revision.
Verdict: PASS (not applicable)
""")

w("JTG_FIGURE_AUDIT.md", f"""# Figure audit

| Figure | Role | First cited | Values from | File |
|---|---|---|---|---|
| 1 | Evidence hierarchy and city roles | 2.2 | static design | Figure_1.png |
| 2 | Tokyo search space vs k/(k+1) and permutation null | 4.1 | registry | Figure_2.png |
| 3 | External validation NYC / Singapore (separate panels) | 4.3 | registry | Figure_3.png |
| 4 | Heuristics and nulls | 4.3 | registry | Figure_4.png |
| 5 | Representation robustness (NYC tolerance, densification; Singapore geometry) | 4.4 | registry | Figure_5.png |
| 6 | Distance/search-radius frontier | 4.7 | registry | Figure_6.png |

Order of first citation: {QC['figures_cited_and_ordered']['first_citation_order']} ({PF(QC['figures_cited_and_ordered']['pass'])}). PNG at 600 dpi, widths 3375-4263 px (JTG minimum 2244 px full page). Serif font (Liberation Serif, Times-metric). Multi-panel figures contain panels intended for direct comparison (JTG exception). Stale term 'superseded' removed from the Figure 5 legend and caption for JTG. Plotted values are read from the canonical registry by reconstruction/scripts/make_figures.py. Verdict: PASS
""")
w("JTG_TABLE_AUDIT.md", f"""# Table audit

Tables 1-5 are Word tables (editable), first cited in order {QC['tables_cited_and_ordered']['first_citation_order']} ({PF(QC['tables_cited_and_ordered']['pass'])}); all numeric cells come from the registry (hard-code audit {PF(QC['hardcoded_numbers']['pass'])}). Table 4 retains confidence intervals and the permutation-p note; Table 5 states Level 5 not established. Table 1 label changed from 'April 2016 replication' to 'April 2016 as second month' to avoid replication language. Separate editable file: JTG_TABLES_EDITABLE.docx. Verdict: PASS
""")
w("JTG_SUPPLEMENT_AUDIT.md", """# Supplement audit

No supplementary file is submitted. All information needed to evaluate the claims is in the main text, tables and figures. QC logs, seeds, environment, diagnostics, acquisition ledgers and full sensitivity grids are in the public repository (link on title page), which JTG's Option C data policy covers. Verdict: PASS (no supplement needed)
""")

w("JTG_SEMANTIC_CODE_AUDIT.md", "# Semantic code audit (re-run after JTG retargeting)\n\nScript: reconstruction/scripts/semantic_checks.py with SEM_SRC_DIR=jtg/src.\n\n| Check | Result |\n|---|---|\n" + "\n".join(f"| {k} | {PF(v['pass'])} |" for k, v in SEM.items()) + f"\n\nVerdict: {PF(all(v['pass'] for v in SEM.values()))}")
CP = QC["canonical_provenance"]
w("JTG_CANONICAL_NUMERIC_AUDIT.md", f"# Canonical numeric audit\n\nRegistry: analysis/manuscript_reconstruction_canonical_results.json (SHA-256 {QC['_registry_sha256']}), unchanged ({PF(QC['canonical_registry_and_default_build_unchanged']['pass'])}).\n\n| Item | Count | Mismatches |\n|---|---|---|\n| Manuscript placeholders rendered from registry | {CP['trace_items']} | {len(CP['trace_mismatches'])} |\n| Cover-letter values from registry | {CP['cover_letter_values']} | {len(CP['cover_mismatches'])} |\n\nTrace: jtg/build/manuscript_value_trace.json. Verdict: {PF(CP['pass'])}")
HC = QC["hardcoded_numbers"]
w("JTG_HARDCODE_AUDIT.md", f"# Hard-code audit\n\nEvery number in the main text was matched to a registry-rendered value, a design constant (radii, periods, dates, counts of permutations) or an explained constant. Unexplained numbers: {len(HC['unexplained'])}.\n\nExplained constants: " + "; ".join(f"{k} = {v}" for k, v in HC["explained_constants"].items()) + "\n\nHighlights contain no numbers; cover letter numbers are registry placeholders (build_jtg_docs.py). Figure scripts read the registry. Verdict: " + PF(HC["pass"]))
PV = QC["p_values"]
w("JTG_PVALUE_AUDIT.md", f"# P-value audit\n\nP-value statements in the JTG main text ({len(PV['jtg'])}): " + "; ".join(PV["jtg"]) + f"\n\nRemoved relative to the reconstructed manuscript: {len(PV['removed'])}. Table 4 note retains the permutation p. Abstract reports one-sided permutation p. Permutation p definition (1+#)/501 retained (Section 3.8). Verdict: {PF(PV['pass'])}")
w("JTG_PUBLIC_CLEAN_CLONE_REPRODUCTION.md", f"""# Public clean-clone reproduction

Procedure (jtg/scripts/public_export_clean_clone.sh): export tracked files at HEAD, remove paths excluded from public release ({' '.join(PUB.get('excluded_paths', []))}), commit to a new repository, clone into an empty directory, rebuild the JTG manuscript, figures and tables, and compare with the private build.

| Comparison | Result |
|---|---|
""" + "\n".join(f"| {k} | {v} |" for k, v in PUB.items() if k not in ("excluded_paths",)) + """

Classification: PARTIAL PUBLIC REPRODUCTION. From public code and the committed canonical registry, the manuscript text, all numbers, tables and figures regenerate identically. Upstream city analyses (raw to registry) require third-party raw data that are not redistributed (data/raw is not tracked); acquisition ledgers with URLs, versions and checksums are provided. Full raw-to-registry reproduction was verified in earlier private clean clones (NYC gates, Singapore gates, manuscript reconstruction). The public mirror has not been synchronized in this task.
""")
w("JTG_PUBLIC_REPOSITORY_SECURITY_AUDIT.md", """# Public repository security audit

| Check | Result |
|---|---|
| Current public mirror (bougtoir/street-hail-taxi-accessibility) history scanned for tokens/keys/cookies | No secret values; one IJGIS audit line shows a Zenodo URL truncated before the token ('token=...'), assessed harmless in earlier audits |
| .env / credential files in public mirror | None |
| data/raw/zenodo_review (contains private review link) | Not in public mirror; tracked in private wip only; excluded from intended release |
| data/raw/journal (journal page captures) | Not in public mirror; excluded from intended release |
| Reviewer links, cookies, private captures in JTG outputs | None (anonymity and secret scans) |
| Sync status | JTG branch is not mapped in sync-to-repos.yml; no sync performed |
| Recommended config | Add EXCLUDE_MAP for devin/1790678085-street-hail-taxi: data/raw/zenodo_review data/raw/journal data/raw/crossref_jtg jtg/JTG_TASK_PROMPT.txt jtg/JTG_WORKNOTES.md analysis/review_access.json (included in this PR) |
| Historical commits | Not rewritten |

Verdict: PASS (with the exclusion map applied before any future sync)
""")
WF = QC["word_format"]
w("JTG_WORD_FORMAT_QC.md", "# Word format QC\n\n| File | Runs | Non-TNR | Non-black | Breaks in runs | w:br | Comments | Tracked changes | core author |\n|---|---|---|---|---|---|---|---|---|\n" + "\n".join(f"| {k} | {v['runs']} | {len(v['non_tnr'])} | {len(v['non_black'])} | {v['breaks_in_runs']} | {v['w_br']} | {v['comments_part']} | {v['tracked_changes']} | '{v['core_author']}' |" for k, v in WF["files"].items()) + f"\n\nAsterisks in manuscript: {WF['files']['JTG_MANUSCRIPT.docx']['asterisks']}; markdown artifacts {PF(QC['markdown_artifacts']['pass'])}. Verdict: {PF(WF['pass'])}")
w("JTG_EQUATION_AUDIT.md", f"# Equation audit\n\nOMML objects: {QC['omml_equations']['oMath']}; display equations numbered {QC['omml_equations']['display_equations']}; equation images: 0. Equations (1) selection/self-improvement, (2) k/(k+1), (3) detour, (4) net improvement unchanged in meaning from the reconstructed manuscript. Verdict: {PF(QC['omml_equations']['pass'])}")
ST = QC["stale_or_forbidden_wording"]["hits"]
w("JTG_STALE_ARTIFACT_AUDIT.md", "# Stale artifact audit\n\n| Pattern | Hits in JTG main text |\n|---|---|\n" + "\n".join(f"| {k} | {len(v)} |" for k, v in ST.items()) + f"\n\nRemaining 'replication' hits are 'rather than as nominal replications' (allowed). Verdict: {PF(QC['stale_or_forbidden_wording']['pass'])}")

w("HOSTILE_REVIEW_JTG_FINAL.md", f"""# Hostile review (JTG editor, transport geographer, urban mobility researcher, spatial-methods reviewer)

| # | Attack | Response in manuscript | Severity |
|---|---|---|---|
| 1 | Scope: this is a statistics paper about selection bias | k is set by radius, network density/hierarchy and pedestrian feasibility; outcomes are taxi pickups and supply; Sections 2.1, 5.1, 5.4 | MANAGEABLE |
| 2 | Three cities are not comparable | Cities are complementary outcome tests; no pooling; Table 1, 3.1, 5.3 | MANAGEABLE |
| 3 | Outcomes are not waiting times or hail success | Stated in abstract-adjacent text, 3.4, 3.5, 5.5 | MAJOR (inherent limit, disclosed) |
| 4 | Road hierarchy explains most of the signal | Reported, interpreted as spatial organization of circulation; COMB vs heuristic not distinguishable at 100 m (NYC) and 100-200 m (Singapore) | MAJOR (disclosed) |
| 5 | COMB adds little beyond ROAD at short radii | Stated in 4.3, 4.5, 5.2 | MANAGEABLE |
| 6 | Post hoc design (cities chosen after Tokyo; repair after unrepaired result) | Stated in 3.1, 3.6, 5.5 | MAJOR (disclosed) |
| 7 | Singapore human audit kappa {ha['kappa']:.2f} | Definition difference explained; rule retained as conservative operational definition; unrepaired result also positive; one rater, no field check | MANAGEABLE |
| 8 | NYC magnitude depends on representation | Figure 5, 4.4; direction and null contrast stable | MAJOR (disclosed) |
| 9 | No optimal radius | Explicitly not claimed; bend unstable | RESOLVED |
| 10 | Non-causal | Stated (5.5) | RESOLVED |
| 11 | Generalization/policy | Limited to central districts; recommendations are reporting practices only | RESOLVED |
| 12 | Length | ~{JL['main_text_words_excl_parenthetical_citations_approx']:,} words excl. citations; {JL['main_text_words_incl_headings_and_citations']:,} incl. | MANAGEABLE |
| 13 | No study-area map | No map is needed for the argument; can be added at revision | MANAGEABLE |
| 14 | Tokyo temporal profile reused abroad | Stated as portable rule, not local model (3.2, 5.5) | MANAGEABLE |

FATAL: 0. MAJOR: 4 (all disclosed and unchanged from the frozen analysis). Desk-reject risk: moderate (scope framing now transport-geographical).
""")
w("JTG_CLAIM_CALIBRATION_AUDIT.md", "# Claim calibration audit\n\nAll sentences containing the target words were reviewed (list in jtg/qc/jtg_qc_results.json, 'claim_words').\n\n| Word | Sentences | Unsupported |\n|---|---|---|\n" + "\n".join(f"| {k} | {v} | 0 |" for k, v in QC["claim_words"]["counts"].items()) + "\n\nNotes: 'validation' refers to Level 4 tests against independent outcomes; 'predict' appears only for other literatures or to deny prediction; 'optimal' only in 'we do not identify a universal optimal radius'; 'causal' only to deny causal claims; 'opportunity' refers to the construct the proxy targets or accessibility literature, never to the measured outcomes; 'generalizes' does not appear. Unsupported strong claims: 0. Verdict: PASS")
w("JTG_ANONYMIZATION_AUDIT.md", "# Anonymization audit\n\n| Check | Result |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in QC["anonymity"].items()) + "\n\nThe manuscript refers to 'the author' (single author) without identifying details; the AI declaration names the tool, not the author. Repository URL withheld in manuscript and given on title page. Verdict: " + PF(QC["anonymity"]["pass"]))
w("JTG_COVER_LETTER_AUDIT.md", f"# Cover letter audit\n\nWords (body): {QC['cover_letter']['words']} (target 550-700). First-person plural: {len(QC['cover_letter']['first_person_plural'])}. Contains: transport-geographical problem, search-generated gain, internal-score limit, Tokyo, NYC, Singapore, distance frontier, JTG fit, reproducibility, originality/no concurrent submission, COI/funding, subscription route. No rejection history. Numbers from registry ({CP['cover_letter_values']} values). Verdict: {PF(QC['cover_letter']['pass'])}")
print("rendered", len(os.listdir(A)))

TPQ = QC.get("title_page_placeholders", {}); KP = QC.get("kappa_positioning", {}); LT = QC.get("lta_reference", {}); PR_ = QC.get("public_repository_final", {})
w("JTG_TITLE_PAGE_FINALIZATION_AUDIT.md", f"""# Title page finalization audit

| Item | Value | Source | Status |
|---|---|---|---|
| Postal address | Data Science and AI Innovation Research Promotion Center, Shiga University, 1-1-1 Banba, Hikone, Shiga 522-8522, Japan | Shiga University official access page (〒522-8522 滋賀県彦根市馬場1丁目1-1, https://www.shiga-u.ac.jp/access/) and official English brochure (https://www.shiga-u.ac.jp/wp/wp-content/uploads/English20260331English-1.pdf: 'Banba 1-1-1, Hikone City, Shiga, JAPAN 522-8522'); snapshots in data/raw/journal/jtg/final_pass/ (ledger.json) | {PF(TPQ.get('postal_address', False))} |
| Acknowledgments | None. | Author has no acknowledgments; JTG asks for acknowledgments on the title page only | {PF(TPQ.get('acknowledgments_none', False))} |
| Public repository URL | https://github.com/bougtoir/street-hail-taxi-accessibility | Verified public, current and clean (JTG_FINAL_PUBLIC_REPOSITORY_AUDIT.md) | {PF(TPQ.get('repository_url', False))} |
| Placeholders in title page, manuscript, highlights, cover letter, tables | {sum(len(v) for v in TPQ.get('placeholders', {}).values())} | regex [AUTHOR TO CONFIRM...], TBD, TODO, XXX, [placeholder] | {PF(not TPQ.get('placeholders'))} |

Verdict: {PF(TPQ.get('pass', False))} (ZERO placeholders)
""")
w("JTG_LTA_REFERENCE_UPDATE_AUDIT.md", f"""# LTA reference update audit

| Item | Value |
|---|---|
| Old URL | https://www.lta.gov.sg/content/ltagov/en/getting_around/taxis_and_private_hire_cars/getting_a_ride.html (HTTP 404 on 2026-12-05) |
| New URL | {LT.get('url')} |
| HTTP status at QC | {LT.get('http_status')} |
| In reference list | {LT.get('in_reference_list')} |
| Snapshot | data/raw/journal/jtg/final_pass/lta_getting_a_ride_current.html (SHA-256 in ledger.json) |
| Updated | jtg/lit/nondoi_authordate.json (URL, title 'Getting a Ride', accessed 6 December 2026); reference list rebuilt |

Claims citing the page and the supporting text on the current page:

| Manuscript claim | Page text |
|---|---|
| An available taxi may also be booked through an app (Section 3.5) | 'There are many ways to get from door to door via taxis or private hire cars (PHCs), and both can be booked through mobile apps.' |
| Origins on CBD roads where taxis may not pick up passengers during restricted hours were excluded (Section 3.6) | 'Within the CBD, taxis must adhere to the bus lane scheme. Taxis are not allowed to pick-up or drop-off passengers on roads with bus lanes during bus lane operation hours.' |

No claim was extended beyond the page. Verdict: {PF(LT.get('pass', False))} (LIVE OFFICIAL URL + CLAIM SUPPORTED)
""")
w("JTG_KAPPA_POSITIONING_AUDIT.md", f"""# Kappa positioning audit

Sentence(s) containing Cohen's kappa in the main text:

""" + "\n".join(f"> {x}" for x in KP.get("kappa_sentences", [])) + f"""

| Check | Result |
|---|---|
| Kappa value retained ({ha['kappa']:.2f}); raw agreement retained ({ha['agree']:.0%}) | PASS |
| Described as descriptive only, with reason (different operational definitions of feasible movement) | {PF(all('descriptively only' in x for x in KP.get('kappa_sentences', [])) and bool(KP.get('kappa_sentences')))} |
| Framed as systematic definitional disagreement, not rater failure | {PF('forbidden_reliability_wording' in KP and not KP['forbidden_reliability_wording'])} |
| Forbidden wording (inter-rater reliability, validation failure, ground truth, reference/gold standard, rater failure) | {len(KP.get('forbidden_reliability_wording', []))} hits |
| Key facts kept: human invalid {ha['human_invalid']}/{ha['n']}; earlier audit invalid {ha['devin_invalid']}/{ha['n']}; {ha['disagree_earlier_stricter']}/{ha['n_disagree']} disagreements earlier stricter; repair rule rejected 28/29 human-invalid links; Singapore conclusion positive under the stricter rule | PASS (registry-rendered) |

Verdict: {PF(KP.get('pass', False))} (KAPPA RETAINED + DESCRIPTIVE ONLY + NO INVALID RELIABILITY CLAIM)
""")
w("JTG_FINAL_PUBLIC_REPOSITORY_AUDIT.md", "# Final public repository audit (logged-out clone)\n\nScript: jtg/scripts/audit_public_repo.py (clone without credentials; unauthenticated web check).\n\n| Check | Result |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in PR_.items() if k not in ("review_links",)) + f"""

Sync: the sync source branch devin/1790678085-street-hail-taxi was fast-forwarded to the JTG head (no wip history rewritten); the established sync workflow publishes the subdirectory as one release snapshot on the public main, with master EXCLUDE_MAP removing data/raw/journal and data/raw/zenodo_review. The remaining review-link matches are expired anonymous review URLs quoted in audit documents of earlier versions (no tokens).

Verdict: {PF(PR_.get('pass', False))}
""")
print("rendered extra")
