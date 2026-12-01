"""PROTOCOL.md analysis plan: top-30 differences, the Monte Carlo rank test against random seeds, the tie margin and verdicts."""
from itertools import combinations

import numpy as np

from .images import top_groups

TOP = 30
MDE = 3
MAX_SEED_PAIR = 2
ALPHA = 0.05
MARGIN_SDS = 3
SIGN_FLOOR = 10


def tops_of(group_scores, m=TOP):
    return {arm: set(top_groups(s, m)) for arm, s in group_scores.items()}


def mean_distances(tops):
    """For each arm, the mean number of its top groups missing from each other arm's top groups."""
    arms = list(tops)
    return {a: float(np.mean([len(tops[a] - tops[b]) for b in arms if b != a])) for a in arms}


def mc_pvalue(tops, test_arm, seed_arms):
    """Exact under exchangeability of the test arm with the seeds; the smallest value is 1 / (seeds + 1)."""
    pool = {k: tops[k] for k in (test_arm, *seed_arms)}
    m = mean_distances(pool)
    return sum(m[k] >= m[test_arm] for k in pool) / len(pool)


def month_result(group_scores, heavy_keys, test_arm, seed_arms):
    keys = sorted(group_scores[seed_arms[0]])
    tops = tops_of(group_scores)
    d_test = int(np.median([len(tops[test_arm] - tops[s]) for s in seed_arms]))
    seed_pairs = [len(tops[s] - tops[t]) for s, t in combinations(seed_arms, 2)]
    p = mc_pvalue(tops, test_arm, seed_arms)
    seeds = np.array([[group_scores[s][k] for k in keys] for s in seed_arms])
    margin = MARGIN_SDS * float(seeds.std(axis=0, ddof=1).max())
    diff = np.array([group_scores[test_arm][k] for k in keys]) - seeds.mean(axis=0)
    beyond = [(k, float(d)) for k, d in zip(keys, diff) if abs(d) > margin]
    heavy_beyond = [d for k, d in beyond if k in heavy_keys]
    up, down = sum(d > 0 for d in heavy_beyond), sum(d < 0 for d in heavy_beyond)
    precise = max(seed_pairs) <= MAX_SEED_PAIR
    if d_test >= max(MDE, max(seed_pairs) + 1) and p <= ALPHA:
        verdict = "effect"
    elif precise and d_test <= max(seed_pairs) and not beyond and p > ALPHA:
        verdict = "tie"
    else:
        verdict = "inconclusive"
    return {
        "test_arm": test_arm, "verdict": verdict, "top30_differ_median": d_test, "discordant_groups": 2 * d_test,
        "mc_pvalue": p, "seed_pair_top30_differ_max": max(seed_pairs), "precision_floor_met": precise,
        "margin": margin, "groups_beyond_margin": len(beyond),
        "heavy_groups_beyond_margin": {"up": up, "down": down,
                                       "direction_reported": up + down >= SIGN_FLOOR},
    }


def overall_verdict(month_verdicts, months_expected):
    if len(month_verdicts) != months_expected:
        return "inconclusive"
    if all(v == "effect" for v in month_verdicts):
        return "supported"
    if all(v == "tie" for v in month_verdicts):
        return "tie"
    return "inconclusive"


def time_reading(tops, seed_arms):
    """Whether file-order ties look like pickup-time ties, judged against seed-to-seed spread."""
    spread = max(len(tops[s] - tops[t]) for s, t in combinations(seed_arms, 2))
    d = len(tops["file"] - tops["pickup"])
    return {"top30_file_vs_pickup_differ": d, "seed_pair_max": spread,
            "reading": "file order acts like time order" if d <= spread else "file order carries other structure"}
