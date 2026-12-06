# Citation ecology audit

Reference list: {{_n_references|raw}} entries, numbered by first appearance (Vancouver). DOI references verified against Crossref: {{_n_doi|raw}}; non-DOI sources: {{_n_nondoi|raw}} (book, data sets and official documents in reconstruction/lit/nondoi_refs.json). Raw Crossref responses and a ledger with UTC time, byte size and SHA-256 are stored in data/raw/crossref_reconstruction/.

Automated checks (reconstruction/manuscript_qc_results.json): every cited number resolves to a list entry; every list entry is cited; first-citation order is 1..N; no orphan references.

## Ecology by role in the argument

| Role in argument | Keys (in order of first citation) | Assessment |
|---|---|---|
{{_ecology_rows|raw}}

## Judgement

- The literature now supports the new central claim. The selection-bias and winner's-curse line (optimizer's curse, regression to the mean, selection bias in model selection, double dipping, Goodhart) supplies the mechanism; spatial validation and transferability literature supplies the external-validation logic; spatial nulls supply inference.
- Accessibility and location-allocation references frame constructed spatial selectors as a general class, so the paper is not positioned as a taxi paper.
- Taxi-market references are limited to three economic/equilibrium studies used to interpret why road hierarchy and supply align; they are not used as evidence of waiting time.
- Data sources (OSM, TLC, LTA taxi availability, NLNI, Tokyo user survey) are cited as data, with access URLs.
- Possible gaps that a reviewer may raise: recent spatial cross-validation work in transport demand modelling and methods for MAUP-sensitive network representations. These are not required for the claims made.
- No reference is cited for a claim it does not support; Crossref metadata (title, container, year) match the bibliography entries generated from it.
- Journal-specific reference formatting has not been applied (no journal selected).
