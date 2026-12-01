# Protocol: tie order inside split values

Written 1 Dec 2026, before any evaluation month was downloaded or opened.

## Status at registration

UNRUN. Label: locally frozen, not pre-registered. The seal is `results/freeze.json`, which holds the sha256 of this file, the runners, the analysis code, the tests and the lockfile. This file cannot hold its own hash, so the seal record is the reference.

Pre-seal condition from `results/dev/CHECK.md`: the corrected development check run-002 must meet P1, P2 and P3 before the seal. run-001 checked the shared-order comparison that the primary endpoint uses, and run-002 checks the independent-stream family used by the secondary measures. Both met all three (actual local execution, development month only). run-002 ran on 1 Dec 2026, exit 0, 120.9 s in its receipt: 119 of 120 seed 1 groups scored above the highest null group score (2.067), seeds 1 and 2 differed by 0 of the top 30 groups (largest group score change 0.0099), and pickup-time ties moved 91 of the 92 heavy-tie groups by more than 3 times that. The five lowest groups of run-001, all pairs of heavy-tie columns at 0.73 to 0.93, scored 2.08 to 2.67 in run-002, against null group scores of 2.053 to 2.067, as `CHECK.md` predicted for the fix. The one group still below the null maximum is pickup with dropoff time (0.93 in both runs), which has no heavy-tie column.

## Question

When DIVAN (arXiv 2503.08463v1) spreads one frequent value over several equal-population bins, does the order of the tied rows change which groups its Section 7.8 recommendation ranks first?

What this study is: an independent reimplementation of the binning, the Section 5 pixel rule and the Section 6 scores (mode R2), at the scale of one TLC month per run on 16 dimensions we chose (mode R4). What it is not: a test of processing-in-memory hardware or speed, or a claim about which tie order the paper used. The paper does not say.

## Hypothesis

If tie order is how structure enters the tie blocks, file-order ties (a stable sort, which keeps file order inside a tie) change the top 30 groups by more than seeded random tie orders change them. If tie order is not the mechanism, or the file order carries no structure, file order ties with random order inside the seed-to-seed margin. The file arm uses one order, file position, for the ties of every column, and any order shared by all columns lines up tie blocks across heavy-tie columns whether or not it carries structure (`results/dev/CHECK.md`, run-001). So the test compares file order with random orders that are also shared by every column. Pickup-time ties separate "the leak is time" from "the leak is some other file structure", because on the development month row position and pickup time have a Spearman correlation of 0.99997.

## Data

- Development slice, used before the seal: TLC yellow trips, January 2019, sha256 `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`, 7,667,945 of 7,696,617 rows kept. It served the preflight, the baseline (`BASELINE_FIDELITY.md`) and the discriminating-power check (`results/dev/`). Everything seen is listed in `results/exposure-ledger.md`.
- Evaluation cohort: the rule in the next section.
- The 16 dimensions, as in `src/tiebin/data.py`: pickup and dropoff time, passenger count, trip distance, rate code, store-and-forward flag, pickup and dropoff zone, payment type, fare, extra, MTA tax, tip, tolls, improvement surcharge and total amount.
- Inclusion: rows with a value in all 16 columns. Rows with a null in any of them are dropped, as on the development month. Pickups dated outside the month are kept. The store-and-forward flag is 1 for "Y" and 0 otherwise, and timestamps are int64.
- Terms: the trip files state no license, so only derived aggregates, scores and verdicts may go public. No trip rows are published.
- Leakage boundary: the months, seeds, thresholds, margin rule and code are fixed by the seal before any evaluation month is downloaded. The file-order and numpy-default arms were never scored on the development month.

## Evaluation cohort

Rule, fixed now: the TLC yellow trip parquet files for April, July and October 2019, the first month of each later quarter of the development year. They share the 2019 schema and fare rules and come before the 2020 fall in trips.

- `scripts/fetch_eval.py` downloads them only after the seal, from the same CloudFront path as the development file, into `cache/tlc/`, and writes their sha256 once to `results/extension/inputs-eval.json`. Every run checks its month against that file.
- No substitution: a month that still fails to download after three tries 30 s apart, will not open as parquet or lacks a study column is written to the pin file as failed, the runners refuse it, and it counts as inconclusive. No other month takes its place.
- The development slice stays January 2019 and is not part of the evaluation.

## Methods

Each month is one call of `scripts/run_extension.py`, run through `prt heavy`, inside `sandbox-exec` with network denied and `env -i`, wrapped by `scripts/with_receipt.py` for one receipt per month.

For each arm: order every column, turn the order into ranks, bin with the Section 3.1 rule (sort position divided by ceil(n / 128)), then score all 560 three-dimensional count aggregates, 12 images each (6,720 images), into 120 groups of 56 images keyed on the unordered (x, y) pair. The top 30 groups are ranked by group score, with the group key breaking ties.

Arms, 42 per month:

- `file`: `np.argsort(kind="stable")`, so ties keep file order. Carries the hypothesis.
- `numpy_default`: `np.argsort` with its default kind, the likeliest default in a plain numpy reimplementation.
- `pickup`: ties ordered by pickup time, then by file position.
- `shared1` to `shared19`: ties in a random order from `default_rng([seed, 1000])`, one permutation shared by every column, as the file order is.
- `seed1` to `seed19`: ties in a random order from `default_rng([seed, column])`, one stream per column.
- `null`: the `seed1` bins with each dimension's bin array shuffled on its own by `default_rng(100 + column)`, which removes every dependence between dimensions.

Fixed parameters: 128 bins, 4 z partitions of 32 bins, top 30 groups, heavy-tie share 0.5 (one value on at least half the rows), 19 seeds in each random family, the Section 5 red-pixel rule and the image score as the mean red value.

## Control

The strongest equally informed control is a seeded random tie order shared by every column (`shared1` to `shared19`). It sees the same values, the same bin populations and the same compute, and like the file arm it uses one order for all columns, so it differs from the file arm only in whether that order is the file's or random. The development month shows why the control must share its order: seed 1 with one permutation for every column (run-001) and seed 1 with one stream per column (run-002) differ in 17 of the top 30 groups, while the two seeds inside each run differ in 0. Under the null that file order carries no structure, the file arm is exchangeable with these 19 arms. The independent-stream seeds (`seed1` to `seed19`) are the neutral reference for the total effect of file-order ties, reported as a secondary measure, because against them the file arm also differs by the shared-order alignment. Two more arms bracket the scores: pickup-time ties, a positive control with known structure, and the shuffled null, which gives the score floor when dimensions are independent.

## Primary endpoint

D_file: in each month, the median over the 19 shared-order seeds of the number of groups in the file arm's top 30 that are missing from that seed's top 30.

Numerical target: in each of the three months, D_file of at least 3 and above every seed-pair difference, with the rank test at its floor, p = 0.05. How large D_file will be is not known. On the development month, run-001's random arms used one permutation for every column, the shared design used here with other seed streams. There, pickup-time ties changed 11 of the top 30 against each of the two seeds, and the two seeds differed by 0. With one stream per column (run-002), pickup-time ties changed 16 of the top 30 against each seed, and the two seeds again differed by 0. The file arm was not scored.

## Analysis plan

Code: `src/tiebin/analysis.py`, called by `scripts/analyze_extension.py`.

- Independent unit: the tie-order realisation. The file arm is one realisation and the 19 shared-order seeds are independent draws under the null that file order is exchangeable with a random shared order. Every statistic below uses that family unless it says otherwise. Groups and images are not independent units: each dimension appears in 15 of the 120 groups and each group pools 56 images from 14 aggregates.
- Clustering: groups cluster by shared dimension, images by aggregate, and months are separate clusters. Each month is analysed on its own. Months are combined only by the all-three rule below, never pooled.
- Method: an exact Monte Carlo rank test. For each of the 20 arms (file plus 19 seeds), take the mean over the other 19 arms of the number of its top 30 groups missing from theirs. p is the share of the 20 arms whose mean is at least the file arm's, one-sided. Under the null, p is at most k/20 with probability at most k/20 for every k, with ties counted against the file arm.
- Minimum detectable effect and sample size: 3 of the top 30 groups, the smallest change above P2's bound of 2 for two seeds. A rank test with K seeds can reach p = 1/(K + 1), so 0.05 needs K = 19 seeds per month, which is what we run. At that size the test has full power whenever the precision floor holds: if every seed pair differs by at most 2 and the file arm differs from every seed by at least 3, the file arm's mean distance is strictly the largest of the 20, so p = 1/20. Requiring all three months keeps the false-positive rate at or below 0.05 whatever the dependence between months, and at 0.05^3 if months are independent.
- Discordant-pair floor: a discordant group is in the top 30 under one arm and not the other. The sets have equal size, so D groups entering means 2D discordant groups. Below 6 discordant groups (D_file under 3), a month cannot show an effect.
- Equivalence margin for a tie: m = 3 times the largest per-group standard deviation of the 19 seed group scores in that month (ddof 1). The top-30 part of a tie is D_file at or below the largest difference among the 171 seed pairs. For scale, on the development month the largest group score change between two seeds was 0.0093 for shared orders (run-001) and 0.0099 for independent streams (run-002). Two seeds give a standard deviation of that change divided by the square root of 2, so m would be about 0.02 there, while pickup-time ties moved single groups by up to 11.8 (run-001) and 15.7 (run-002).
- Precision floor for a tie: if any two seeds differ by more than 2 of the top 30 groups in a month, that month cannot show a tie, because seeds disagree too much for "no difference" to mean anything. Noisy seeds do not block an effect, since an effect must exceed every seed pair.
- Verdict per month: effect if p is at most 0.05 and D_file is at least 3 and larger than every seed-pair difference. Tie if the precision floor holds, D_file is at most the largest seed-pair difference, all 120 file-arm group scores lie within m of the seed mean, and p is above 0.05. Anything else is inconclusive.
- Overall: supported if all three months show an effect, a tie if all three tie, otherwise inconclusive, with each month's verdict reported. A missing month makes the overall verdict inconclusive. An inconclusive result is never reported as support.
- Seeds: 1 to 19 in both random families, with stream 1000 for the shared family and stream = column index for the independent family. The null uses 100 + column index. There is no other randomness.

## Secondary measures

Descriptive only. Each comparison below reports the same statistics as the primary endpoint (median top-30 difference, rank-test p, margin count and verdict), with p unadjusted. No claim of an effect rests on them, so there is no multiplicity adjustment.

- Total effect: the file arm against the independent seeds.
- Alignment alone: `shared1` against the independent seeds.
- `numpy_default` against the independent seeds, since its tie order differs by column.
- `pickup` against the shared seeds, since pickup time is one order for all columns.
- Time reading: the number of file-arm top 30 groups missing from the pickup arm's top 30, against the largest shared-seed pair difference. At or below it, file order acts like time order. Above it, file order carries some other structure.
- Heavy-tie groups beyond the margin: how many lie above and how many below the seed mean. A direction is stated only when at least 10 groups lie beyond the margin.
- The P1 analogue on each month: how many `seed1` groups score above the null's highest group score.

Dropped before the seal and not measured: the tie-block image match (the third bullet of the hypothesis in `IDEAS.md`) and the rank-space concentration measure against the 1/2^13 limit. Neither has code.

## Costs

Estimates, not measurements. run-001 and run-002 took 119.5 s and 120.9 s for 4 arms each on the development month, about 30 s per arm. 42 arms per month is about 21 minutes, about 63 minutes of one core for three months. Downloads: three files near the January size of 110,439,634 bytes each, about 330 MB in `cache/tlc/`. Outputs: about 0.62 MB per arm's image file (the run-001 sizes), about 80 MB in total. Memory: estimated under 4 GB. The package cap is 4 hours of CPU for the primary run.

## Rerun tolerance

The computation is deterministic: seeded generators, sealed code and `environment/uv.lock`. The clean rerun (a fresh venv from the lockfile, caches disabled, a new run directory) must give identical input hashes, identical top 30 sets for every arm, identical verdicts, and group and image scores within 1e-12 absolute. Progress timings and receipt seconds are excluded. If the rerun's numpy build differs from the lock, the rerun does not count as a match and the difference is reported.

## Failure handling

- The runners refuse to start, before writing anything, when `results/freeze.json` is missing or any sealed file changed, when a month's pin is missing, marked failed or its sha256 differs, or when the output directory or file exists.
- A crash keeps its directory, `progress.jsonl` and receipt. That month is run again into a new run directory. If code must change, `AMENDMENT-1.md` comes first with a new seal record, and results from changed code carry the amendment label.
- `fetch_eval.py` writes a month that failed three downloads, will not open or lacks a study column to the pin file as failed. No month substitutes, and the month counts as inconclusive.
- Stopping rule: no early stopping. All 42 arms in all three months finish before `analyze_extension.py` runs, and it runs once. Nothing is run again after results are seen, except the declared clean rerun.
- Heavy runs wait for the `prt heavy` lock. Nothing in this protocol runs outside it except the download and the analysis, which take seconds.

## Validation scope

A different agent writes `validate/` from the raw `images-*.json` files, this protocol and the paper's Section 5 and 6 definitions, blind to the claimed gains. It recomputes group scores from the image rows, then the top 30 sets, D_file, p, m and every verdict. It imports no producer code, which `python3 -m prt gate validation <pkg> --producer tiebin common sealed run_extension analyze_extension` checks. It must reject planted corruptions: two group scores swapped, one group dropped, the file arm relabelled as a seed, and a top-30 list in the wrong order.

Publication boundary: derived scores, counts and verdicts only, after the package reaches the externally shareable state. Application boundary: the website replays saved, validated outputs. Anything it computes in the browser is labelled live and stays out of the study totals.

## Unrun

The pre-seal development check run-002 ran on 1 Dec 2026 and met P1, P2 and P3 (Status at registration). Everything else in this protocol is unrun. Commands, from `toolkit/`, with `<pkg>` the package folder and `<root>` the professor-research folder:

1. Download and pin, outside the sandbox: `<pkg>/environment/.venv/bin/python <pkg>/scripts/fetch_eval.py`
2. One month (repeat for 2019-07 and 2019-10): `python3 -m prt heavy -- /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/env -i HOME=/tmp PATH=/usr/bin:/bin <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/extension/receipts/run-001-2019-04.json.gz --input <root>/cache/tlc/yellow_tripdata_2019-04.parquet -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py --month 2019-04 --out <pkg>/results/extension/run-001/2019-04`
3. Analysis, once all three months finish: `<pkg>/environment/.venv/bin/python <pkg>/scripts/analyze_extension.py --run <pkg>/results/extension/run-001`
4. Separate validation (stage 10) and the clean rerun (stage 11), not written yet.
5. From earlier stages: the sort-based baseline cross-check `scripts/run_baseline.py`, command in `BASELINE_FIDELITY.md` under Verdict.
