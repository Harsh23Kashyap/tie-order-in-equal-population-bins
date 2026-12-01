"""Authored diagnostic, outside PROTOCOL.md: how close the file arm's saved outputs are to the pickup arm's.

Reads one extension run directory and writes a JSON report in exclusive mode. Not part of the sealed analysis.
Usage, from the package folder: diag_file_vs_pickup.py results/extension/run-001 OUT.json
"""
import json
import os
import sys

import numpy as np

MONTHS = ("2019-04", "2019-07", "2019-10")


def month_report(month_dir):
    with open(os.path.join(month_dir, "month.json")) as f:
        m = json.load(f)
    g = {arm: np.array(v) for arm, v in m["group_scores"].items()}
    shared_mean = np.mean([g[a] for a in m["shared_arms"]], axis=0)
    images = {}
    for arm in ("file", "pickup"):
        with open(os.path.join(month_dir, f"images-{arm}.json")) as f:
            images[arm] = json.load(f)
    pairs = list(zip(images["file"], images["pickup"]))
    return {
        "images": len(pairs),
        "same_image_order": all((a["agg"], a["z"], a["partition"]) == (b["agg"], b["z"], b["partition"])
                                for a, b in pairs),
        "images_with_different_score": sum(a["score"] != b["score"] for a, b in pairs),
        "group_score_max_abs_diff_file_vs_pickup": float(np.abs(g["file"] - g["pickup"]).max()),
        "group_score_max_abs_diff_file_vs_shared_mean": float(np.abs(g["file"] - shared_mean).max()),
        "top30_identical": m["top30"]["file"] == m["top30"]["pickup"],
    }


def main(run_dir, out_path):
    report = {"label": "authored diagnostic, outside PROTOCOL.md", "run": run_dir,
              "months": {month: month_report(os.path.join(run_dir, month)) for month in MONTHS}}
    with open(out_path, "x") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
    print(json.dumps(report["months"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
