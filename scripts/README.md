# scripts

Each run script reads the pinned input in `environment/inputs.json`, checks its sha256 and refuses an existing output directory.

- `preflight.py --out results/preflight/run-NNN`: row counts, nulls, value shares and whether file order tracks pickup time.
- `baseline_counts.py --out results/baseline/counts-NNN`: baseline checks B1, B2 and B4 by exact arithmetic from value counts. Takes about a second.
- `run_baseline.py --out results/baseline/run-NNN`: the same checks by sorting rows, plus B3 under seed 1 ties. Goes through the heavy queue.
- `run_dev_power.py --out results/dev/run-NNN`: the discriminating-power check in `results/dev/CHECK.md`. Goes through the heavy queue.
- `with_receipt.py RECEIPT --input PATH -- CMD`: runs one command and writes a gzip receipt with its return code, output, time, environment variable names and input hashes.
- `common.py`: shared helpers.

Sealed extension scripts (PROTOCOL.md). Each one calls `sealed.require_seal()` first and stops if `results/freeze.json` is missing or any sealed file changed.

- `fetch_eval.py`: downloads April, July and October 2019 into `cache/tlc/` and writes their sha256 once to `results/extension/inputs-eval.json`. Needs the network, so it runs outside the sandbox. A month that fails three tries, will not open as parquet or lacks a study column is pinned as failed, and the runners refuse it.
- `run_extension.py --month 2019-04 --out results/extension/run-NNN/2019-04`: the 42 arms of one evaluation month. Checks the month against its pin. Goes through the heavy queue.
- `analyze_extension.py --run results/extension/run-NNN`: the analysis plan over the three months, written once to `analysis.json`.
- `sealed.py`: the seal check (through `prt.integrity.check_seal` in `toolkit/`) and the pinned evaluation inputs.

Not sealed, written after the extension ran:

- `diag_file_vs_pickup.py results/extension/run-NNN OUT.json`: an authored diagnostic outside PROTOCOL.md. For each month it counts the images whose score differs between the file and pickup arms and reports the largest group score gap, from the saved outputs only. Takes about a second.
- `diag_top30_membership.py results/extension/run-NNN OUT.json`: an authored diagnostic outside PROTOCOL.md. From each month's `month.json` it counts how many top 30 groups differ between six arms, lists the groups that enter and leave the top 30 between the file arm and shared1, and gives the score and rank of two example groups under each tie order. Standard library only; run it from the package folder so the report stores relative paths. Takes about a second.

The exact queued commands, with network denied and an empty environment, are in `environment/README.md`.
