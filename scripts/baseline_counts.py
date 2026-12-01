"""B1, B2 and B4 of BASELINE_FIDELITY.md by exact arithmetic, without sorting the rows.

A value's bins depend only on its sorted positions, which follow from value counts, and full-table
histogram binning depends only on the row count. Light enough to run outside the heavy queue.
"""
import argparse
import math
import os

import numpy as np

from common import new_run_dir, pinned_input, write_json
from tiebin.binning import HISTO_SIZE, tuples_per_bin
from tiebin.data import TIP, load

B = 128
VALUES = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 10.0]


def value_bins(start, end, n, tpb):
    lo = np.arange(B) * tpb
    hi = np.minimum(lo + tpb, n)
    pop = np.maximum(hi - lo, 0)
    overlap = np.maximum(np.minimum(hi, end) - np.maximum(lo, start), 0)
    return {"share": (end - start) / n, "majority_bins": int(np.sum(overlap * 2 > pop)),
            "full_bins": int(np.sum((overlap == pop) & (pop > 0)))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = new_run_dir(ap.parse_args().out)
    path, spec = pinned_input("yellow_2019_01")
    cols, info = load(path)
    n = info["rows_kept"]
    tpb = tuples_per_bin(n, B)
    values, counts = np.unique(cols[TIP], return_counts=True)
    starts = np.concatenate([[0], np.cumsum(counts)[:-1]])
    tips = {}
    for v in VALUES:
        i = int(np.searchsorted(values, v))
        tips[f"{v:g}"] = value_bins(int(starts[i]), int(starts[i] + counts[i]), n, tpb)
    ranks = np.arange(n, dtype=np.int64)
    shift = max(math.ceil(math.log2(n)) - 20, 0)
    hist = np.bincount(ranks >> shift, minlength=HISTO_SIZE)
    bucket_bin = (np.cumsum(hist) - hist) // tpb
    hist_bins, sort_bins = bucket_bin[ranks >> shift], ranks // tpb
    sort_pop, hist_pop = np.bincount(sort_bins, minlength=B), np.bincount(hist_bins, minlength=B)
    zero = tips["0"]
    result = {
        "method": "exact arithmetic from value counts and the row count; no row sort",
        "input": {"sha256": spec["sha256"], "rows_kept": n}, "tuples_per_bin": tpb, "shift": shift,
        "negative_tip_rows": int(counts[values < 0].sum()),
        "B1": {"zero_tip": zero, "expected_bins": round(zero["share"] * B),
               "mechanism_ok": abs(zero["majority_bins"] - round(zero["share"] * B)) <= 1,
               "data_ok": 31 <= zero["majority_bins"] <= 47},
        "B2": {"values": tips, "ok": all(tips[k]["majority_bins"] >= 1 for k in ("1", "3", "5"))},
        "B4_any_dimension": {"rows_in_other_bin": float(np.mean(hist_bins != sort_bins)),
                             "max_population_deviation": float(np.max(np.abs(hist_pop - sort_pop) / sort_pop))},
    }
    b4 = result["B4_any_dimension"]
    b4["ok"] = b4["rows_in_other_bin"] <= 0.001 and b4["max_population_deviation"] <= 0.01
    write_json(os.path.join(out, "baseline_counts.json"), result)
    print({"B1": result["B1"], "B2_ok": result["B2"]["ok"], "B4": b4, "tpb": tpb})


if __name__ == "__main__":
    main()
