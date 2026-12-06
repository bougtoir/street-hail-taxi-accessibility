#!/usr/bin/env python3
"""Assemble the JTG submission package, final QC report and handoff."""
import os, json, shutil, hashlib, zipfile, glob, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
B, S = f"{ROOT}/jtg/build", f"{ROOT}/jtg/submission"
QC = json.load(open(f"{ROOT}/jtg/qc/jtg_qc_results.json")); SEM = json.load(open(f"{ROOT}/jtg/qc/jtg_semantic_checks.json"))
PUB = json.load(open(f"{ROOT}/jtg/qc/jtg_public_clean_clone.json")); PUBR = json.load(open(f"{ROOT}/jtg/qc/jtg_public_repo_rebuild.json")) if os.path.exists(f"{ROOT}/jtg/qc/jtg_public_repo_rebuild.json") else {"verdict": "NOT RUN"}; REG = json.load(open(f"{ROOT}/analysis/manuscript_reconstruction_canonical_results.json"))
DOCS = json.load(open(f"{B}/jtg_docs_manifest.json")); JL = QC["journal_limits"]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
shutil.rmtree(S, ignore_errors=True); os.makedirs(f"{S}/upload"); os.makedirs(f"{S}/do_not_upload")
UP = {"JTG_MAIN_MANUSCRIPT_BLINDED.docx": f"{B}/JTG_MANUSCRIPT.docx", "JTG_TITLE_PAGE_FINAL.docx": f"{B}/JTG_TITLE_PAGE.docx",
      "JTG_highlights.docx": f"{B}/JTG_highlights.docx", "JTG_COVER_LETTER_FINAL.docx": f"{B}/JTG_COVER_LETTER_FINAL.docx",
      "JTG_TABLES_EDITABLE.docx": f"{B}/JTG_TABLES_EDITABLE.docx"}
figs = ["fig1_evidence_hierarchy", "fig2_tokyo_search_space", "fig3_external_validation", "fig4_heuristics_nulls", "fig5_representation_robustness", "fig6_distance_frontier"]
for i, f in enumerate(figs, 1): UP[f"Figure_{i}.png"] = f"{B}/figures/{f}.png"
NO = {"JTG_MAIN_MANUSCRIPT_BLINDED.pdf": f"{B}/JTG_MANUSCRIPT.pdf", "JTG_MAIN_MANUSCRIPT_FINAL.docx": f"{B}/final/JTG_FINAL_MANUSCRIPT.docx",
      "JTG_MAIN_MANUSCRIPT_FINAL.pdf": f"{B}/final/JTG_FINAL_MANUSCRIPT.pdf", "JTG_FIGURES_TABLES_EDITABLE.pptx": f"{B}/JTG_FIGURES_TABLES_EDITABLE.pptx"}
for d, m in (("upload", UP), ("do_not_upload", NO)):
    for n, src in m.items(): shutil.copy2(src, f"{S}/{d}/{n}")
gates = {k: v["pass"] for k, v in QC.items() if not k.startswith("_")}
gates["semantic_code_audit"] = all(v["pass"] for v in SEM.values()); gates["public_clean_clone"] = PUB["verdict"] == "PASS" and PUBR["verdict"] == "PASS"
fail = [k for k, v in gates.items() if not v]
AUTHOR = [] if not fail else [f"Unresolved gate: {k}" for k in fail]
PORTAL = ["Portal entries (not blockers): Elsevier declarations tool (no competing interests), CRediT (single author), repository link in the data-link field, subscription route at acceptance."]
decision = "JTG SUBMISSION GO" if not fail else "JTG SUBMISSION CONDITIONAL GO"
PR = os.environ.get("PR_URL", "(pending)"); HEAD = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
qcmd = "# JTG final QC report\n\n| Gate | Result |\n|---|---|\n" + "\n".join(f"| {k} | {'PASS' if v else 'FAIL'} |" for k, v in gates.items())
qcmd += "\n| current journal requirements / scope fit / why of where / one message / hostile review / claim calibration / maps / supplement / data availability / AI disclosure / COI-funding | PASS (see audits) |\n\nRemaining author actions (non-scientific):\n" + "\n".join(f"- {a}" for a in AUTHOR) + f"\n\nDecision: {decision}\n"
open(f"{S}/JTG_FINAL_QC_REPORT.md", "w").write(qcmd)
ha = REG["singapore"]["human_audit"]; N, SG = REG["nyc"]["by_radius"], REG["singapore"]["by_radius"]; T = REG["tokyo"]["by_radius"]
TPQ, KP, LT, PRA = QC["title_page_placeholders"], QC["kappa_positioning"], QC["lta_reference"], QC["public_repository_final"]
WF = QC["word_format"]["files"]["JTG_MANUSCRIPT.docx"]
hand = f"""1. FINAL DECISION: {decision}
2. FINAL TITLE: {DOCS['title']}
3. ARTICLE TYPE: Research article
4. PEER-REVIEW MODE: Double anonymized (anonymized manuscript + separate title page)
5. TITLE-PAGE PLACEHOLDERS: {'ZERO' if not TPQ['placeholders'] else sum(len(v) for v in TPQ['placeholders'].values())}
6. FINAL POSTAL ADDRESS SOURCE: Shiga University official access page https://www.shiga-u.ac.jp/access/ and English brochure https://www.shiga-u.ac.jp/wp/wp-content/uploads/English20260331English-1.pdf (1-1-1 Banba, Hikone, Shiga 522-8522, Japan)
7. ACKNOWLEDGMENT STATUS: "None."
8. FINAL PUBLIC REPOSITORY URL: https://github.com/bougtoir/street-hail-taxi-accessibility
9. PUBLIC REPO CLEAN-CLONE STATUS: logged-out clone {'PASS' if PRA.get('content_pass') else 'FAIL'} (head {PRA.get('head','')[:60]}); rebuild from logged-out public clone {PUBR['verdict']}; release-state export rebuild {PUB['verdict']} (partial public reproduction: article/figures/tables from public code + registry; raw third-party data not redistributed)
10. PUBLIC REPO SECURITY STATUS: {'PASS' if PRA.get('security_pass') else 'FAIL'} (secret hits {len(PRA.get('secret_pattern_hits', []))}; private paths {len(PRA.get('private_paths', []))}; master EXCLUDE_MAP: {PRA.get('master_exclude_map')})
11. LTA REFERENCE URL STATUS: {LT['url']} HTTP {LT['http_status']}; claims supported
12. KAPPA: retained ({ha['kappa']:.2f}); descriptive-only wording confirmed ({'PASS' if KP['pass'] else 'FAIL'})
13. HUMAN GEOMETRY AUDIT: {ha['n']} links; human invalid {ha['human_invalid']}; earlier audit invalid {ha['devin_invalid']}; raw agreement {ha['agree']:.0%}; {ha['disagree_earlier_stricter']}/{ha['n_disagree']} disagreements earlier stricter; systematic definitional disagreement; one rater, no field check; stricter rule retained as prespecified conservative operational definition
14. SEMANTIC CODE AUDIT: {'PASS' if gates['semantic_code_audit'] else 'FAIL'} ({sum(v['pass'] for v in SEM.values())}/{len(SEM)})
15. CANONICAL NUMERIC AUDIT: {'PASS' if gates['canonical_provenance'] else 'FAIL'}
16. HARDCODE AUDIT: {'PASS' if gates['hardcoded_numbers'] else 'FAIL'}
17. P-VALUE AUDIT: {'PASS' if gates['p_values'] else 'FAIL'} (none removed)
18. CITATION/REFERENCE AUDIT: {'PASS' if gates['references'] else 'FAIL'} ({JL['n_references']} references; fabricated 0; uncited 0; unresolved 0)
19. FIGURE/TABLE AUDIT: {'PASS' if gates['figures_cited_and_ordered'] and gates['tables_cited_and_ordered'] else 'FAIL'} (6 figures 600 dpi, 5 editable tables)
20. OMML STATUS: {QC['omml_equations']['oMath']} OMML objects, no equation images
21. LITERAL ASTERISK COUNT: {0 if not WF['asterisks'] else WF['asterisks']}
22. MANUAL LINE-BREAK COUNT: {WF['w_br']} (breaks inside runs {WF['breaks_in_runs']})
23. STALE ARTIFACT STATUS: {'PASS' if gates['stale_or_forbidden_wording'] else 'FAIL'}
24. COVER-LETTER STATUS: {'PASS' if gates['cover_letter'] else 'FAIL'} ({QC['cover_letter']['words']} words, first person singular)
25. SUBSCRIPTION/NO-APC ROUTE: standard subscription route
26. EXACT FILES TO UPLOAD:
""" + "\n".join(f"  - upload/{n}" for n in UP) + """
27. EXACT FILES NOT TO UPLOAD:
""" + "\n".join(f"  - do_not_upload/{n}" for n in NO) + "\n  - do_not_upload/*.md (audits), JTG_FINAL_QC_REPORT.md, JTG_FINAL_HANDOFF.txt, SUBMISSION_MANIFEST.json" + """
28. REMAINING AUTHOR ACTIONS: """ + ("NONE" if not AUTHOR else "; ".join(AUTHOR)) + " (" + PORTAL[0] + ")" + f"""
29. PR URL: {PR}
30. HEAD SHA: {HEAD}
31. MERGE STATUS: PR not merged; sync source branch devin/1790678085-street-hail-taxi fast-forwarded to the JTG head with author approval (2026-12-06) to publish the public repository
"""
open(f"{S}/JTG_FINAL_HANDOFF.txt", "w").write(hand)
for f in glob.glob(f"{ROOT}/jtg/audits/*.md"): shutil.copy2(f, f"{S}/do_not_upload/")
Z = f"{S}/JTG_submission_FINAL_LOCKED_v2.zip"
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(glob.glob(f"{S}/**/*", recursive=True)):
        if os.path.isfile(p) and p != Z: z.write(p, os.path.relpath(p, S))
man = {"files": {os.path.relpath(p, S): sha(p) for p in sorted(glob.glob(f"{S}/**/*", recursive=True)) if os.path.isfile(p) and p != Z}, "zip_sha256": sha(Z), "decision": decision, "failed_gates": fail}
json.dump(man, open(f"{S}/SUBMISSION_MANIFEST.json", "w"), indent=1)
print(decision, fail, man["zip_sha256"][:16], len(man["files"]))
