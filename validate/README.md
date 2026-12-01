# validate/

Separately implemented local validation of the extension run (stage 10). It was written from `PROTOCOL.md`, the paper's Sections 3.1, 5 and 6 and the raw files in `results/extension/run-001/`. It imports nothing from `src/tiebin` or `scripts/`; `prt gate validation` checks that.

- `recompute_images.py` rebuilds image scores from a pinned parquet file: rows with a null in any of the 16 columns dropped, bins by sort position (`ceil(n / 128)` rows per bin), the red rule `min(1, v/S - 1)` with S the image total over 128^2 cells, the image score as the mean red value. It scores every file-arm image (all 560 aggregates, 6,720 images) and a sample of 40 aggregates (480 images) for the pickup and numpy-default arms. With `--seeded` it also tries two readings of the seeded tie orders, because the protocol names the generators but not how a permutation orders ties. It writes `results/validation/recomputed-<month>.json` and refuses to overwrite.
- `validate_extension.py` reads the image files, `month.json`, the progress logs, the receipts, the input pins, the seal record, `analysis.json` and the recomputed images. It checks hashes, the cohort split and the file structure, recomputes group scores, top 30 sets, D_file, the rank test p, the margin m, every verdict, the secondary measures and the run-002 development check, then plants nine corruptions in memory copies and requires each one to fail a check that passes on the real files. It writes `results/extension-validation.json` and refuses to overwrite.

Run from the package root. The recomputation reads 6.3 to 7.5 million rows per month, so it goes through the heavy queue:

```
cd ../../toolkit && python3 -m prt heavy -- /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/env -i HOME=/tmp PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 <pkg>/environment/.venv/bin/python <pkg>/validate/recompute_images.py --seeded --month 2019-04 --parquet <root>/cache/tlc/yellow_tripdata_2019-04.parquet --out <pkg>/results/validation/recomputed-2019-04.json
```

Repeat without `--seeded` for 2019-07 and 2019-10, then:

```
environment/.venv/bin/python -B validate/validate_extension.py --out results/extension-validation.json
cd ../../toolkit && python3 -m prt gate validation <pkg> --producer tiebin common sealed run_extension analyze_extension fetch_eval diag_file_vs_pickup
```

Without `--out` the validator prints its checks and writes nothing.
