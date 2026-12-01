# Environment

Python 3.14 with three pinned packages, installed from wheels only. No Node, no compiled code of our own, no release binaries.

## Files

- `pyproject.toml`: numpy 2.3.5, pyarrow 22.0.0 and pytest 9.0.1, pinned exactly.
- `uv.lock`: the resolved lockfile (9 packages, with sha256 for every wheel). sha256 of the file on 30 Nov 2026: `2a01816c4d4eca0f75a0d9f20023aff1e02a41d6625749a9f0a50573c70cc8f8`.
- `inputs.json`: the one data input, its URL, byte count and sha256. Every run script refuses to start if the hash differs.

## Setup on a fresh machine

Needs uv (tested with 0.11.31) and a CPython 3.14 interpreter.

```
cd environment
uv sync --frozen --no-build
.venv/bin/python -c "import numpy, pyarrow; print(numpy.__version__, pyarrow.__version__)"
```

`--frozen` installs exactly what `uv.lock` lists, and `--no-build` refuses any package without a wheel, so no install script runs. On this laptop the shared uv cache was used through `UV_CACHE_DIR=<root>/cache/uv`; any cache works.

Fetch the data input into the shared cache (about 110 MB) and check it:

```
mkdir -p ../../../cache/tlc
curl -sS -o ../../../cache/tlc/yellow_tripdata_2019-01.parquet https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet
shasum -a 256 ../../../cache/tlc/yellow_tripdata_2019-01.parquet
```

The hash must be `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d`. The TLC states no license for the trip files, so the file is never copied into this package or published.

## Running

From the package root:

```
environment/.venv/bin/python -m pytest -q tests
```

Runs read the input, then work offline. On macOS they were started with the network denied and an empty environment, through the toolkit's heavy-job queue:

```
sandbox-exec -p '(version 1)(allow default)(deny network*)' env -i HOME=/tmp PATH=/usr/bin:/bin \
  environment/.venv/bin/python scripts/with_receipt.py results/baseline/receipts/run-001.json.gz \
  --input <cache>/tlc/yellow_tripdata_2019-01.parquet -- \
  environment/.venv/bin/python scripts/run_baseline.py --out results/baseline/run-001
```

`sandbox-exec` is macOS only. Elsewhere, run the same command without it after the input is in place. Every run script refuses an existing output directory, so a new run needs a new `run-NNN` name.
