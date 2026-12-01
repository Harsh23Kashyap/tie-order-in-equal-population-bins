# Data and licenses

Checked 30 Nov and 1 Dec 2026. This file says what each input is, under what terms it was used, and what this repository publishes from it. It rests on reading the terms listed here, not on legal advice.

## Trip data

NYC Taxi and Limousine Commission (TLC) yellow taxi trip records, monthly parquet files from https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page.

| Month | Role | URL | Bytes | sha256 |
|---|---|---|---:|---|
| 2019-01 | development slice (baseline, preflight, power check) | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet | 110,439,634 | `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d` |
| 2019-04 | evaluation month | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-04.parquet | 110,139,137 | `0903fb6c20ef49f1bc1238ac5e7ea00d963477b14cf62f2440c090ac920d8013` |
| 2019-07 | evaluation month | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-07.parquet | 93,877,343 | `f4136f0df68a90415ca42c48956db12d82b957f0a941145c2bf7346053a564e4` |
| 2019-10 | evaluation month | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-10.parquet | 106,293,373 | `7a29ec212d73381398ef94d1ad3ba3963d157e57d2373dad0345981223c248fd` |

The pins live in `environment/inputs.json` and `results/extension/inputs-eval.json`, and every run script refuses a file whose hash differs.

Terms read:

- The trip record data page states no license for the files.
- The yellow trip data dictionary (dated March 18, 2025) gives the column meanings; `tip_amount` holds card tips only.
- The TLC trip records user guide (last updated September 23, 2019) describes NYC Open Data as a platform where agencies "share data for free, with everyone".
- The nyc.gov terms of use (https://www.nyc.gov/main/terms-of-use), sections I to IV: lawful use only, and site materials are City property with all rights reserved.

Release decision: no trip file and no trip row is in this repository or on the site. Published outputs are derived counts, value shares, image scores, group scores, ranks, top 30 lists and verdicts, with attribution to the TLC. The records describe trips, not named people, and no attempt was made to identify anyone.

## Paper

"A Data Aggregation Visualization System supported by Processing-in-Memory", Junyoung Kim, Madhulika Balakumar and Kenneth A. Ross, arXiv 2503.08463v1 (https://arxiv.org/abs/2503.08463), CC BY 4.0. The paper is cited and its method described in our own words. No paper text, figure or PDF is in this repository. No DIVAN code was released, so none is used.

## Our code and documents

MIT (`LICENSE`), Copyright (c) 2026 Harsh Kashyap. This covers the Python package in `src/`, the scripts, tests and validator, the site source and its build checks, and the documents and result files written for this study.

## Dependencies

| Package | Version | License | Where |
|---|---|---|---|
| numpy | 2.3.5 | BSD-3-Clause | research code |
| pyarrow | 22.0.0 | Apache-2.0 | research code (reads parquet) |
| pytest | 9.0.1 | MIT | tests |
| pluggy | 1.7.0 | MIT | pytest dependency |
| iniconfig | 2.3.1 | MIT | pytest dependency |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | pytest dependency |
| Pygments | 2.21.0 | BSD-2-Clause | pytest dependency |
| Vite | 7.3.8 | MIT | site build, not shipped |
| TypeScript | 5.9.3 | Apache-2.0 | site build, not shipped |
| @fontsource-variable/archivo | 5.3.0 | OFL-1.1 | font files shipped in the site |
| @fontsource-variable/public-sans | 5.3.0 | OFL-1.1 | font files shipped in the site |

Versions are the ones in `environment/uv.lock` and `website/package-lock.json`. Notices and credits are in `THIRD_PARTY_NOTICES.md`.
