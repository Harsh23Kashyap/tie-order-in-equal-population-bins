"""Preflight on the development month: row counts, nulls, value shares and whether file order tracks pickup time."""
import argparse
import os

import numpy as np

from common import Progress, new_run_dir, pinned_input, write_json
from tiebin.data import DIMENSIONS, PICKUP, load


def top_share(col):
    values, counts = np.unique(col, return_counts=True)
    i = int(np.argmax(counts))
    return {"distinct": int(len(values)), "top_value": values[i].item(), "top_share": float(counts[i] / len(col))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = new_run_dir(ap.parse_args().out)
    progress = Progress(os.path.join(out, "progress.jsonl"))
    path, spec = pinned_input("yellow_2019_01")
    cols, info = load(path)
    progress.log(step="loaded", rows=info["rows_kept"])
    shares = {name: top_share(col) for name, col in zip(DIMENSIONS, cols)}
    pickup = cols[PICKUP]
    n = len(pickup)
    pickup_rank = np.empty(n)
    pickup_rank[np.argsort(pickup, kind="stable")] = np.arange(n)
    file_pos = np.arange(n, dtype=float)
    spearman = float(np.corrcoef(file_pos, pickup_rank)[0, 1])
    jan_start = np.datetime64("2019-01-01T00:00:00", "us").astype(np.int64)
    feb_start = np.datetime64("2019-02-01T00:00:00", "us").astype(np.int64)
    report = {
        "input": {"sha256": spec["sha256"], "bytes": spec["bytes"], "url": spec["url"]},
        "load": info,
        "value_shares": shares,
        "heavy_tie_dimensions": [d for d in DIMENSIONS if shares[d]["top_share"] >= 0.5],
        "file_order_vs_pickup": {
            "spearman_row_index_vs_pickup": spearman,
            "share_of_adjacent_rows_in_pickup_order": float(np.mean(pickup[1:] >= pickup[:-1])),
            "pickups_outside_january_2019": int(np.sum((pickup < jan_start) | (pickup >= feb_start))),
        },
    }
    write_json(os.path.join(out, "preflight.json"), report)
    progress.log(step="done")
    print(f"rows {info['rows_kept']} of {info['rows_in_file']}; spearman {spearman:.4f}; heavy {report['heavy_tie_dimensions']}")


if __name__ == "__main__":
    main()
