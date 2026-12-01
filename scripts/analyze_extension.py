"""PROTOCOL.md analysis over the three evaluation months; runs once and writes analysis.json in exclusive mode.

A month whose month.json is missing counts as inconclusive, so the overall verdict cannot be supported or a tie.
"""
import argparse
import json
import os

from common import write_json
from sealed import require_seal
from tiebin.analysis import month_result, overall_verdict, time_reading

MONTHS = ("2019-04", "2019-07", "2019-10")


def load_month(path):
    with open(path) as f:
        m = json.load(f)
    keys = [tuple(k) for k in m["group_keys"]]
    scores = {arm: dict(zip(keys, vals)) for arm, vals in m["group_scores"].items()}
    heavy = set(m["heavy_tie_dimensions"])
    heavy_keys = {k for k in keys if k[0] in heavy or k[1] in heavy}
    return m, scores, heavy_keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="results/extension/<run> holding one directory per month")
    args = ap.parse_args()
    require_seal()
    report = {"months": {}, "missing_months": []}
    primary = []
    for month in MONTHS:
        path = os.path.join(args.run, month, "month.json")
        if not os.path.exists(path):
            report["missing_months"].append(month)
            continue
        m, scores, heavy_keys = load_month(path)
        seeds, shared = m["seed_arms"], m["shared_arms"]
        file_res = month_result(scores, heavy_keys, "file", shared)
        primary.append(file_res["verdict"])
        null_max = max(scores["null"].values())
        report["months"][month] = {
            "input_sha256": m["input"]["sha256"], "rows_kept": m["input"]["rows_kept"],
            "primary": file_res,
            "secondary_descriptive": {
                "file_vs_independent_seeds": month_result(scores, heavy_keys, "file", seeds),
                "alignment_shared1_vs_independent_seeds": month_result(scores, heavy_keys, "shared1", seeds),
                "numpy_default_vs_independent_seeds": month_result(scores, heavy_keys, "numpy_default", seeds),
                "pickup_vs_shared_seeds": month_result(scores, heavy_keys, "pickup", shared),
                "time_reading": time_reading({a: {tuple(k) for k in t} for a, t in m["top30"].items()}, shared),
                "seed1_groups_above_null_max": sum(v > null_max for v in scores["seed1"].values()),
            },
        }
    report["primary_month_verdicts"] = primary
    report["overall_verdict"] = overall_verdict(primary, len(MONTHS))
    write_json(os.path.join(args.run, "analysis.json"), report)
    print(json.dumps({"overall_verdict": report["overall_verdict"], "months": primary}))


if __name__ == "__main__":
    main()
