# Public clean-clone reproduction

Procedure (jtg/scripts/public_export_clean_clone.sh): export tracked files at HEAD, remove paths excluded from public release (data/raw/zenodo_review data/raw/journal data/raw/anon_github data/raw/github_privacy data/raw/crossref_jtg data/raw/human_audit jtg/JTG_TASK_PROMPT.txt jtg/JTG_WORKNOTES.md analysis/review_access.json), commit to a new repository, clone into an empty directory, rebuild the JTG manuscript, figures and tables, and compare with the private build.

| Comparison | Result |
|---|---|
| source | export |
| jtg/build/JTG_MANUSCRIPT_PLAIN.txt | True |
| jtg/build/manuscript_value_trace.json | True |
| jtg/build/final/JTG_FINAL_MANUSCRIPT_PLAIN.txt | True |
| figures_sha256_equal | True |
| registry_sha256_equal | True |
| raw_data_present_in_public_state | False |
| verdict | PASS |

Classification: PARTIAL PUBLIC REPRODUCTION. From public code and the committed canonical registry, the manuscript text, all numbers, tables and figures regenerate identically. Upstream city analyses (raw to registry) require third-party raw data that are not redistributed (data/raw is not tracked); acquisition ledgers with URLs, versions and checksums are provided. Full raw-to-registry reproduction was verified in earlier private clean clones (NYC gates, Singapore gates, manuscript reconstruction). The public mirror has not been synchronized in this task.
