"""Discriminating-power check on the development month: two random seeds, pickup-time ties and an independence null.

The file-order and numpy-default arms are not scored here; they carry the hypothesis and wait for the sealed protocol.
"""
import argparse
import json
import os

import numpy as np

from common import Progress, new_run_dir, pinned_input, write_json
from tiebin import binning
from tiebin.data import DIMENSIONS, PICKUP, load
from tiebin.images import B, score_all, top_groups

TOP = 30


def heavy_tie_dims(cols):
    out = []
    for d, col in enumerate(cols):
        _, counts = np.unique(col, return_counts=True)
        if counts.max() / len(col) >= 0.5:
            out.append(d)
    return out


def bins_for(cols, arm):
    if arm == "seed1":
        orders = [binning.order_random(c, 1, d) for d, c in enumerate(cols)]
    elif arm == "seed2":
        orders = [binning.order_random(c, 2, d) for d, c in enumerate(cols)]
    elif arm == "pickup":
        orders = [binning.order_by_key(c, cols[PICKUP]) for c in cols]
    return [binning.bins_from_ranks(binning.ranks_from_order(o), B) for o in orders]


def label(key):
    return f"{DIMENSIONS[key[0]]}|{DIMENSIONS[key[1]]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = new_run_dir(ap.parse_args().out)
    progress = Progress(os.path.join(out, "progress.jsonl"))
    path, spec = pinned_input("yellow_2019_01")
    cols, info = load(path)
    heavy = heavy_tie_dims(cols)
    progress.log(step="loaded", rows=info["rows_kept"], heavy=[DIMENSIONS[d] for d in heavy])

    scores = {}
    seed1_bins = None
    for arm in ("seed1", "seed2", "pickup", "null"):
        if arm == "null":
            bins = [b[np.random.default_rng(100 + d).permutation(len(b))] for d, b in enumerate(seed1_bins)]
        else:
            bins = bins_for(cols, arm)
        if arm == "seed1":
            seed1_bins = bins
        rows, group_scores, _ = score_all(bins)
        scores[arm] = group_scores
        with open(os.path.join(out, f"images-{arm}.json"), "x") as f:
            json.dump(rows, f)
        progress.log(step="scored", arm=arm, images=len(rows))

    keys = sorted(scores["seed1"])
    top = {arm: set(top_groups(s, TOP)) for arm, s in scores.items()}
    delta = {pair: {k: scores[pair[0]][k] - scores[pair[1]][k] for k in keys}
             for pair in (("seed2", "seed1"), ("pickup", "seed1"), ("pickup", "seed2"))}
    seed_noise = max(abs(v) for v in delta[("seed2", "seed1")].values())
    heavy_keys = [k for k in keys if k[0] in heavy or k[1] in heavy]
    pickup_shift = {k: delta[("pickup", "seed1")][k] for k in heavy_keys}
    null_max = max(scores["null"].values())

    checks = {
        "P1_groups_above_null_max": sum(scores["seed1"][k] > null_max for k in keys),
        "P2_top30_seed1_vs_seed2_differ": len(top["seed1"] - top["seed2"]),
        "P3_heavy_groups_shifted_beyond_3x_seed_noise": sum(abs(v) > 3 * seed_noise for v in pickup_shift.values()),
        "P4_top30_pickup_vs_seed1_differ": len(top["pickup"] - top["seed1"]),
        "P4_top30_pickup_vs_seed2_differ": len(top["pickup"] - top["seed2"]),
    }
    verdict = {"P1": checks["P1_groups_above_null_max"] >= TOP, "P2": checks["P2_top30_seed1_vs_seed2_differ"] <= 2,
               "P3": checks["P3_heavy_groups_shifted_beyond_3x_seed_noise"] >= 1}
    summary = {
        "input": {"sha256": spec["sha256"], "rows_kept": info["rows_kept"]},
        "arms_scored": list(scores), "arms_not_scored": ["file", "numpy_default"],
        "heavy_tie_dimensions": [DIMENSIONS[d] for d in heavy], "groups": len(keys), "heavy_tie_groups": len(heavy_keys),
        "seed_noise_max_abs_group_delta": seed_noise, "null_max_group_score": null_max,
        "null_mean_image_score": float(np.mean(list(scores["null"].values())) / 56),
        "checks": checks, "criteria_met": verdict, "design_discriminates": all(verdict.values()),
        "top30": {arm: sorted(label(k) for k in t) for arm, t in top.items()},
        "group_scores": {arm: {label(k): s[k] for k in keys} for arm, s in scores.items()},
        "largest_pickup_shifts": sorted(((label(k), v) for k, v in pickup_shift.items()), key=lambda kv: -abs(kv[1]))[:15],
    }
    write_json(os.path.join(out, "power.json"), summary)
    progress.log(step="done")
    print(json.dumps({"checks": checks, "criteria_met": verdict, "seed_noise": seed_noise, "null_max": null_max}))


if __name__ == "__main__":
    main()
