# Citation ecology audit

Reference list: 51 entries, numbered by first appearance (Vancouver). DOI references verified against Crossref: 44; non-DOI sources: 7 (book, data sets and official documents in reconstruction/lit/nondoi_refs.json). Raw Crossref responses and a ledger with UTC time, byte size and SHA-256 are stored in data/raw/crossref_reconstruction/.

Automated checks (reconstruction/manuscript_qc_results.json): every cited number resolves to a list entry; every list entry is cited; first-citation order is 1..N; no orphan references.

## Ecology by role in the argument

| Role in argument | Keys (in order of first citation) | Assessment |
|---|---|---|
| Accessibility and constructed indicators | [1] hansen1959, [2] geurs2004, [3] oecd2008, [4] greco2019 | Crossref-verified |
| Location-allocation / spatial optimization | [5] hakimi1964, [6] church1974, [7] murray2010, [8] murray2023 | Crossref-verified |
| Order statistics, selection bias, winner's curse | [9] david2003, [10] smith2006, [11] capen1971, [12] thaler1988, [13] ioannidis2008, [14] varma2006, [15] efron2011, [16] andrews2024, [17] barnett2005, [18] kriegeskorte2009, [19] strathern1997 | Crossref-verified |
| Spatial representation, MAUP, error propagation | [20] openshaw1984, [21] fotheringham1991, [22] kwan2012, [23] heuvelink1989, [24] couclelis2003, [25] devillers2010, [29] aerts2003 | 6 Crossref-verified, 1 non-DOI |
| Researcher degrees of freedom / multiverse | [26] simmons2011, [27] steegen2016, [28] simonsohn2020 | Crossref-verified |
| Spatial validation and transferability | [30] roberts2017, [31] ploton2020, [32] meyer2021, [33] altman2000, [34] steyerberg2016, [35] wenger2012, [46] yates2018 | Crossref-verified |
| Spatial nulls and permutation inference | [36] besag1977, [37] manly2007, [38] wagner2015 | Crossref-verified |
| Data and software | [39] osm, [40] boeing2017, [41] monitor, [42] nlni, [43] tlc, [44] sgtaxi, [45] lta | 1 Crossref-verified, 6 non-DOI |
| Taxi search and spatial equilibrium | [47] frechette2019, [48] buchholz2022, [49] yang2010 | Crossref-verified |
| Triangulation and reproducibility | [50] munafo2018, [51] lawlor2016 | Crossref-verified |

## Judgement

- The literature now supports the new central claim. The selection-bias and winner's-curse line (optimizer's curse, regression to the mean, selection bias in model selection, double dipping, Goodhart) supplies the mechanism; spatial validation and transferability literature supplies the external-validation logic; spatial nulls supply inference.
- Accessibility and location-allocation references frame constructed spatial selectors as a general class, so the paper is not positioned as a taxi paper.
- Taxi-market references are limited to three economic/equilibrium studies used to interpret why road hierarchy and supply align; they are not used as evidence of waiting time.
- Data sources (OSM, TLC, LTA taxi availability, NLNI, Tokyo user survey) are cited as data, with access URLs.
- Possible gaps that a reviewer may raise: recent spatial cross-validation work in transport demand modelling and methods for MAUP-sensitive network representations. These are not required for the claims made.
- No reference is cited for a claim it does not support; Crossref metadata (title, container, year) match the bibliography entries generated from it.
- Journal-specific reference formatting has not been applied (no journal selected).
