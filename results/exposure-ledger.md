# Exposure ledger

What any agent in this package saw of the data before the protocol seal. Anything changed after seeing evaluation outcomes would be labelled exploratory. Nothing of the evaluation cohort has been seen.

## Development slice: TLC yellow, January 2019

sha256 `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`.

| Date | Stage | What was looked at | Output |
|---|---|---|---|
| 30 Nov 2026 | 5, environment | HTTP headers of the file, then the parquet footer: column names, types, 7,696,617 rows, 1 row group | printed to the terminal, with types and row count copied into FEASIBILITY.md |
| 30 Nov 2026 | 5, preflight | per column: null count, number of distinct values, most common value and its share. Also the Spearman correlation of row position with pickup time, the share of adjacent rows in pickup order, and pickups outside January 2019 | `results/preflight/run-001/preflight.json` |
| 30 Nov 2026 | 6, baseline | value counts of the tip column, giving the shares and bin counts of $0 and rounded tips, and the row count for histogram against sort bins. The sorting baseline `run_baseline.py` did not run | `results/baseline/counts-001/` |
| 30 Nov 2026 | 7, discriminating power | group and image scores, and the top 30 groups, under random ties with seeds 1 and 2, under pickup-time ties and under a shuffled null. run-001 used one random permutation for every column. run-002, with one stream per column, did not run | `results/dev/run-001/` |
| 1 Dec 2026 | 8, discriminating power | run-002, with one random stream per column: the same group and image scores and top 30 groups, under seeds 1 and 2, pickup-time ties and the shuffled null | `results/dev/run-002/` |

Not looked at on this month: group or image scores under file-order ties or under numpy's default argsort order. Those two arms carry the hypothesis.

## Evaluation cohort

Fixed by rule in PROTOCOL.md on 1 Dec 2026: April, July and October 2019. None of the three is downloaded before the seal. The seal, `results/freeze.json`, was written at 01:30:01 IST on 1 Dec 2026, and at that time none of the three had been downloaded. No other TLC month, and no other trip file of any kind, has been downloaded, opened or summarised by this package.

After the seal (stage 9):

| Date | What was looked at | Output |
|---|---|---|
| 1 Dec 2026, 01:34:23 to 01:35:24 IST | `scripts/fetch_eval.py` downloaded the three months, hashed them and read each parquet schema (column names only) to check the 16 study columns. No row values were read | `results/extension/inputs-eval.json`, receipt `results/extension/receipts/fetch-eval.json.gz` |
| 1 Dec 2026, 01:36:25 to 02:41:39 IST | `scripts/run_extension.py`, once per month: all 42 arms scored. Until all three months had finished, the agent read only progress lines, receipts, row counts and the heavy-tie columns, and no score or top 30 list | `results/extension/run-001/<month>/` |
| 1 Dec 2026, 02:43:27 IST | `scripts/analyze_extension.py`, run once; then the file and pickup arms compared by `scripts/diag_file_vs_pickup.py`, an authored diagnostic outside the protocol | `results/extension/run-001/analysis.json`, `results/extension/diagnostics/file-vs-pickup.json` |

After the extension run (stages 10 and 11):

| Date | What was looked at | Output |
|---|---|---|
| 1 Dec 2026, 03:04:22 to 03:04:58 IST | the three evaluation files streamed from their pinned URLs into `shasum`, nothing stored | `results/rerun/logs/source-rehash.log` |
| 1 Dec 2026, 03:10:19 to 03:15:21 IST | `validate/recompute_images.py` read the 16 study columns of each evaluation month and rebuilt image scores (all 6,720 file-arm images per month, a 480-image sample of the pickup and numpy-default arms, and in April the same sample for shared1, seed1 and null) | `results/validation/recomputed-<month>.json` |
| 1 Dec 2026, 03:19:59 IST | `validate/validate_extension.py` read every first-run output, `analysis.json`, the diagnostic, the run-002 files, and per-column top value shares of the January 2019 file. No file-order or numpy-default scores were computed on January | `results/extension-validation.json` |
| 1 Dec 2026, 03:10:45 to 03:54:31 IST | clean rerun: `scripts/run_extension.py` once per month and `scripts/analyze_extension.py` once, sealed code, fresh venv | `results/rerun/run-001/`, `results/rerun.json` |

After validation and the rerun (stages 12 and 13):

| Date | What was looked at | Output |
|---|---|---|
| 1 Dec 2026, writer stage | `analysis.json`, the validation record, `rerun.json`, both diagnostics and the three `month.json` files, read to write the findings. `scripts/diag_top30_membership.py`, an authored diagnostic outside the protocol, listed which groups enter and leave the top 30 and the ranks of two example groups. Its first output stored absolute local paths and is kept in `private/first-attempts/`; it was run again from the package folder with the same numbers. Nothing sealed was changed and no arm was scored again | `results/extension/diagnostics/top30-membership.json`, receipt `results/extension/receipts/diag-top30-membership.json.gz` |
