# Feasibility: tie order in DIVAN's equal-population bins

Stage 5, 30 Nov 2026. Every command below ran on this laptop unless it is marked unrun.

## Machine and tools

| Item | Version | How it was checked |
|---|---|---|
| Machine | Apple M4 Pro, 48 GiB RAM, macOS 26.7.3 (build 25G342) | `sw_vers`, `sysctl` |
| Python | CPython 3.14.6 (Homebrew) | `uv lock` reported the interpreter |
| uv | 0.11.31 (Homebrew 2026-07-22) | `uv --version` |
| numpy | 2.3.5, wheel | import in the venv |
| pyarrow | 22.0.0, wheel | import in the venv |
| pytest | 9.0.1, wheel | import in the venv |
| sandbox-exec | macOS system binary | a curl call inside `(deny network*)` failed to resolve its host |

Node and npm are not used at this stage. The website stage adds its own `package-lock.json`.

## Install commands used

```
cd environment
UV_CACHE_DIR=<root>/cache/uv uv lock --python /opt/homebrew/bin/python3
UV_CACHE_DIR=<root>/cache/uv uv sync --frozen --no-build --python /opt/homebrew/bin/python3
```

`uv lock` resolved 9 packages and `uv sync` installed 7 (numpy, pyarrow, pytest and four pytest dependencies). The venv is 151 MB and sits in `environment/.venv`, which is not part of any release.

## Lockfiles

- `environment/uv.lock`, sha256 `2a01816c4d4eca0f75a0d9f20023aff1e02a41d6625749a9f0a50573c70cc8f8`, with a sha256 for every wheel.
- `environment/pyproject.toml`, sha256 `bf01f012605af3d20dcc7a4ac23511e69a7bd71d131c7d3c8819b9cb3c18334c`.

## Pinned inputs

| Input | Source | Bytes | sha256 |
|---|---|---|---|
| TLC yellow trips, January 2019 (development slice) | https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2019-01.parquet, Last-Modified 30 Jun 2022 03:16:20 GMT | 110,439,634 | `3ad95f39714bfc9864219e69e577f119925c6ba32d384ac68d40bdad1dc7726d` |
| DIVAN paper and LaTeX source | listed in SOURCES.md | | hashes in SOURCES.md |

The file holds 7,696,617 rows in one row group, per its parquet footer. It lives in `cache/tlc/` and is not copied into the package. No other month was downloaded or opened (`results/exposure-ledger.md`).

## Isolation (plan 10.7)

- Wheels only: `uv sync --no-build`. No sdist was built and no install hook ran.
- No `curl | sh`. The one download was a plain `curl -o` of the parquet file, then hashed.
- No model files, no pickles. The parquet file is read by pyarrow.
- Runs started with `sandbox-exec -p '(version 1)(allow default)(deny network*)'` and `env -i HOME=/tmp PATH=/usr/bin:/bin`, so they had no network and no credentials in the environment. Each receipt lists the environment variable names it saw.
- Outputs go only to a new `results/<stage>/run-NNN/` directory, and the scripts refuse an existing one.

## Compute and disk fit

- Memory: 16 columns of 7.7 million rows at 8 bytes is about 1 GB, plus one 128^3 count array (16 MiB) at a time. Well under the 16 GB cap.
- Work per tie-order arm: 16 sorts and 560 bincounts over 7.7 million rows. Each run's progress log and receipt record the time it took.
- Disk: about 151 MB of venv in the package, about 110 MB of data in the shared cache, and a few MB of results per run.

## Preflight

`scripts/preflight.py` ran through the heavy queue with the network denied: exit 0, 5.6 s in its receipt, output `results/preflight/run-001/preflight.json`.

- 7,667,945 of 7,696,617 rows kept. 28,672 rows have a null in passenger count, rate code and the store-and-forward flag.
- 8 of 16 dimensions have one value on at least half the rows: improvement surcharge (0.3 on 99.87%), store-and-forward flag (N on 99.51%), MTA tax (0.5 on 99.45%), rate code (1 on 96.90%), tolls ($0 on 94.88%), payment type (card on 71.55%), passenger count (1 on 71.16%) and extra ($0 on 54.77%). Tip is $0 on 31.43%.
- Row position and pickup time have a Spearman correlation of 0.99997, and 61.6% of adjacent rows are in pickup order. The file is in time order at bin scale and shuffled locally, so file-order ties can carry time into the tie blocks.
- 537 pickups fall outside January 2019. They stay in, as the paper bins every row.

## Unit tests

`environment/.venv/bin/python -m pytest -q tests` passed 8 of 8 on 30 Nov 2026 (first attempt: 7 of 8, because the failing test expected exact bin sizes from histogram binning, which only holds when each bucket covers one rank, so the test was corrected to bucket granularity, not the code).
