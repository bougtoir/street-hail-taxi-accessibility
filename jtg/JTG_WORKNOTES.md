# JTG retarget worknotes (Devin; persistent across context summaries)

Branch devin/1796471874-jtg-retarget (from #930 branch devin/1796462359-sg-human-audit-app). Outputs in jtg/. Raw journal captures in data/raw/journal/jtg/ (ledger.json; fetched via jtg/fetch_jtg_pages.py over session Chrome CDP; curl gives 403). data/raw/journal is excluded from public sync.

## Verified current JTG requirements (guide_for_authors.txt, accessed 2026-12-05)
- Review: DOUBLE ANONYMIZED. Title page (authors, affiliations, corresponding author, acknowledgments, competing-interest declaration) separate from anonymized manuscript; no acknowledgments in manuscript.
- Article type: "Articles" 4000-6000 words; longer than 6000 accepted occasionally if topic demands.
- Abstract <= 250 words (purpose, procedures, main findings with significance, conclusions; no refs; define abbreviations).
- Keywords 1-7, English, avoid multi-word with "and"/"of".
- Highlights REQUIRED: separate editable file with "highlights" in filename; 3-5 bullets, each <= 85 characters incl. spaces.
- Graphical abstract: encouraged (optional).
- References: any consistent style at submission; journal style applied at proof. Include DOIs; web refs need URL + last-accessed date; data refs with [dataset] prefix.
- Sections numbered 1, 1.1, 1.1.1; abstract not numbered.
- Equations editable text (not images); tables editable, cited, numbered consecutively.
- Research data: Option C — deposit data in repository, link at submission, or statement why not.
- CRediT statement; Declaration of competing interests via declarations tool; funding statement (no funding sentence given verbatim in guide line 273).
- GenAI declaration required; new section title: "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process."
- Figures: AI-made data visualizations allowed if directly derived from data reproducibly. Colour accessible.
- Supplementary material allowed but optional.
- Open access page: subscription route = no publication fee (hybrid). IF 6.8, CiteScore 10.0 (journal home page).
- Maps rule (line 387):
Maps: Readers should be able to locate any study areas shown within maps using common mapping platforms. Maps should only show the area actually studied, and authors should not include a location map which displays a larger area than the bounding box of the study area. Authors should add a note clearly stating that "map lines delineate study areas and do not necessarily depict accepted national boundaries.” Editors may request authors to change maps during the review process if these guidelines are not followed.

- GenAI declaration text (lines 279-306):
Generative AI (GenAI) and AI-assisted technologies (AI tools) have been rapidly adopted in research and scholarly publishing, offering significant benefits while requiring clear standards for responsible and transparent use.
Authors preparing a manuscript for this journal may use AI tools to support them. However, these tools must never be used as a substitute for human critical thinking, expertise, and evaluation. AI tools may only be applied with human oversight and control.
Please read Elsevier’s detailed author policy on the use of AI tools, as stated in Elsevier’s GenAI policies for journals.
Ultimately, authors are responsible and accountable for the contents of their work. This includes accountability for:
Carefully reviewing and verifying the accuracy, comprehensiveness, and impartiality of all AI generated output. This includes checking sources, as AI generated references can be incorrect or fabricated.
Editing and adapting all material thoroughly to ensure the manuscript represents the author’s authentic and original contribution and reflects their own analysis, interpretation, insights, and ideas.
Ensuring accuracy and originality of any AI generated images and providing appropriate attribution where relevant.
Ensuring the use of any tools or sources, AI based or otherwise, is made clear and transparent to readers. If AI tools have been used a disclosure statement is required upon submission, example below.
Ensuring the manuscript is developed in a way that safeguards data privacy, intellectual property, and other rights, by checking the terms and conditions of any AI tool that is used.
Finally, authors must not list or cite AI tools as an author or co-author on the manuscript since authorship implies responsibilities and tasks that can only be attributed to, and performed by, humans.
The use of AI tools in the manuscript preparation process must be declared by adding a statement at the end of the manuscript when the paper is first submitted. The statement will appear in the published work and should be placed in a new section before the reference list. An example:
Title of new section: Declaration of generative AI and AI-assisted technologies in the manuscript preparation process.
Statement: During the preparation of this work the author(s) used [NAME OF TOOL/SERVICE] to [REASON]. After using this tool/service, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the published article.
The declaration does not apply to the use of basic tools, such as tools used to check grammar, spelling, and references. In addition, authors are not required to disclose the use of AI tools or features within specialist disability-related assistive technology, provided these are used solely for accessibility purposes.
If you have nothing to disclose, you do not need to add a statement.

## Task and standing constraints
- Task prompt (42 phases, 27 audit docs + submission files): /home/ubuntu/attachments/d6018748-857d-40c2-abae-7c7e8bb0a241/pasted-1796471822883.txt (copy: jtg/JTG_TASK_PROMPT.txt).
- Analysis FROZEN: wording/structure only; all numbers from analysis/manuscript_reconstruction_canonical_results.json via {{path|fmt}} placeholders (reconstruction/scripts/build_manuscript.py pipeline; see memory street-hail-taxi-qc.md).
- Phase 12: replace "reference standard" for Singapore rule with "prespecified conservative operational definition used for the primary analysis"; never ground truth/gold standard.
- Phase 13: abstract must not say "confirms that the selector works"; use "Self-improvement under the constructing score is an internal property of optimization, not evidence of transport usefulness."
- Cover letter first person "I", 550-700 words; no prior-rejection mention. Title-page affiliation fields: placeholders only (user fills).
- Do not push to public mirror; Phase 26 reproduction from intended public-release state export (apply sync EXCLUDE_MAP) in an empty dir; label FULL vs PARTIAL honestly.
- Deliver every file individually plus the ZIP; user messages in Japanese, concise.
- Prior manuscripts for overlap audit: CEUS/IJGIS/TGIS files in street-hail-taxi/ (FINAL_HANDOFF_*, output/), reconstruction/RECONSTRUCTED_MANUSCRIPT_PLAIN.txt.

## Decisions/progress so far
- Builder: reconstruction/scripts/build_manuscript.py now takes env MS_SRC_DIR, MS_OUT_DIR, MS_PREFIX, MS_CITE_STYLE=authordate, MS_AUTHORDATE_META (jtg/lit/nondoi_authordate.json), MS_EXTRA_CV (jtg/lit/crossref_jtg.json), MS_BLIND=1, MS_CAPTIONS (json overrides of FIGCAP). Default build verified byte-identical plain text + value trace (commit 32fb0b4b7; MS_EXTRA_CV patch after).
- Citation style: author-date (JTG accepts any consistent style; JTG house style is author-year; geography readership). Builder supports both.
- Title chosen: "Search-space effects and external validation in street-hail relocation: evidence from Tokyo, New York City and Singapore".
- Keywords (7): street-hail taxi; spatial search; external validation; walking distance; road hierarchy; null models; urban mobility.
- JTG citation-ecology KEEP (Crossref-verified, jtg/lit/crossref_jtg.json): liu2015 (taxi trips/city structure), yang2018 (DC taxi demand & land use), zhang2018 (different datasets tell different mobility stories), pereira2019 (accessibility sensitivity to travel-time thresholds), wang2011 (street centrality & land-use intensity), wang2017 (built-env & transit egress walking distance), lahoorpoor2020 (station entrance location changes accessibility), willberg2023 (walking accessibility individual/temporal variation). OpenAlex raw: data/raw/journal/jtg/openalex/. REJECT examples: Tu2018, ShenZhang2017, Javanmard2023, Vidal-Tortosa2026, Gehrke2020, Barajas2020 (reasons: not supporting a specific claim / redundant).
- Fresh Crossref of all 51 base + 8 new DOIs: all resolved, metadata identical to stored. Corrections (not retractions): simonsohn2020 (cited; correction 10.1038/s41562-020-00974-w), barrington2017 (not cited in sources; in base CV only).
- LTA "Getting a ride" page: snapshot 2026-12-05T04:12Z OK (data/raw/sg_gate2/docs/lta_getting_a_ride.html, says taxis/PHCs bookable via apps, hail outside CBD), but 404 at 12:03Z same day -> author action: re-check URL before submission.
- JTG sources written: jtg/src/manuscript_source_1..4.md (title/abstract/keywords/intro/framework rewritten; methods trimmed + Phase 12 wording; results edited from reconstruction via scripted replacements; discussion rewritten 5.1-5.5; backmatter = Data availability (link withheld, on title page) + Elsevier GenAI declaration; Funding/COI/acknowledgments go on title page). Next: build with env (jtg/scripts/build_jtg.sh), check words (target <=6,300 main; abstract <=250), captions override (fig5 'superseded' wording), then title page/highlights/cover letter builders, audits.
- Build: jtg/scripts/build_jtg.sh -> jtg/build (blinded JTG_MANUSCRIPT.*, figures/ 600dpi, final/ non-blinded, title page, highlights, cover letter via build_jtg_docs.py). QC: jtg/scripts/qc_jtg.py -> jtg/qc/jtg_qc_results.json (all PASS after fixes). Semantic: SEM_SRC_DIR=jtg/src SEM_OUT=jtg/qc/jtg_semantic_checks.json reconstruction/scripts/semantic_checks.py (13/13 PASS).
- Words: main 6,320 incl headings+citations (~6,0xx excl citations); abstract 244; refs 58 (51 DOI + 7 non-DOI); highlights 82/80/78/77/78 chars; cover 639 words.
- Public mirror: bougtoir/street-hail-taxi-accessibility (public), synced only from branch devin/1790678085-street-hail-taxi; no EXCLUDE_MAP for it. Public history contains data/raw/anon_github (harmless), no zenodo_review/journal; token in IJGIS audit truncated. JTG branch not in BRANCH_MAP -> not synced. TODO: add EXCLUDE_MAP for that branch (data/raw/zenodo_review data/raw/journal ...) as recommendation/PR change.
- Remaining: audits md (render script), public-export clean clone, ZIP, PR, final handoff, user message.
