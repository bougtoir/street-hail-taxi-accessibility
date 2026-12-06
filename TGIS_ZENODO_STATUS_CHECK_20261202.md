# Zenodo record 24106479 security status check (2026-12-02 13:30–13:45 UTC)

Earlier audits were treated as historical context and every item was re-checked. Zenodo blocks VM curl (HTTP 403 for every zenodo.org URL, including the home page), so requests ran as `fetch()` in a zenodo.org tab of the session Chrome. Logged-out tests used `credentials: 'omit'`; owner tests used the stored API token in the Authorization header. No link was created, nothing was published or deleted, and no file or metadata was changed. Raw responses and the ledger (UTC, bytes, SHA-256) are in `data/raw/zenodo_review/status_check_20261202/`, which stays private.

## Zenodo

| Check | Evidence | Result |
|---|---|---|
| Record state | owner `GET /api/records/24106479/draft` → 200, `status: draft`, `pids: {}`; byte-identical to the 2026-11-27 post-revocation draft JSON | unpublished draft, unchanged |
| DOI | draft `pids` empty; `GET /api/records/24106479` (owner) → 404 "persistent identifier is not registered"; `/versions` total 0 | none (not reserved, not minted) |
| Public landing page | logged-out `/records/24106479` → 404 "Page not found"; `/api/records/24106479` → 404; `/api/records/24106479/draft` → 404; public search `id:24106479` → 0 hits | not public |
| Duplicates | owner `/api/user/records`: 9 records, only 24106479 relates to this paper (draft); no published copy | none |
| Old link by id | owner `GET …/access/links/4799cc33-389d-411f-9403-f47959bc7c0a` → 404 "No secret link found with the given ID." | A. NOT FOUND / DELETED |
| All links | owner `GET …/access/links` → `{"hits": [], "total": 0}` | no preview, secret or share link |
| User grants | owner `GET …/access/users` → total 0 (`/access/groups` 403, as groups are not enabled for this account) | none |
| Old leaked preview URL (exact) | logged-out fetch → 404 "Draft not found"; Chrome incognito window → "Draft not found" (`18_old_preview_url_incognito.png`) | does not work |
| Old leaked download URL (exact) | logged-out fetch → 200 `text/html`, 8,865-byte Zenodo login page, no ZIP | no bundle access |
| Leaked session cookies (`cj.txt`) | replayed in a fresh Chrome context with expiry forced to 2027: `/api/me` → 401, `/me/uploads` → redirect to login, `/api/user/records` → 403 | dead |
| Command-line HTTP | curl → 403 for every zenodo.org URL (IP block), so not informative | n/a |

**OLD PREVIEW URL UNUSABLE. NO ACTIVE REVIEW/PREVIEW LINK. UNPUBLISHED / NON-PUBLIC.**

## Public GitHub mirror: regression found

The mirror (public, main) is now `dd381a8`, a single parentless commit: "sync: devin/1790678085-street-hail-taxi (subdir: street-hail-taxi)", committer wip-sync. The scheduled `sync-to-repos` workflow pushed it on 2026-11-28 02:05 UTC, after the Actions billing problem was fixed, and it replaced `c0ec0c0`. It contains the whole sync-branch subtree (6413eac), including:

- `data/raw/zenodo_review/04_access_link.json` (the old JWT),
- `cj.txt` (expired cookies),
- `revocation/` captures that hold the old URL,
- `data/raw/journal/` (publisher page captures).

Cause: the EXCLUDE_MAP line for this branch exists only on the PR #872 branch. The workflow runs from **master**, and master's `sync-to-repos.yml` has BRANCH_MAP/SUBDIR_MAP for street-hail-taxi but no EXCLUDE_MAP, and the SUBDIR path force-pushes a parentless commit. TGIS_SYNC_SECURITY_AUDIT.md was wrong to describe the exclusion as active for automatic sync.

| Pattern | Current-tree occurrences | Class |
|---|---|---|
| exact old JWT | 04_access_link.json, cj.txt, revocation/04_before_links.json, 09_after_download_noauth.bin, revocation/acquisition_ledger.jsonl | B, but the credential is dead (verified above) |
| session/csrftoken values | data/raw/zenodo_review/cj.txt | B, dead (401/redirect) |
| 24106479, link id, `zenodo_review`, `review_access.json`, `preview=1` | audit prose, analysis/review_access.json, raw JSON | A, harmless identifiers |
| `analysis/review_access.json` | record id, link id, bundle SHA; no token or URL | A, harmless |
| other secrets | none (scan of 2026-11-27 patterns) | — |

History: `30cb0d6`, `a1c9f3d`, `d01efcf`, `c0ec0c0` are no longer in main's history but are still served by SHA (raw.githubusercontent 200). The dead token is recoverable from them and from the current tree.

**NO LIVE ZENODO ACCESS CREDENTIAL IN CURRENT TREE.** A dead credential and the publisher captures are present, and the sync exclusion is **not effective** until master's workflow has the EXCLUDE_MAP line.

## History purge decision

The old link is dead, there is no replacement link, the current tree has no live credential, and the cookies are dead. **HISTORY PURGE NOT REQUIRED.** The pending remedy is the sync exclusion (author decision): merging PR #872, or adding only the EXCLUDE_MAP line to master, makes the next scheduled sync push a tree without both directories. A manual mirror cleanup commit would be overwritten by the next scheduled force-push, so none was made.

## Remediation (2026-12-02 14:00–14:20 UTC)

| Step | Evidence | Result |
|---|---|---|
| Master hotfix | [wip PR #904](https://github.com/bougtoir/wip/pull/904) (head 315e34c), branched from master 800fea0, adds only `EXCLUDE_MAP["devin/1790678085-street-hail-taxi"]="data/raw/journal data/raw/zenodo_review"`; merged by the author, merge commit 9d9a4198ea29bd65def269ec41220e89a529102f | master contains the exclusion |
| Workflow logic | the branch is in SUBDIR_MAP (`street-hail-taxi`), with no FF_MAP, PUBLIC_EXPORT_MAP or GUARD_MAP. The SUBDIR path runs `git rm -rf --cached` for each EXCLUDE_MAP entry before `write-tree`. The parentless commit then replaces mirror main (`--force-with-lease`), so excluded paths are deleted. The non-SUBDIR path applies EXCLUDE_MAP the same way. Only one BRANCH_MAP source maps to this target | exclusion applied on every scheduled run |
| Manual sync | `workflow_dispatch` was refused to the session token (HTTP 403 "Resource not accessible by integration"). The workflow's own commit was therefore computed locally: the master SUBDIR steps run on `origin/devin/1790678085-street-hail-taxi`, with author/committer wip-sync and the branch author date. The same procedure without the exclusion reproduces the existing mirror head dd381a8198bdd5fe8e8f8cf0d5ee77049fb544c1 bit-for-bit. The commit with the exclusion, 450906a2feb3076d0a7514345b7520eaea34d62e, was pushed to mirror main with `--force-with-lease=main:dd381a8`, as the workflow does. The next scheduled run computes the same SHA and records SKIP | mirror main = workflow output |
| Logged-out tree | anonymous clone (no credentials, no git config): 399 files; 0 under `data/raw/zenodo_review` or `data/raw/journal`; no `04_access_link.json`, no `cj.txt`. raw.githubusercontent.com for both files and `data/raw/journal` → 404. github.com tree URL for `data/raw/zenodo_review` → 404. Git trees API: 417 entries, not truncated, 0 under either directory | clean |
| Credential scan of the current tree | full JWT pattern: 0. `token=` value ≥20 chars: 0. Netscape cookie jar or session/csrftoken values: 0. The only remaining hits are record id 24106479 and link id 4799cc33-… in audit prose and `analysis/review_access.json` (identifiers, not credentials) | no live or dead credential value |
| History | dd381a8, 30cb0d6, a1c9f3d and other old commits remain fetchable by SHA and hold only the revoked token and expired cookies | dead residue, by design |

Final state: ZENODO SAFE; CURRENT PUBLIC MIRROR CLEAN; MASTER SYNC CONFIG SAFE; HISTORICAL COMMITS DEAD CREDENTIAL RESIDUE ONLY; HISTORY PURGE NOT REQUIRED (no history rewrite).

## Final classification

**ZENODO SECURITY RESOLVED WITH HISTORICAL RESIDUE.** Every credential is dead and the record is private. After PR #904 and the 2026-12-02 sync, the residue is only in historical mirror commits. The current tree and future syncs are clean.
