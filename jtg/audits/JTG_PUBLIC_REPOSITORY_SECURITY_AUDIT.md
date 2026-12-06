# Public repository security audit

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
