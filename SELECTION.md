# Paper selection: Kenneth A. Ross, Columbia University

Checked 30 Nov 2026. Sources: his publication list (http://cudbg.github.io/karpublications), Semantic Scholar author 144812095, an arXiv author query, the papers' own text and the arXiv abstract pages for licenses. DBLP answered scripted requests with a bot check, so it was not used.

Window: papers from 2023 onward. His list has four papers with a 2023 to 2026 venue year. Semantic Scholar has the same four plus the prefix sum paper, which his list dates to 2020 and which was first posted to arXiv in December 2023. The arXiv author query adds no other paper, and no 2024 paper by him was found. A sixth candidate came up on a name match and fails authorship, so this list has six candidates, five of them his.

Machine for the gate: Apple M4 Pro laptop, CPU only (no NVIDIA GPU, no AVX-512), free tools, about 4 hours for the whole package. Other jobs share the CPU, so wall-clock timings taken here would vary from run to run. Gate items: authorship, access, artifact, data, compute fit, scale. Substance weights: scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10.

## 1. A Data Aggregation Visualization System supported by Processing-in-Memory (DIVAN), chosen

- Venue: ADMS workshop at VLDB 2025. arXiv 2503.08463v1, 11 Mar 2025, license CC BY 4.0. PDF sha256 `be68713947f49faf9fb980585f6dcd96849945f6e647e26df30fe940bdcb0f40`, 13 pages.
- Authors: Junyoung Kim, Madhulika Balakumar, Kenneth Ross. Ross is last of 3; all three list Columbia University.
- Open access: https://arxiv.org/abs/2503.08463
- Code: none released; the full text has no repository link. The paper specifies the method with pseudocode: binning by sorting (Section 3.1), approximate binning through a 2^20-bucket histogram re-binned to 128 bins (3.2), every 3-column GROUP-BY aggregate (4), and a pixel rule that marks cells over- or under-represented against the product of the marginals (5).
- Data: NYC yellow taxi trips from 2019 and 2020 (about 100 million rows, 32 dimensions) and US flights from 2018 to 2022 (about 29 million rows, 24 dimensions), both through Kaggle mirrors. Kaggle metadata gives the flight mirror "CC0: Public Domain" and the taxi mirror "Database: Open Database, Contents: © Original Authors". An unauthenticated request to Kaggle's download endpoint for the flight mirror was redirected to a signed storage URL on 30 Nov 2026 (nothing was downloaded), so the mirrors appear fetchable without an account. Because the taxi contents belong to their publisher, the study would take the taxi data from the NYC Taxi and Limousine Commission (https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) and keep the mirror as a fallback. The January 2019 yellow file there answered HTTP 200 with 110,439,634 bytes on 30 Nov 2026. The nyc.gov terms of use (https://www.nyc.gov/main/terms-of-use) are not read yet; the reading stage does that.
- Gate: authorship pass. Access pass. Artifact pass as an R2 reimplementation: the mechanism is small and fully specified, and numpy, pyarrow or DuckDB install from pip. Data pass: the publisher copy needs no login. Compute fit pass for the binning and visualization claims. The processing-in-memory timings (45% to 64% faster than CPUs) need UPMEM hardware, so they stay out of scope and unrun. CPU timings will not be claimed from a shared laptop.
- Scale: the paper's full setting is C(32,3) = 4,960 aggregates of 128^3 = 2,097,152 cells each, about 10.4 billion cells or roughly 41.6 GB at 4 bytes per count (arithmetic, not a measurement). That is over the 16 GB per-package cap, so the study runs R4 scaled down: one to three monthly files and 8 to 12 dimensions (C(12,3) = 220 aggregates, about 1.8 GB). The binning claims depend on relative subset size and on value distributions, not on hardware. The paper states its own limit in relative terms too: approximate binning skews when the analysed subset is smaller than 1/2^13 of the preprocessed data.
- Substance: scientific value 18/30, centrality 18/25, headroom 16/20, scale invariance 12/15, application and fit 7/10 (a browser explorer over saved real aggregates is a direct application). Total 71/100.

## 2. SPALM: A Sparsity-Pattern-Adaptive Library for Matrices

- Venue: Proc. ACM Manag. Data (SIGMOD 2026), published 18 May 2026. DOI 10.1145/3802113.
- Authors: Junyoung Kim, Kenneth Ross. Ross is last of 2.
- Open access: Semantic Scholar marks it open access (hybrid, CC BY) at https://doi.org/10.1145/3802113. The ACM site answered scripted requests with a bot check (HTTP 403) on 30 Nov 2026, so only the abstract was read.
- Code: none found. The abstract has no link, and GitHub repository searches for "SPALM sparsity" and "sparsity-pattern-adaptive" returned nothing related.
- Data: "real-world and synthetic matrices" per the abstract; sources not identified yet.
- Gate: authorship pass. Access partial (abstract only). Artifact fail for this budget: a sparsity-adaptive multiplication library plus a DuckDB operator is a large C++ reimplementation. Compute fit doubtful: the headline result is a wall-clock speedup (up to 34x against popular CPU libraries), which depends on the hardware and on other jobs sharing the CPU. Scale unknown.
- Substance, from the abstract only: 22/30, 24/25, 10/20, 6/15, 7/10. Total 69/100.
- Runner-up if the reading stage finds a full text and released code.

## 3. AMULET: Adaptive Matrix-Multiplication-Like Tasks

- Venue: DaMoN 2023. arXiv 2305.08872v1 (CC BY 4.0); DOI 10.1145/3592980.3595301.
- Authors: Junyoung Kim, Kenneth Ross, Eric Sedlar, Lukas Stadler. Ross is 2nd of 4.
- Open access: https://arxiv.org/abs/2305.08872
- Code: no repository link in the full text. The system extends the Graal compiler and Truffle.
- Data: not checked, since the artifact item had already failed.
- Gate: authorship pass. Access pass. Artifact fail: the compiler extension is unreleased, and a faithful study means building a Graal compiler pass from source. Compute fit fails the fast-path preference: the results are wall-clock speedups over compilers, and for large matrices the system "typically performs within 15% of hand-tuned matrix multiplication libraries" (abstract).
- Substance: 16/30, 16/25, 10/20, 7/15, 6/10. Total 55/100.

## 4. GAMUT: Matrix Multiplication-Like Tasks on GPUs

- Venue: ADMS 2023 (VLDB workshops).
- Authors: Xincheng Xie, Junyoung Kim, Kenneth Ross. Ross is last of 3. Semantic Scholar spells the first name "Xinchen".
- Open access: none located. Semantic Scholar lists no open PDF, the arXiv author query has no version, and the one ADMS site path tried returned no page.
- Code and data: not checked.
- Gate: access fail; compute fail, since it needs an NVIDIA GPU and this laptop has none. Not scored.

## 5. Parallel Prefix Sum with SIMD

- Venue: ADMS 2020 per his publication list; arXiv 2312.14874v1 posted 22 Dec 2023 (CC BY 4.0). It falls inside the window only by its arXiv date.
- Authors: Wangda Zhang, Yanbin Wang, Kenneth A. Ross. Ross is last of 3.
- Open access: https://arxiv.org/abs/2312.14874
- Code: the paper points to http://www.cs.columbia.edu/~zwd/prefix-sum, which returned "Access Forbidden" on 30 Nov 2026. The implementation uses Intel AVX-512 intrinsics and POSIX threads, compiled with the Intel compiler 19.1.
- Data: generated random arrays, per the paper.
- Gate: authorship pass. Access pass. Artifact fail (code page forbidden). Compute fail: Apple silicon has no AVX-512, so a NEON port would be a different study, and the result is a wall-clock timing study.
- Substance, for reference: 14/30, 12/25, 10/20, 5/15, 6/10. Total 47/100.

## 6. First Contact: Data-driven Friction-Stir Process Control

- arXiv 2507.03177 (2025), categories eess.SY and cs.LG.
- Authors: James Koch, Ethan King, WoongJo Choi, Megan Ebers, David Garcia, Ken Ross, Keerti Kappagantula. The first page lists Pacific Northwest National Laboratory, Richland, WA.
- Gate: authorship fail. This is a different Ken Ross, matched on name only. Not scored.

## Why the winner won

DIVAN is the only candidate that passes every gate item on this machine without compiling a third-party toolchain and without resting on wall-clock timing. Its mechanism is small and fully specified, the taxi data is public from its publisher without login, and its binning and visualization claims can be tested on a CPU with pip-installed tools. The estimate that the primary experiment takes well under an hour comes from operation counts; nothing was run in this stage. The paper states a limit worth testing (the 1/2^13 subset threshold). Its outlier claim, equal-population axes against equal-width axes, rests on figures described in prose (Section 7.7, Figures 7 to 10); no detection measure appears in the part read for this stage. It is recent, first-authored by Junyoung Kim (his co-author on SPALM, AMULET and GAMUT), and extends his own independence diagrams (Berchtold, Jagadish and Ross, 1998, reference [8] in the paper). SPALM is newer, appeared in a stronger venue and scores within two points on substance, but no released code was found and its result is a speedup measurement.

Proposed study shape (proposed, unrun; the gap and ideas stages decide): reimplement exact and histogram-based binning and the pixel rule; measure bin-population error and cell-level agreement between the two as the analysed subset shrinks past 1/2^13 of the preprocessed rows; test whether equal-population and equal-width binning detect planted dependencies in real taxi columns, with and without injected outliers. Controls: exact sort-based binning for the approximation question, and equal-width binning with the same pixel rule for the outlier question.
