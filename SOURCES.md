# Sources

Checked 30 Nov 2026; the trip file rows were brought up to date by the audit on 1 Dec 2026. Local copies of the paper and pages sit in `private/` and the trip files in the shared cache; none of them is published.

## The paper

| Source | URL | Version and hash | License | Used for |
|---|---|---|---|---|
| DIVAN paper, PDF | https://arxiv.org/abs/2503.08463 | arXiv 2503.08463v1 (the only version listed), 13 pages, sha256 `be68713947f49faf9fb980585f6dcd96849945f6e647e26df30fe940bdcb0f40` | CC BY 4.0 | Read in full: every page viewed as an image, every figure inspected |
| DIVAN author source | https://arxiv.org/e-print/2503.08463v1 | gzip tar, sha256 `6a19a63250f2b11cd53463ac33f8fe21859fe0c5b2a0131849e6beac685d5a80`; `main.tex` 1,048 lines | CC BY 4.0 for the paper; the bundled `acmart.cls` keeps its own notice | Exact pseudocode, algorithms, captions and the original figure files; `main.tex` read through EOF |
| arXiv abstract page | https://arxiv.org/abs/2503.08463 | fetched 30 Nov 2026 | n/a | Submission history: v1 only, 11 Mar 2025 |

## Code

None released. Neither the PDF nor the LaTeX source links a repository. GitHub repository search on 30 Nov 2026 returned 151 unrelated hits for "DIVAN visualization" (top 10 checked) and none for "processing-in-memory" aggregation visualization. The study reimplements the mechanism from Sections 3.1, 5 and 6, and the histogram binning of Section 3.2 for the baseline check B4.

## Data and its terms

| Source | URL | Version and hash | License or terms | Used for |
|---|---|---|---|---|
| TLC trip record data page | https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page | fetched 30 Nov 2026 | no license stated on the page | Links to the monthly files and the data dictionary |
| TLC yellow trip data dictionary | https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf | dated March 18, 2025, 1 page, sha256 `b9e9f0ecfa6bd9cc847283379173fd764fe1ab76d2fa143329f541cb1f479993` | nyc.gov terms | Column meanings; tip_amount holds card tips only |
| TLC trip records user guide | https://www.nyc.gov/assets/tlc/downloads/pdf/trip_record_user_guide.pdf | last updated September 23, 2019, 6 pages, sha256 `ef1c8a67c5b1398f0a9abf370793c8bd7e3dee80089ff8e6ce85b8a2ce319164` | nyc.gov terms | Download routes; NYC Open Data described as a platform where agencies "share data for free, with everyone"; first 140 of 314 extracted lines read |
| nyc.gov terms of use | https://www.nyc.gov/main/terms-of-use | fetched 30 Nov 2026 | n/a | Sections I to IV read: lawful use only; site materials are City property with all rights reserved |
| NYC Open Data overview | https://opendata.cityofnewyork.us/overview/ | redirected to https://www.nyc.gov/opendata/get-started/what-is-open-data- on 30 Nov 2026 | n/a | The terms-of-use anchor was not in the fetched page |
| January 2019 yellow file | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet (the monthly link on the TLC page) | 110,439,634 bytes, sha256 `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`, pinned in `environment/inputs.json` | as above | Development slice: preflight, baseline and the discriminating-power check |
| April, July and October 2019 yellow files | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-04.parquet, and the same path for 2019-07 and 2019-10 | 110,139,137, 93,877,343 and 106,293,373 bytes, sha256 `0903fb6c20ef49f1bc1238ac5e7ea00d963477b14cf62f2440c090ac920d8013`, `f4136f0df68a90415ca42c48956db12d82b957f0a941145c2bf7346053a564e4` and `7a29ec212d73381398ef94d1ad3ba3963d157e57d2373dad0345981223c248fd`, pinned in `results/extension/inputs-eval.json` after the seal | as above | Evaluation cohort of the sealed protocol |

Release decision for the data: raw trip files stay in `cache/` and are never redistributed. The site may show derived aggregates and images with attribution to the TLC. This rests on reading the terms above, not on legal advice.

## Prior work and novelty search

Metadata from OpenAlex unless noted. Only titles, authors, venues and citation counts were read for these; no full text.

| Work | Link | Used for |
|---|---|---|
| Berchtold, Jagadish, Ross. Independence diagrams: a technique for visual data mining. KDD 1998 | https://openalex.org/W152920516 (paper's reference [8]: https://www.aaai.org/Library/KDD/1998/kdd98-021.php) | Direct predecessor; does not split a value across bins. 32 citing works in OpenAlex |
| Berchtold, Jagadish, Ross. Independence diagrams: a technique for data visualization. J. Electronic Imaging 2000 | https://doi.org/10.1117/1.1289356 | Journal version |
| Genest, Nešlehová. A primer on copulas for count data. ASTIN Bulletin 2007 | https://doi.org/10.1017/S0515036100014963 | Ties make rank-based dependence non-unique |
| Genest, Nešlehová, Rémillard. Asymptotic behavior of the empirical multilinear copula process under broad conditions. JMVA 2017 | https://doi.org/10.1016/j.jmva.2017.04.002 | Spreading ties evenly, the expectation under a random tie order |
| Vartak, Rahman, Madden, Parameswaran, Polyzotis. SeeDB. PVLDB 2015 | https://doi.org/10.14778/2831360.2831371 | Deviation-based ranking of views |
| Poosala, Haas, Ioannidis, Shekita. Improved histograms for selectivity estimation of range predicates. SIGMOD 1996 | https://doi.org/10.1145/233269.233342 | Approximate equi-depth histograms (paper's reference [29]) |
| Karnin, Lang, Liberty. Optimal quantile approximation in streams. FOCS 2016 | https://doi.org/10.1109/FOCS.2016.17 | Rank-error guarantees for quantile summaries |
| Gan, Ding, Tai, Sharan, Bailis. Moment-based quantile sketches. PVLDB 2018 | https://doi.org/10.14778/3236187.3236212 | Precomputed summaries merged for subpopulations |
| Manousis, Zhuo, Ben Basat, Liu, Sekar. Subpopulation analytics in multidimensional data streams. PVLDB 2022 | https://doi.org/10.14778/3551793.3551867 | Quantiles over arbitrary subpopulations |

Search services: OpenAlex API (works citing W4414578289 and W152920516, keyword searches), Semantic Scholar API (citations of arXiv:2503.08463 returned an empty list; two detail calls were rate-limited), arXiv API and abstract page, GitHub repository search. Raw responses are kept in `private/novelty/`.
