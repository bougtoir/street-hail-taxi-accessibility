# Final public repository audit (logged-out clone)

Script: jtg/scripts/audit_public_repo.py (clone without credentials; unauthenticated web check).

| Check | Result |
|---|---|
| audited_utc | 2026-12-06T12:54:00Z |
| url | https://github.com/bougtoir/street-hail-taxi-accessibility |
| public_api_private_flag | None |
| visibility | None |
| api_error | HTTP Error 403: rate limit exceeded |
| logged_out_web_status | 200 |
| logged_out_clone | True |
| head | 8d7103940976e22e627f7d5ce484b3201f766fb5 2026-12-06T11:09:11Z sync: devin/1790678085-street-hail-taxi (subdir: street-hail-taxi) |
| n_files | 1481 |
| license_present | True |
| readme_present | True |
| readme_describes_jtg_article | True |
| required_content_present | {'manuscript builder': True, 'canonical registry (JTG article)': True, 'JTG build wrapper': True, 'NYC external validation code/results': True, 'Singapore supply validation code/results': True, 'Singapore geometry repair': True, 'human geometry audit': True} |
| acquisition_ledgers | 16 |
| secret_pattern_hits | [] |
| private_paths | [] |
| n_review_links | 100 |
| master_exclude_map | data/raw/journal data/raw/zenodo_review |
| publicly_accessible | True |
| security_pass | True |
| content_pass | True |
| pass | True |

Sync: the sync source branch devin/1790678085-street-hail-taxi was fast-forwarded to the JTG head (no wip history rewritten); the established sync workflow publishes the subdirectory as one release snapshot on the public main, with master EXCLUDE_MAP removing data/raw/journal and data/raw/zenodo_review. The remaining review-link matches are expired anonymous review URLs quoted in audit documents of earlier versions (no tokens).

Verdict: PASS
