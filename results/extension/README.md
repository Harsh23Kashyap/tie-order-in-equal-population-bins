# Extension run files

The sealed run of `PROTOCOL.md` on the evaluation cohort (stage 9). These are first outputs: nothing here is edited or overwritten, and a correction goes into a new run directory after an `AMENDMENT-<n>.md`.

- `inputs-eval.json`: the write-once pin file from `scripts/fetch_eval.py`, with the URL, size, sha256 and Last-Modified header of April, July and October 2019.
- `receipts/`: one gzip receipt per expensive call. `fetch-eval.json.gz` is the download, `run-001-<month>.json.gz` one month's run, `analysis-run-001.json.gz` the analysis and `diag-top30-membership.json.gz` the second diagnostic. Each holds the command, return code, seconds, stdout, stderr, the names of the environment variables and the sha256 of each input.
- `logs/queue-run-001-<month>.log`: when the month was queued for `prt heavy`, and its exit code and end time.
- `run-001/<month>/`: what `scripts/run_extension.py` wrote for one month.
  - `progress.jsonl`: a line when the month loaded, one per scored arm and one at the end. `t` is seconds since the start.
  - `images-<arm>.json`: the 6,720 image rows of one arm. A row has `agg` (the three dimension indices of the aggregate), `z` (the dimension cut into partitions), `partition` (0 to 3), `x` and `y` (the two dimensions the image shows) and `score` (the image's mean red value). Indices refer to `dimensions` in `month.json`.
  - `month.json`: the input sha256 and row counts, the heavy-tie dimension indices, the arm lists, the 120 group keys, every arm's group scores in group-key order and every arm's top 30 groups.
- `run-001/analysis.json`: what `scripts/analyze_extension.py` wrote, once, after all three months finished.
- `diagnostics/file-vs-pickup.json`: an authored diagnostic outside the protocol, from `scripts/diag_file_vs_pickup.py`. It compares the file and pickup arms image by image and group by group.
- `diagnostics/top30-membership.json`: an authored diagnostic outside the protocol, from `scripts/diag_top30_membership.py` (receipt `receipts/diag-top30-membership.json.gz`). For each month: top 30 differences between six arms, the groups that enter and leave the top 30 between the file arm and shared1, and the score and rank of two example groups under every tie order.
