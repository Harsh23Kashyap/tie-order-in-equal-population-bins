"""Baseline checks B1 to B4 of BASELINE_FIDELITY.md on the development month."""
import argparse
import os

import numpy as np

from common import Progress, new_run_dir, pinned_input, write_json
from tiebin import binning
from tiebin.data import DIMENSIONS, TIP, load
from tiebin.images import B, score_all

ROUNDED_TIPS = [1.0, 2.0, 3.0, 4.0, 5.0, 10.0]


def value_bins(bins, col, value):
    in_value = col == value
    per_bin = np.bincount(bins, minlength=B)
    with_value = np.bincount(bins[in_value], minlength=B)
    frac = with_value / np.maximum(per_bin, 1)
    return {"share": float(in_value.mean()), "majority_bins": int(np.sum(frac > 0.5)),
            "full_bins": int(np.sum(frac == 1.0)), "bins_touched": int(np.sum(with_value > 0))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = new_run_dir(ap.parse_args().out)
    progress = Progress(os.path.join(out, "progress.jsonl"))
    path, spec = pinned_input("yellow_2019_01")
    cols, info = load(path)
    n = info["rows_kept"]
    progress.log(step="loaded", rows=n)

    file_ranks = [binning.ranks_from_order(binning.order_file(c)) for c in cols]
    file_bins = [binning.bins_from_ranks(r, B) for r in file_ranks]
    progress.log(step="file-order bins")

    tip, tip_bins = cols[TIP], file_bins[TIP]
    zero = value_bins(tip_bins, tip, 0.0)
    b1 = {"zero_tip": zero, "expected_bins": int(round(zero["share"] * B))}
    b1["mechanism_ok"] = abs(zero["majority_bins"] - b1["expected_bins"]) <= 1
    b1["data_ok"] = 31 <= zero["majority_bins"] <= 47
    b2 = {f"{v:g}": value_bins(tip_bins, tip, v) for v in ROUNDED_TIPS}
    b2_ok = all(b2[k]["majority_bins"] >= 1 for k in ("1", "3", "5"))

    b4 = {}
    for name, ranks, sort_bins in zip(DIMENSIONS, file_ranks, file_bins):
        hist = binning.histogram_bins(ranks, n, B)
        sort_pop = np.bincount(sort_bins, minlength=B)
        hist_pop = np.bincount(hist, minlength=B)
        b4[name] = {"rows_in_other_bin": float(np.mean(hist != sort_bins)),
                    "max_population_deviation": float(np.max(np.abs(hist_pop - sort_pop) / sort_pop))}
    b4_ok = all(v["rows_in_other_bin"] <= 0.001 and v["max_population_deviation"] <= 0.01 for v in b4.values())
    progress.log(step="histogram comparison")

    seed1_bins = [binning.bins_from_ranks(binning.ranks_from_order(binning.order_random(c, 1, d)), B) for d, c in enumerate(cols)]
    rows, group_scores, group_sizes = score_all(seed1_bins, progress=lambda agg: None)
    b3 = {"aggregates": len({tuple(r["agg"]) for r in rows}), "images": len(rows), "groups": len(group_scores),
          "images_per_group": sorted(set(group_sizes.values()))}
    b3_ok = b3 == {"aggregates": 560, "images": 6720, "groups": 120, "images_per_group": [56]}
    progress.log(step="seed-1 images scored", images=len(rows))

    result = {
        "input": {"sha256": spec["sha256"], "rows_in_file": info["rows_in_file"], "rows_kept": n},
        "bins": B, "tuples_per_bin": binning.tuples_per_bin(n, B),
        "B1": b1, "B2": {"values": b2, "ok": b2_ok}, "B3": dict(b3, ok=b3_ok), "B4": {"by_dimension": b4, "ok": b4_ok},
        "all_ok": bool(b1["mechanism_ok"] and b2_ok and b3_ok and b4_ok), "B1_data_within_band": bool(b1["data_ok"]),
        "numpy": np.__version__,
    }
    write_json(os.path.join(out, "baseline.json"), result)
    write_json(os.path.join(out, "seed1_group_scores.json"),
               {f"{DIMENSIONS[x]}|{DIMENSIONS[y]}": s for (x, y), s in sorted(group_scores.items())})
    progress.log(step="done")
    print(f"B1 zero share {zero['share']:.4f} majority bins {zero['majority_bins']} (mechanism ok {b1['mechanism_ok']}, band ok {b1['data_ok']})")
    print(f"B2 ok {b2_ok}; B3 {b3} ok {b3_ok}; B4 ok {b4_ok}; all_ok {result['all_ok']}")


if __name__ == "__main__":
    main()
