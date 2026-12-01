"""Recompute image scores from the raw TLC parquet, written from the paper and PROTOCOL.md only.

Paper (arXiv 2503.08463v1): Section 3.1 bins by sort position, so with B bins each bin holds
ceil(n / B) consecutive sorted rows. Section 5 colours a cell red by min(1, v/S - 1) when its
count v exceeds S, the image total divided by B^2. Section 6 scores an image by its mean red value.
PROTOCOL.md fixes B = 128, 3-dimensional count aggregates, z split into 4 partitions of 32 bins,
the 16 columns, the null-row rule and the tie orders of the file, pickup and numpy-default arms.

The seeded arms are not fully specified by the protocol text (it names the generator and seeds,
not how a permutation orders the ties), so two readings are tried on a sample and reported as
matched or not. Nothing here imports the package's producer code.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from itertools import combinations

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

B = 128
PARTS = 4
COLUMNS = [
    "tpep_pickup_datetime", "tpep_dropoff_datetime", "passenger_count", "trip_distance", "RatecodeID",
    "store_and_fwd_flag", "PULocationID", "DOLocationID", "payment_type", "fare_amount", "extra",
    "mta_tax", "tip_amount", "tolls_amount", "improvement_surcharge", "total_amount",
]
PICKUP = 0
SAMPLE_EVERY = 14


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    table = pq.read_table(path, columns=COLUMNS)
    keep = None
    for name in COLUMNS:
        valid = pc.is_valid(table[name])
        keep = valid if keep is None else pc.and_(keep, valid)
    kept = table.filter(keep)
    cols, nan_counts = [], {}
    for name in COLUMNS:
        col = kept[name].combine_chunks()
        if pa.types.is_timestamp(col.type):
            arr = col.cast(pa.int64()).to_numpy()
        elif name == "store_and_fwd_flag":
            arr = pc.equal(col, "Y").to_numpy(zero_copy_only=False).astype(np.int64)
        else:
            arr = col.to_numpy()
        if arr.dtype.kind == "f":
            nan_counts[name] = int(np.isnan(arr).sum())
        cols.append(arr)
    return table.num_rows, cols, nan_counts


def bins_from_order(order):
    n = order.size
    width = -(-n // B)
    out = np.empty(n, dtype=np.uint8)
    out[order] = (np.arange(n) // width).astype(np.uint8)
    return out


def image_scores(bins, agg):
    a, b, c = agg
    idx = (bins[a].astype(np.int32) * B + bins[b].astype(np.int32)) * B + bins[c].astype(np.int32)
    cube = np.bincount(idx, minlength=B ** 3).reshape(B, B, B).astype(np.float64)
    out = {}
    for axis, z in enumerate(agg):
        for part in range(PARTS):
            sub = np.take(cube, np.arange(part * B // PARTS, (part + 1) * B // PARTS), axis=axis).sum(axis=axis)
            expected = sub.sum() / B ** 2
            red = np.clip(sub / expected - 1.0, 0.0, 1.0)
            out[f"{a},{b},{c}|{z}|{part}"] = float(red.mean())
    return out


def arm_scores(bins, aggs):
    scores = {}
    for agg in aggs:
        scores.update(image_scores(bins, agg))
    return scores


def ties_by_position_in(perm, col):
    return perm[np.argsort(col[perm], kind="stable")]


def ties_by_key(key, col):
    return np.lexsort((key, col))


def seeded_arms(cols, n, sample, arms):
    perm = np.random.default_rng([1, 1000]).permutation(n)
    for reading, orderer in (("position_in_permutation", ties_by_position_in), ("permutation_as_key", ties_by_key)):
        shared = [bins_from_order(orderer(perm, col)) for col in cols]
        arms[f"shared1|{reading}"] = {"aggregates": "sample", "scores": arm_scores(shared, sample)}
        del shared
        seed_bins = [bins_from_order(orderer(np.random.default_rng([1, c]).permutation(n), col))
                     for c, col in enumerate(cols)]
        arms[f"seed1|{reading}"] = {"aggregates": "sample", "scores": arm_scores(seed_bins, sample)}
        null_bins = [np.random.default_rng(100 + c).permutation(seed_bins[c]) for c in range(len(cols))]
        arms[f"null|{reading}"] = {"aggregates": "sample", "scores": arm_scores(null_bins, sample)}
        del seed_bins, null_bins


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--month", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeded", action="store_true", help="also try two readings of the seeded tie orders")
    args = ap.parse_args()
    t0 = time.time()
    out = open(args.out, "x")

    rows_in_file, cols, nan_counts = load(args.parquet)
    n = cols[0].size
    shares = []
    for col in cols:
        _, counts = np.unique(col, return_counts=True)
        shares.append(float(counts.max() / n))
    heavy = [i for i, s in enumerate(shares) if s >= 0.5]

    aggs = list(combinations(range(len(COLUMNS)), 3))
    sample = aggs[::SAMPLE_EVERY]
    arms = {}

    file_bins = [bins_from_order(np.argsort(col, kind="stable")) for col in cols]
    arms["file"] = {"aggregates": "all", "scores": arm_scores(file_bins, aggs)}
    del file_bins

    p_order = np.argsort(cols[PICKUP], kind="stable")
    pickup_bins = [bins_from_order(ties_by_position_in(p_order, col)) for col in cols]
    arms["pickup"] = {"aggregates": "sample", "scores": arm_scores(pickup_bins, sample)}
    del pickup_bins

    default_bins = [bins_from_order(np.argsort(col)) for col in cols]
    arms["numpy_default"] = {"aggregates": "sample", "scores": arm_scores(default_bins, sample)}
    del default_bins

    if args.seeded:
        seeded_arms(cols, n, sample, arms)

    record = {
        "label": "separately implemented local validation",
        "month": args.month,
        "parquet": os.path.basename(args.parquet),
        "sha256": sha256(args.parquet),
        "rows_in_file": int(rows_in_file),
        "rows_kept": int(n),
        "nan_counts": nan_counts,
        "top_value_share": dict(zip(COLUMNS, shares)),
        "heavy_tie_dimensions": heavy,
        "sample": [list(a) for a in sample],
        "arms": arms,
        "seconds": round(time.time() - t0, 1),
    }
    json.dump(record, out)
    out.close()
    print(f"{args.month}: {n} rows kept, heavy {heavy}, {time.time() - t0:.1f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
