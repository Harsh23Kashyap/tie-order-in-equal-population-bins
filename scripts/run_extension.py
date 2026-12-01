"""Sealed extension run for one evaluation month: file, numpy default and pickup-time ties, two families of 19 random
seeds (one order shared by every column, and one stream per column) and a null.

Refuses to start unless results/freeze.json matches, the month matches its pin and the output directory is new.
"""
import argparse
import json
import os

import numpy as np

from common import Progress, new_run_dir, write_json
from sealed import eval_input, require_seal
from tiebin import binning
from tiebin.analysis import tops_of
from tiebin.data import DIMENSIONS, PICKUP, load
from tiebin.images import B, score_all

MONTHS = ("2019-04", "2019-07", "2019-10")
SEED_ARMS = tuple(f"seed{s}" for s in range(1, 20))
SHARED_ARMS = tuple(f"shared{s}" for s in range(1, 20))
SHARED_STREAM = 1000
ARMS = ("file", "numpy_default", "pickup") + SHARED_ARMS + SEED_ARMS + ("null",)
HEAVY_SHARE = 0.5


def order_for(arm, cols, d):
    col = cols[d]
    if arm == "file":
        return binning.order_file(col)
    if arm == "numpy_default":
        return binning.order_numpy_default(col)
    if arm == "pickup":
        return binning.order_by_key(col, cols[PICKUP])
    if arm.startswith("shared"):
        return binning.order_random(col, int(arm[len("shared"):]), SHARED_STREAM)
    return binning.order_random(col, int(arm[len("seed"):]), d)


def bins_for(arm, cols):
    return [binning.bins_from_ranks(binning.ranks_from_order(order_for(arm, cols, d)), B) for d in range(len(cols))]


def heavy_tie_dims(cols):
    out = []
    for d, col in enumerate(cols):
        _, counts = np.unique(col, return_counts=True)
        if counts.max() / len(col) >= HEAVY_SHARE:
            out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--month", required=True, choices=MONTHS)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    require_seal()
    path, spec = eval_input(args.month)
    out = new_run_dir(args.out)
    progress = Progress(os.path.join(out, "progress.jsonl"))
    cols, info = load(path)
    heavy = heavy_tie_dims(cols)
    progress.log(step="loaded", month=args.month, rows=info["rows_kept"], heavy=[DIMENSIONS[d] for d in heavy])

    scores = {}
    seed1_bins = None
    for arm in ARMS:
        if arm == "null":
            bins = [b[np.random.default_rng(100 + d).permutation(len(b))] for d, b in enumerate(seed1_bins)]
        else:
            bins = bins_for(arm, cols)
        if arm == "seed1":
            seed1_bins = bins
        rows, group_scores, _ = score_all(bins)
        scores[arm] = group_scores
        with open(os.path.join(out, f"images-{arm}.json"), "x") as f:
            json.dump(rows, f)
        progress.log(step="scored", arm=arm, images=len(rows))

    keys = sorted(scores["seed1"])
    write_json(os.path.join(out, "month.json"), {
        "month": args.month, "input": {"sha256": spec["sha256"], "rows_in_file": info["rows_in_file"],
                                       "rows_kept": info["rows_kept"]},
        "dimensions": DIMENSIONS, "heavy_tie_dimensions": heavy, "arms": list(ARMS), "seed_arms": list(SEED_ARMS),
        "shared_arms": list(SHARED_ARMS),
        "group_keys": [list(k) for k in keys],
        "group_scores": {arm: [s[k] for k in keys] for arm, s in scores.items()},
        "top30": {arm: sorted(list(k) for k in t) for arm, t in tops_of(scores).items()},
    })
    progress.log(step="done")


if __name__ == "__main__":
    main()
