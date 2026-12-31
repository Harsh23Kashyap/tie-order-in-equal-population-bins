# Tie order inside equal-population bins: a study of DIVAN's recommendation

[Study website](https://harsh23kashyap.github.io/tie-order-in-equal-population-bins/)

An independent reimplementation and extension of "A Data Aggregation Visualization System supported by Processing-in-Memory" (DIVAN) by Junyoung Kim, Madhulika Balakumar and Kenneth A. Ross (ADMS at VLDB 2025, arXiv 2503.08463v1), with a static site that replays the saved results.

DIVAN cuts every column into 128 bins of equal population, so a value that covers many rows fills several bins, and the order of the tied rows decides which of them land in which bin. A group is the 56 images that share two axis columns; the Section 6 recommendation ranks the 120 groups by summed image score and shows the top 30.

## Question

When DIVAN spreads one frequent value over several equal-population bins, does the order of the tied rows change which groups its recommendation ranks first?

## Finding

- With ties kept in file order, 12 of the 30 top-ranked groups differed from the top 30 under random tie orders shared by every column, in each of April, July and October 2019.
- In the control, all 171 pairs of the 19 shared random tie orders gave the same top 30 in every month, with a largest difference of 0 groups.
- File order ranked first of the 20 tie orders compared in each month, which gives p = 0.05, the smallest value a rank test with 19 seeds can return. The size of the effect is the 12 changed groups against 0 between any two seeds.
- The target fixed before any evaluation month was opened (at least 3 changed groups, more than between any two seeds, and p = 0.05) was met in all three months, so the protocol's verdict is supported.

Limits that sit with this finding: the paper does not state its tie order, so this study does not show which order DIVAN uses or whether DIVAN's own top 30 would change. File order and pickup-time order gave the same top 30, so time order cannot be told apart from any other structure in the file that follows time. The study counts which groups enter and leave the top 30, not whether either list is more useful to a person.

Full results with every denominator are in `FINDINGS.md`; every sentence used on the site is in `CLAIMS.md` and `claims.json`, each with its evidence pointers.

## What was reproduced, what was extended, what the application does

- Reproduced (independent reimplementation, at a smaller scale): the paper's equal-population binning (Section 3.1), its histogram binning (Section 3.2), the pixel rule (Section 5) and the image and group scores (Section 6), on one month of TLC yellow taxi trips at a time with 16 columns chosen here. On January 2019, $0 tips were the majority value of 40 of 128 tip bins, 39 of which contain only $0, against the 39-bin block in the paper's Figure 7(a). See `BASELINE_FIDELITY.md`. No DIVAN code was released, so nothing here runs the authors' code, and nothing measures processing-in-memory hardware or speed.
- Extended and measured: a sealed experiment (`PROTOCOL.md`, sealed by `results/freeze.json` before any evaluation month was downloaded) with 42 tie orders per month on April, July and October 2019: file order, numpy's default sort, pickup-time order, 19 random orders shared by every column, 19 runs with one random stream per column, and a shuffled null.
- The application (`website/`): a replay of the saved results. Pick a month and two tie rules, see which of the 120 column pairs stay in, enter or leave the top 30 on a triangle of all pairs, inspect any pair's rank under five rules, step through four comparisons, and download the comparison as JSON with its provenance. `website/tools/check_export.py` checks a downloaded file against the month file it names.

## Evidence labels

Each claim carries one of these labels: `locally frozen` (fixed in the sealed protocol), `actual local execution` (run on the author's laptop), `separately implemented local validation` (a validator written apart from the producer code rebuilt the file arm's 6,720 image scores per month from the raw trip files, passed 90 of 90 checks and rejected 10 of 10 planted corruptions), `clean rerun` (a fresh environment reproduced all 129 result files and the analysis byte for byte), `authored diagnostic` (a count over saved outputs, outside the protocol) and `unrun`. The validator comes from the same model family as the producer code, so it gives separate context, not independent replication.

## Layout

| Folder | What it holds |
|---|---|
| `src/tiebin/` | numpy reimplementation of the binning, images, scores and analysis plan |
| `scripts/` | run scripts, sealed runners, diagnostics, receipt wrapper |
| `tests/` | unit tests on small synthetic arrays and the sealed runners' refusals |
| `validate/` | the separately written validator |
| `environment/` | `pyproject.toml`, `uv.lock` and the pinned data input |
| `results/` | first outputs, development checks, validation, the rerun record and the seal |
| `website/` | the site source, its build checks and the built `dist/` |
| `qa/` | the local QA report, screenshots, accessibility and Lighthouse summaries |

Each code folder has its own README.

## Install and test

Needs uv and CPython 3.14 (uv can fetch the interpreter).

```
cd environment && uv sync --frozen --no-build && cd ..
environment/.venv/bin/python -m pytest -q tests
```

The sealed runners and one test import the seal checker `prt.integrity` from `../../toolkit/prt/`, two folders above this repository, which is not published here. Without it, pytest reports 19 passed and 1 failed with `ModuleNotFoundError: No module named 'prt'`, and the sealed runners stop at that import. The seal itself can be checked without it:

```
python3 -c "import hashlib,json; r=json.load(open('results/freeze.json')); bad=[p for p,h in r['files'].items() if hashlib.sha256(open(p,'rb').read()).hexdigest()!=h]; print('seal ok' if not bad else bad)"
```

## Data

The trip files are not in this repository: the TLC states no license for them, so only derived counts, scores, ranks and verdicts are published. The scripts read them from `../../cache/tlc/` (the paths in `environment/inputs.json` and `results/extension/inputs-eval.json`) and refuse a file whose sha256 differs from its pin.

```
mkdir -p ../../cache/tlc
for m in 01 04 07 10; do curl -sS -o ../../cache/tlc/yellow_tripdata_2019-$m.parquet https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-$m.parquet; done
shasum -a 256 ../../cache/tlc/yellow_tripdata_2019-*.parquet
```

Expected sha256: 2019-01 `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`, 2019-04 `0903fb6c20ef49f1bc1238ac5e7ea00d963477b14cf62f2440c090ac920d8013`, 2019-07 `f4136f0df68a90415ca42c48956db12d82b957f0a941145c2bf7346053a564e4`, 2019-10 `7a29ec212d73381398ef94d1ad3ba3963d157e57d2373dad0345981223c248fd`.

## Validate, rerun, recompute

- Validator, writing nothing: `environment/.venv/bin/python -B validate/validate_extension.py`. It needs the four trip files above, because it reads January 2019 and checks each file against its pin. Its last line is `passed {'2019-04': 12, '2019-07': 12, '2019-10': 12} supported`. Rebuilding image scores from the trip files is `validate/recompute_images.py`; its commands are in `validate/README.md`.
- The rerun's result files: `results/rerun.json` records the comparison, and `results/rerun/run-001-result-files.sha256` holds the sha256 of the 130 rerun files. `cd results/extension/run-001 && shasum -a 256 -c ../../rerun/run-001-result-files.sha256` checks that the first run's files carry the same bytes.
- A full extension run took 21 to 31 minutes of wall time per month on a shared M4 Pro laptop (the receipts give 1,868.1 s, 1,264.6 s and 1,311.6 s). The exact commands are in `PROTOCOL.md` under Unrun and in `scripts/README.md`; every runner refuses to write over an existing output directory.

## Build and preview the site

Needs Node 20.19 or newer (built here with Node 24.18).

```
cd website
npm ci
npm run build      # fonts, public/data.json from validated results, type check, dist/
npm run check      # projection check PASS, site check PASS
npm run preview    # serves dist/ on 127.0.0.1
```

`SITE_BASE` sets the base path at build time (default `./`). When the site is served under a nested path, set it to that absolute path so the 404 page finds its assets.

## Limits

- An independent reimplementation of the paper's binning, pixel rule and score, run on one month of 2019 NYC taxi trips at a time with 16 columns chosen here, not on the paper's data or in its setting.
- The paper does not state its tie order, so this study does not show which order DIVAN uses or whether DIVAN's own top 30 would change.
- Because file order and pickup-time order gave the same top 30, this study cannot tell time order apart from any other structure in the file that follows time.
- Usefulness is unmeasured: no rater study was run.
- The validator rebuilt 3 of the 39 seeded arms from the raw trip files, on 480 sampled images each and only in April.
- The sort-based baseline cross-check `scripts/run_baseline.py` on January 2019 is unrun; its command is in `BASELINE_FIDELITY.md`.
- Nothing here tests processing-in-memory hardware or speed.

## Licenses and credits

- Code and documents written for this study: MIT, see `LICENSE`.
- The paper: CC BY 4.0. It is cited and described in our own words; no text or figure from it is copied here.
- Data: NYC TLC yellow taxi trip records, with no license stated; see `DATA_AND_LICENSES.md`.
- Fonts (Archivo, Public Sans, SIL Open Font License 1.1), Lucide icons (ISC), the Unslop design review method (CC BY 4.0) and every dependency are listed in `THIRD_PARTY_NOTICES.md`.

Built by Harsh Kashyap.

An independent study of "A Data Aggregation Visualization System supported by Processing-in-Memory" (arXiv 2503.08463v1); not affiliated with or endorsed by its authors.
