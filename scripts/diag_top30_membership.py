"""Authored diagnostic, outside PROTOCOL.md: which groups the tie order moves in or out of the top 30.

Reads the month.json files of one extension run and writes a JSON report in exclusive mode. Standard library only.
Usage, from the package folder: diag_top30_membership.py results/extension/run-001 OUT.json
"""
import hashlib
import json
import os
import statistics
import sys

MONTHS = ("2019-04", "2019-07", "2019-10")
MATRIX_ARMS = ("file", "pickup", "numpy_default", "shared1", "seed1", "null")
EXAMPLES = (("tpep_pickup_datetime", "extra"), ("tpep_pickup_datetime", "trip_distance"))


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def ranks(keys, scores):
    """Rank 1 is the highest group score; equal scores fall back to the group key, as the top 30 does."""
    order = sorted(range(len(keys)), key=lambda i: (-scores[i], keys[i]))
    return {keys[i]: r + 1 for r, i in enumerate(order)}


def family_summary(keys, m, arms, group):
    i = keys.index(group)
    scores = [m["group_scores"][a][i] for a in arms]
    rk = [ranks(keys, m["group_scores"][a])[group] for a in arms]
    return {"arms": len(arms), "score_mean": statistics.mean(scores), "score_min": min(scores),
            "score_max": max(scores), "rank_min": min(rk), "rank_max": max(rk)}


def month_report(path):
    with open(path) as f:
        m = json.load(f)
    names = m["dimensions"]
    keys = [tuple(k) for k in m["group_keys"]]
    top = {arm: {tuple(g) for g in groups} for arm, groups in m["top30"].items()}
    label = lambda g: [names[g[0]], names[g[1]]]
    shared_mean = [statistics.mean(m["group_scores"][a][i] for a in m["shared_arms"]) for i in range(len(keys))]
    shift = sorted((m["group_scores"]["file"][i] - shared_mean[i], keys[i]) for i in range(len(keys)))
    examples = {}
    for pair in EXAMPLES:
        group = tuple(sorted(names.index(n) for n in pair))
        i = keys.index(group)
        entry = {arm: {"score": m["group_scores"][arm][i], "rank": ranks(keys, m["group_scores"][arm])[group],
                       "in_top30": group in top[arm]} for arm in ("file", "pickup", "numpy_default", "null")}
        entry["shared"] = family_summary(keys, m, m["shared_arms"], group)
        entry["independent"] = family_summary(keys, m, m["seed_arms"], group)
        examples[",".join(pair)] = entry
    return {
        "groups": len(keys),
        "heavy_tie_dimensions": [names[d] for d in m["heavy_tie_dimensions"]],
        "distinct_top30_sets": {"shared": len({frozenset(top[a]) for a in m["shared_arms"]}),
                                "independent": len({frozenset(top[a]) for a in m["seed_arms"]})},
        "top30_missing": {a: {b: len(top[a] - top[b]) for b in MATRIX_ARMS} for a in MATRIX_ARMS},
        "file_vs_shared1": {"entered": [label(g) for g in sorted(top["file"] - top["shared1"])],
                            "left": [label(g) for g in sorted(top["shared1"] - top["file"])]},
        "file_minus_shared_mean": {"largest_drop": {"groups": label(shift[0][1]), "change": shift[0][0]},
                                   "largest_rise": {"groups": label(shift[-1][1]), "change": shift[-1][0]}},
        "examples": examples,
    }


def main(run_dir, out_path):
    paths = {month: os.path.join(run_dir, month, "month.json") for month in MONTHS}
    months = {month: month_report(p) for month, p in paths.items()}
    moved = [months[mo]["file_vs_shared1"] for mo in MONTHS]
    report = {"label": "authored diagnostic, outside PROTOCOL.md", "run": run_dir,
              "inputs": {p: sha256(p) for p in paths.values()},
              "same_groups_moved_in_every_month": all(x == moved[0] for x in moved),
              "months": months}
    with open(out_path, "x") as f:
        json.dump(report, f, indent=1)
        f.write("\n")
    print(json.dumps({mo: months[mo]["top30_missing"]["file"] for mo in MONTHS}))


if __name__ == "__main__":
    main(*sys.argv[1:])
