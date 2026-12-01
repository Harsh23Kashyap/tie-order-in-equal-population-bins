"""Separately implemented validation of the extension run (PROTOCOL.md, Validation scope).

Sources: PROTOCOL.md, the paper's Section 6 (an image scores the mean red value; a group of images
sharing x and y scores the sum of its image scores), and the raw outputs under
results/extension/run-001. The image scores themselves are checked against
validate/recompute_images.py, which rebuilds them from the parquet files.

Recomputed here: group scores, top 30 sets, D_file, the rank-test p, the tie margin m, every month
verdict, the overall verdict and the secondary measures, plus the development check run-002
(P1 to P4) that gated the seal. Planted corruptions are applied to in-memory copies and each must
be rejected. No producer module is imported.
"""
import argparse
import copy
import gzip
import hashlib
import json
import os
import sys
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from recompute_images import COLUMNS, load  # noqa: E402  (validator code, not producer code)

MONTHS = ["2019-04", "2019-07", "2019-10"]
DEV_MONTH = "2019-01"
D = 16
TOP = 30
PARTS = 4
IMAGES = 6720
SHARED = [f"shared{k}" for k in range(1, 20)]
SEEDS = [f"seed{k}" for k in range(1, 20)]
ARMS = ["file", "numpy_default", "pickup"] + SHARED + SEEDS + ["null"]
GROUPS = [tuple(g) for g in combinations(range(D), 2)]
GROUP_INDEX = {g: i for i, g in enumerate(GROUPS)}
AGGS = [tuple(a) for a in combinations(range(D), 3)]
SUM_TOL = 1e-9
REF_TOL = 1e-12
FLOAT_TOL = 1e-9
# Recorded in results/dev/CHECK.md, "Outcome of run-002".
DEV_POWER_SHA = "1c293139b7c405de9ffe75f43a9397edbf16a6368cfe3c54cb226563265bcd06"
DEV_RECEIPT_SHA = "eb04fcd09e5304565b92e78e84117e97e464340f81d5beaf083628035d826297"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


class Reader:
    def __init__(self):
        self.hashes = {}

    def path(self, rel):
        return os.path.join(PKG, rel)

    def json(self, rel, gz=False):
        p = self.path(rel)
        self.hashes[rel] = sha256(p)
        with (gzip.open(p, "rt") if gz else open(p)) as f:
            return json.load(f)

    def jsonl(self, rel):
        p = self.path(rel)
        self.hashes[rel] = sha256(p)
        with open(p) as f:
            return [json.loads(line) for line in f if line.strip()]

    def images(self, rel):
        rows = self.json(rel)
        return {"keys": [(tuple(r["agg"]), r["z"], r["partition"], r["x"], r["y"]) for r in rows],
                "scores": np.array([r["score"] for r in rows], dtype=float)}


def load_bundle(run_rel, receipts_rel):
    rd = Reader()
    b = {"pins": rd.json("results/extension/inputs-eval.json"), "dev_pin": rd.json("environment/inputs.json"),
         "freeze": rd.json("results/freeze.json"), "analysis": rd.json(f"{run_rel}/analysis.json"),
         "run_listing": sorted(os.listdir(rd.path(run_rel))), "months": {}}
    b["seal_now"] = {f: sha256(rd.path(f)) for f in b["freeze"]["files"]}
    for m in MONTHS:
        d = f"{run_rel}/{m}"
        if not os.path.isdir(rd.path(d)):
            continue
        mo = {"listing": sorted(os.listdir(rd.path(d))), "month_json": rd.json(f"{d}/month.json"),
              "progress": rd.jsonl(f"{d}/progress.jsonl"),
              "receipt": rd.json(f"{receipts_rel}/run-001-{m}.json.gz", gz=True),
              "images": {a: rd.images(f"{d}/images-{a}.json") for a in ARMS
                         if os.path.exists(rd.path(f"{d}/images-{a}.json"))}}
        ref = f"results/validation/recomputed-{m}.json"
        mo["reference"] = rd.json(ref) if os.path.exists(rd.path(ref)) else None
        pin = b["pins"].get(m, {})
        parquet = os.path.normpath(os.path.join(PKG, pin.get("path", "")))
        mo["parquet_sha256"] = sha256(parquet) if os.path.isfile(parquet) else None
        mo["parquet_path"] = parquet
        b["months"][m] = mo
    diag = "results/extension/diagnostics/file-vs-pickup.json"
    b["diagnostic"] = rd.json(diag) if run_rel == "results/extension/run-001" and os.path.exists(rd.path(diag)) else None
    dev = "results/dev/run-002"
    b["dev"] = {"power": rd.json(f"{dev}/power.json"),
                "receipt": rd.json("results/dev/receipts/run-002.json.gz", gz=True),
                "images": {a: rd.images(f"{dev}/images-{a}.json") for a in ("seed1", "seed2", "pickup", "null")}}
    dev_parquet = os.path.normpath(os.path.join(PKG, b["dev_pin"]["yellow_2019_01"]["path"]))
    _, cols, _ = load(dev_parquet)
    n = cols[0].size
    shares = [float(np.unique(c, return_counts=True)[1].max() / n) for c in cols]
    b["dev"]["recomputed_input"] = {"sha256": sha256(dev_parquet), "rows_kept": int(n),
                                    "heavy": [i for i, s in enumerate(shares) if s >= 0.5]}
    b["hashes"] = rd.hashes
    return b


class Checks:
    def __init__(self):
        self.items = []

    def add(self, name, ok, detail=""):
        self.items.append({"name": name, "ok": bool(ok), "detail": detail})
        return bool(ok)

    def failed(self):
        return [c["name"] for c in self.items if not c["ok"]]


def expected_image_keys():
    keys = set()
    for agg in AGGS:
        for z in agg:
            x, y = [d for d in agg if d != z]
            for p in range(PARTS):
                keys.add((agg, z, p, x, y))
    return keys


EXPECTED_KEYS = expected_image_keys()


def group_scores(arm):
    gidx = np.array([GROUP_INDEX[(min(k[3], k[4]), max(k[3], k[4]))] for k in arm["keys"]])
    return np.bincount(gidx, weights=arm["scores"], minlength=len(GROUPS)), np.bincount(gidx, minlength=len(GROUPS))


def top_set(scores):
    order = sorted(range(len(GROUPS)), key=lambda i: (-scores[i], GROUPS[i]))
    return frozenset(GROUPS[i] for i in order[:TOP]), order


def missing(a, b):
    return len(a - b)


def compare(target, family, gs, tops, heavy):
    fam = [tops[f] for f in family]
    ds = sorted(missing(tops[target], t) for t in fam)
    d_med = ds[len(ds) // 2]
    max_pair = max(missing(x, y) for x, y in combinations(fam, 2))
    sets = [tops[target]] + fam
    totals = [sum(missing(sets[i], sets[j]) for j in range(len(sets)) if j != i) for i in range(len(sets))]
    k = sum(1 for t in totals if t >= totals[0])
    p = k / len(sets)
    s = np.array([gs[f] for f in family])
    mean = s.mean(axis=0)
    margin = 3.0 * float(s.std(axis=0, ddof=1).max())
    dev = gs[target] - mean
    beyond = np.abs(dev) > margin
    heavy_mask = np.array([g[0] in heavy or g[1] in heavy for g in GROUPS])
    up = int((beyond & (dev > 0) & heavy_mask).sum())
    down = int((beyond & (dev < 0) & heavy_mask).sum())
    floor = max_pair <= 2
    effect = k <= 1 and d_med >= 3 and d_med > max_pair
    tie = floor and d_med <= max_pair and int(beyond.sum()) == 0 and k > 1
    return {"test_arm": target, "verdict": "effect" if effect else "tie" if tie else "inconclusive",
            "top30_differ_median": d_med, "discordant_groups": 2 * d_med, "mc_pvalue": p,
            "seed_pair_top30_differ_max": max_pair, "precision_floor_met": floor, "margin": margin,
            "groups_beyond_margin": int(beyond.sum()),
            "heavy_groups_beyond_margin": {"up": up, "down": down, "direction_reported": up + down >= 10},
            "rank_of_test_arm_ties_counted_against": k, "differences_to_family": ds}


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= FLOAT_TOL * max(1.0, abs(a), abs(b))
    return a == b


VERDICT_WORDS = {"effect": "effect", "tie": "tie", "inconclusive": "inconclusive"}


def check_month(c, b, m, recomputed):
    mo = b["months"].get(m)
    if not c.add(f"{m}: run directory present", mo is not None):
        return
    mj, pin = mo["month_json"], b["pins"].get(m, {})
    pin_sha = pin.get("sha256", "")
    c.add(f"{m}: pin has a sha256 and no failure mark",
          len(pin_sha) == 64 and not pin.get("failed") and pin.get("role") == "evaluation cohort", pin_sha)
    c.add(f"{m}: parquet on disk matches its pin", mo["parquet_sha256"] == pin_sha, str(mo["parquet_sha256"]))
    c.add(f"{m}: month.json names the month and the pinned input",
          mj.get("month") == m and mj.get("input", {}).get("sha256") == pin_sha)
    c.add(f"{m}: files are month.json, progress.jsonl and one image file per arm",
          mo["listing"] == sorted(["month.json", "progress.jsonl"] + [f"images-{a}.json" for a in ARMS]),
          f"{len(mo['listing'])} files")
    c.add(f"{m}: arms, families, dimensions and group keys as in PROTOCOL.md",
          mj.get("arms") == ARMS and mj.get("seed_arms") == SEEDS and mj.get("shared_arms") == SHARED
          and mj.get("dimensions") == COLUMNS and [tuple(g) for g in mj.get("group_keys", [])] == GROUPS)

    rc = mo["receipt"]
    cmd = rc.get("cmd", [])
    out_arg = cmd[cmd.index("--out") + 1] if "--out" in cmd else ""
    c.add(f"{m}: receipt exit 0, empty stdout and stderr, same month and output directory",
          rc.get("returncode") == 0 and not rc.get("timed_out") and rc.get("stdout") == "" and rc.get("stderr") == ""
          and "--month" in cmd and cmd[cmd.index("--month") + 1] == m and out_arg.endswith(f"run-001/{m}"),
          f"{rc.get('seconds')} s")
    c.add(f"{m}: receipt input hash equals the pin", list(rc.get("input_sha256", {}).values()) == [pin_sha])

    ref = mo["reference"]
    heavy = mj.get("heavy_tie_dimensions", [])
    if c.add(f"{m}: parquet-derived reference present", ref is not None):
        c.add(f"{m}: reference read the pinned parquet", ref["sha256"] == pin_sha)
        c.add(f"{m}: rows in file and rows kept recomputed from the parquet",
              ref["rows_in_file"] == mj["input"]["rows_in_file"] and ref["rows_kept"] == mj["input"]["rows_kept"],
              f"{ref['rows_kept']} of {ref['rows_in_file']} kept")
        c.add(f"{m}: heavy-tie dimensions recomputed (top value share at least 0.5)",
              ref["heavy_tie_dimensions"] == heavy, f"{len(ref['heavy_tie_dimensions'])} of {D}")
    prog = mo["progress"]
    scored = [r for r in prog if r.get("step") == "scored"]
    c.add(f"{m}: progress log loaded the kept rows, scored every arm once in order, then finished",
          bool(prog) and prog[0].get("step") == "loaded" and prog[0].get("rows") == mj["input"]["rows_kept"]
          and prog[0].get("heavy") == [COLUMNS[i] for i in heavy]
          and [r["arm"] for r in scored] == ARMS and all(r["images"] == IMAGES for r in scored)
          and prog[-1].get("step") == "done", f"{len(scored)} arms")

    gs, tops, orders = {}, {}, {}
    bad_struct, bad_sum, bad_top = [], [], []
    stored_gs, stored_top = mj.get("group_scores", {}), mj.get("top30", {})
    for a in ARMS:
        arm = mo["images"].get(a)
        if arm is None:
            bad_struct.append(f"{a}: missing")
            continue
        keys, sc = arm["keys"], arm["scores"]
        if len(keys) != IMAGES or set(keys) != EXPECTED_KEYS or len(set(keys)) != IMAGES:
            bad_struct.append(f"{a}: {len(keys)} rows, {len(set(keys) & EXPECTED_KEYS)} expected keys")
            continue
        if not (np.all(np.isfinite(sc)) and sc.min() >= 0.0 and sc.max() <= 1.0):
            bad_struct.append(f"{a}: score outside [0, 1]")
        g, counts = group_scores(arm)
        if not np.all(counts == 56):
            bad_struct.append(f"{a}: group sizes {sorted(set(counts.tolist()))}")
        gs[a] = g
        st = np.array(stored_gs.get(a, []), dtype=float)
        if st.shape != g.shape or np.max(np.abs(st - g)) > SUM_TOL:
            bad_sum.append(a)
        tops[a], orders[a] = top_set(g)
        stored = [tuple(x) for x in stored_top.get(a, [])]
        if stored != sorted(tops[a]):
            bad_top.append(a)
    c.add(f"{m}: every arm has 6,720 distinct images (560 aggregates x 3 z choices x 4 partitions), "
          "scores in [0, 1], 120 groups of 56", not bad_struct, "; ".join(bad_struct[:4]))
    c.add(f"{m}: stored group scores equal the sums of image scores (tolerance {SUM_TOL})", not bad_sum,
          ", ".join(bad_sum[:6]))
    c.add(f"{m}: stored top 30 lists equal the recomputed top 30, written in group-key order", not bad_top,
          ", ".join(bad_top[:6]))
    if bad_struct:
        return

    gaps = [float(gs[a][orders[a][TOP - 1]] - gs[a][orders[a][TOP]]) for a in ARMS]
    c.add(f"{m}: no exact score tie at the top 30 boundary in any arm", min(gaps) > 0.0, f"smallest gap {min(gaps):.3g}")
    c.add(f"{m}: each dimension appears in 15 groups",
          all(sum(1 for g in GROUPS if d in g) == 15 for d in range(D)))
    heavy_groups = sum(1 for g in GROUPS if g[0] in heavy or g[1] in heavy)
    c.add(f"{m}: groups with a heavy-tie dimension = 120 - C({D - len(heavy)}, 2)",
          heavy_groups == 120 - (D - len(heavy)) * (D - len(heavy) - 1) // 2, f"{heavy_groups} of 120")

    if ref is not None:
        for arm_name, ref_arm in ref["arms"].items():
            producer = arm_name.split("|")[0]
            mine = dict(zip(("{},{},{}|{}|{}".format(*k[0], k[1], k[2]) for k in mo["images"][producer]["keys"]),
                            mo["images"][producer]["scores"]))
            diffs = [abs(mine[k] - v) for k, v in ref_arm["scores"].items()]
            worst = max(diffs) if diffs else float("inf")
            text = f"{len(diffs)} images, largest difference {worst:.3g}"
            if "|" in arm_name:
                c.add(f"{m}: seeded reading '{arm_name}' (informational)", True,
                      text + (" (matches)" if worst <= REF_TOL else " (does not match)"))
                recomputed.setdefault("seeded_readings", {})[f"{m}:{arm_name}"] = worst <= REF_TOL
            else:
                c.add(f"{m}: '{producer}' image scores equal the parquet recomputation (tolerance {REF_TOL})",
                      len(diffs) > 0 and worst <= REF_TOL and (ref_arm["aggregates"] != "all" or len(diffs) == IMAGES),
                      text)

    primary = compare("file", SHARED, gs, tops, heavy)
    sec = {"file_vs_independent_seeds": compare("file", SEEDS, gs, tops, heavy),
           "alignment_shared1_vs_independent_seeds": compare("shared1", SEEDS, gs, tops, heavy),
           "numpy_default_vs_independent_seeds": compare("numpy_default", SEEDS, gs, tops, heavy),
           "pickup_vs_shared_seeds": compare("pickup", SHARED, gs, tops, heavy)}
    fp = missing(tops["file"], tops["pickup"])
    sec["time_reading"] = {"top30_file_vs_pickup_differ": fp, "seed_pair_max": primary["seed_pair_top30_differ_max"],
                           "file_order_acts_like_time_order": fp <= primary["seed_pair_top30_differ_max"]}
    sec["seed1_groups_above_null_max"] = int((gs["seed1"] > gs["null"].max()).sum())
    recomputed["months"][m] = {"rows_kept": mj["input"]["rows_kept"], "heavy_tie_dimensions": heavy,
                               "primary": primary, "secondary_descriptive": sec}

    claimed = b["analysis"].get("months", {}).get(m, {})
    c.add(f"{m}: analysis.json input hash and rows kept", claimed.get("input_sha256") == pin_sha
          and claimed.get("rows_kept") == mj["input"]["rows_kept"])
    mism = []
    for label, mine in [("primary", primary)] + [(k, v) for k, v in sec.items() if isinstance(v, dict) and "verdict" in v]:
        theirs = claimed.get("primary") if label == "primary" else claimed.get("secondary_descriptive", {}).get(label)
        if not isinstance(theirs, dict):
            mism.append(f"{label}: absent")
            continue
        for key, val in mine.items():
            if key in ("rank_of_test_arm_ties_counted_against", "differences_to_family"):
                continue
            tv = theirs.get(key)
            if key == "verdict":
                if VERDICT_WORDS.get(val) != str(tv).lower():
                    mism.append(f"{label}.verdict {val} vs {tv}")
            elif key == "heavy_groups_beyond_margin":
                if any(not same(val[x], (tv or {}).get(x)) for x in val):
                    mism.append(f"{label}.{key} {val} vs {tv}")
            elif not same(val, tv):
                mism.append(f"{label}.{key} {val} vs {tv}")
    tr = claimed.get("secondary_descriptive", {}).get("time_reading", {})
    if tr.get("top30_file_vs_pickup_differ") != fp or tr.get("seed_pair_max") != primary["seed_pair_top30_differ_max"]:
        mism.append(f"time_reading {tr}")
    if claimed.get("secondary_descriptive", {}).get("seed1_groups_above_null_max") != sec["seed1_groups_above_null_max"]:
        mism.append("seed1_groups_above_null_max")
    c.add(f"{m}: every analysis.json statistic equals the recomputation", not mism, "; ".join(mism[:5]))
    recomputed["time_reading_text"][m] = tr.get("reading")
    return gs, tops


def check_diagnostic(c, b, per_month, recomputed):
    diag = b.get("diagnostic")
    if diag is None:
        return
    out, mism = {}, []
    for m, res in per_month.items():
        if res is None:
            continue
        gs, tops = res
        f, p = b["months"][m]["images"]["file"], b["months"][m]["images"]["pickup"]
        pickup = dict(zip(p["keys"], p["scores"]))
        shared_mean = np.mean([gs[a] for a in SHARED], axis=0)
        mine = {"images": len(f["keys"]), "same_image_order": f["keys"] == p["keys"],
                "images_with_different_score": int(sum(1 for k, s in zip(f["keys"], f["scores"]) if pickup[k] != s)),
                "group_score_max_abs_diff_file_vs_pickup": float(np.max(np.abs(gs["file"] - gs["pickup"]))),
                "group_score_max_abs_diff_file_vs_shared_mean": float(np.max(np.abs(gs["file"] - shared_mean))),
                "top30_identical": tops["file"] == tops["pickup"]}
        out[m] = mine
        theirs = diag.get("months", {}).get(m, {})
        mism += [f"{m}.{k} {v} vs {theirs.get(k)}" for k, v in mine.items() if not same(v, theirs.get(k))]
    recomputed["diagnostic_file_vs_pickup"] = out
    c.add("authored diagnostic file-vs-pickup.json: every count and gap equals the recomputation",
          not mism and len(out) == len(MONTHS), "; ".join(mism[:4]))


def check_dev(c, b, recomputed):
    dev = b["dev"]
    pw = dev["power"]
    c.add("dev run-002: power.json and receipt hashes equal those recorded in results/dev/CHECK.md",
          b["hashes"]["results/dev/run-002/power.json"] == DEV_POWER_SHA
          and b["hashes"]["results/dev/receipts/run-002.json.gz"] == DEV_RECEIPT_SHA)
    ri = dev["recomputed_input"]
    c.add("dev run-002: development parquet matches environment/inputs.json and power.json",
          ri["sha256"] == b["dev_pin"]["yellow_2019_01"]["sha256"] == pw["input"]["sha256"]
          and ri["rows_kept"] == pw["input"]["rows_kept"], f"{ri['rows_kept']} rows kept")
    heavy = ri["heavy"]
    c.add("dev run-002: heavy-tie dimensions recomputed from the parquet",
          [COLUMNS[i] for i in heavy] == pw["heavy_tie_dimensions"], f"{len(heavy)} of {D}")
    gs, tops = {}, {}
    ok_struct = True
    for a, arm in dev["images"].items():
        if len(arm["keys"]) != IMAGES or set(arm["keys"]) != EXPECTED_KEYS:
            ok_struct = False
            continue
        gs[a] = group_scores(arm)[0]
        tops[a] = top_set(gs[a])[0]
        stored = pw["group_scores"].get(a, {})
        names = {f"{COLUMNS[g[0]]}|{COLUMNS[g[1]]}": i for i, g in enumerate(GROUPS)}
        if set(stored) != set(names) or max(abs(stored[k] - gs[a][i]) for k, i in names.items()) > SUM_TOL:
            ok_struct = False
        if {tuple(COLUMNS.index(x) for x in s.split("|")) for s in pw["top30"].get(a, [])} != tops[a]:
            ok_struct = False
    if not c.add("dev run-002: image files, group scores and top 30 lists consistent", ok_struct):
        return
    noise = float(np.max(np.abs(gs["seed1"] - gs["seed2"])))
    null_max = float(gs["null"].max())
    heavy_mask = np.array([g[0] in heavy or g[1] in heavy for g in GROUPS])
    p1 = int((gs["seed1"] > null_max).sum())
    p2 = missing(tops["seed1"], tops["seed2"])
    p3_variants = {ref: int((np.abs(gs["pickup"] - base) > 3 * noise)[heavy_mask].sum())
                   for ref, base in (("seed1", gs["seed1"]), ("seed2", gs["seed2"]),
                                     ("seed mean", (gs["seed1"] + gs["seed2"]) / 2))}
    p4 = (missing(tops["pickup"], tops["seed1"]), missing(tops["pickup"], tops["seed2"]))
    null_mean = float(dev["images"]["null"]["scores"].mean())
    ch = pw["checks"]
    recomputed["dev_run_002"] = {"P1_groups_above_null_max": p1, "P2_top30_seed1_vs_seed2_differ": p2,
                                 "P3_heavy_groups_shifted_beyond_3x_seed_noise": p3_variants,
                                 "P4_top30_pickup_vs_seed_differ": list(p4), "seed_noise": noise,
                                 "null_max_group_score": null_max, "null_mean_image_score": null_mean,
                                 "heavy_tie_groups": int(heavy_mask.sum())}
    c.add("dev run-002: P1 to P4, seed noise, null maximum and null mean equal power.json",
          ch["P1_groups_above_null_max"] == p1 and ch["P2_top30_seed1_vs_seed2_differ"] == p2
          and ch["P3_heavy_groups_shifted_beyond_3x_seed_noise"] in p3_variants.values()
          and (ch["P4_top30_pickup_vs_seed1_differ"], ch["P4_top30_pickup_vs_seed2_differ"]) == p4
          and same(pw["seed_noise_max_abs_group_delta"], noise) and same(pw["null_max_group_score"], null_max)
          and same(pw["null_mean_image_score"], null_mean) and pw["heavy_tie_groups"] == int(heavy_mask.sum()),
          f"P1 {p1}, P2 {p2}, P3 {p3_variants}, P4 {p4}")
    c.add("dev run-002: P1, P2 and P3 criteria hold (at least 30, at most 2, at least 1 under every reading)",
          p1 >= 30 and p2 <= 2 and min(p3_variants.values()) >= 1 and pw["design_discriminates"] is True)


def run_checks(b):
    c = Checks()
    recomputed = {"months": {}, "time_reading_text": {}}
    c.add("pins cover exactly the three cohort months", sorted(b["pins"]) == MONTHS, ", ".join(sorted(b["pins"])))
    dev_sha = b["dev_pin"]["yellow_2019_01"]["sha256"]
    c.add("split: development month is not an evaluation input and has no run directory",
          dev_sha not in [p.get("sha256") for p in b["pins"].values()] and DEV_MONTH not in b["run_listing"]
          and len({p.get("sha256") for p in b["pins"].values()}) == len(MONTHS))
    c.add("run directory holds the three months and analysis.json only",
          b["run_listing"] == sorted(MONTHS + ["analysis.json"]), ", ".join(b["run_listing"]))
    changed = [f for f, h in b["freeze"]["files"].items() if b["seal_now"].get(f) != h]
    c.add("seal: every sealed file still has its sealed sha256", not changed, ", ".join(changed))
    per_month = {m: check_month(c, b, m, recomputed) for m in MONTHS}
    verdicts = [recomputed["months"].get(m, {}).get("primary", {}).get("verdict", "missing") for m in MONTHS]
    overall = ("supported" if all(v == "effect" for v in verdicts) else
               "tie" if all(v == "tie" for v in verdicts) else "inconclusive")
    recomputed["primary_month_verdicts"] = verdicts
    recomputed["overall_verdict"] = overall
    recomputed["primary_endpoint"] = {m: recomputed["months"].get(m, {}).get("primary", {}).get("top30_differ_median")
                                      for m in MONTHS}
    an = b["analysis"]
    claimed = [str(v).lower() if not isinstance(v, dict) else str(v.get("verdict")).lower()
               for v in an.get("primary_month_verdicts", [])]
    c.add("overall verdict, month verdicts and missing months equal analysis.json",
          str(an.get("overall_verdict")).lower() == overall and claimed == verdicts and an.get("missing_months") == [],
          f"recomputed {overall}, months {verdicts}")
    check_diagnostic(c, b, per_month, recomputed)
    check_dev(c, b, recomputed)
    return c, recomputed


def clone(b):
    out = dict(b)
    for key in ("pins", "analysis", "diagnostic"):
        out[key] = copy.deepcopy(b[key])
    out["months"] = {}
    for m, mo in b["months"].items():
        n = dict(mo)
        n["month_json"] = copy.deepcopy(mo["month_json"])
        n["images"] = dict(mo["images"])
        out["months"][m] = n
    return out


def swap_arms(mo, a1, a2):
    mo["images"][a1], mo["images"][a2] = mo["images"][a2], mo["images"][a1]
    for key in ("group_scores", "top30"):
        d = mo["month_json"][key]
        d[a1], d[a2] = d[a2], d[a1]


def corrupt_reorder_top30(b):
    t = b["months"]["2019-04"]["month_json"]["top30"]["file"]
    t[:] = t[::-1]


def corrupt_bottom30(b):
    mo = b["months"]["2019-07"]
    g = group_scores(mo["images"]["file"])[0]
    bottom = sorted(range(len(GROUPS)), key=lambda i: (g[i], GROUPS[i]))[:TOP]
    mo["month_json"]["top30"]["file"] = sorted(list(GROUPS[i]) for i in bottom)


def corrupt_swap_group_scores(b):
    s = b["months"]["2019-07"]["month_json"]["group_scores"]["file"]
    i, j = int(np.argmax(s)), int(np.argmin(s))
    s[i], s[j] = s[j], s[i]


def corrupt_image_score(b):
    mo = b["months"]["2019-10"]
    arm = mo["images"]["file"]
    sc = arm["scores"].copy()
    sc[100] += 0.01
    mo["images"]["file"] = {"keys": arm["keys"], "scores": sc}


def corrupt_drop_group(b):
    mo = b["months"]["2019-04"]
    arm = mo["images"]["file"]
    keep = [i for i, k in enumerate(arm["keys"]) if (min(k[3], k[4]), max(k[3], k[4])) != (2, 9)]
    mo["images"]["file"] = {"keys": [arm["keys"][i] for i in keep], "scores": arm["scores"][keep]}


def corrupt_replace_member(b):
    mo = b["months"]["2019-10"]
    g = group_scores(mo["images"]["file"])[0]
    order = sorted(range(len(GROUPS)), key=lambda i: (-g[i], GROUPS[i]))
    members = [GROUPS[i] for i in order[:TOP - 1]] + [GROUPS[order[TOP]]]
    mo["month_json"]["top30"]["file"] = sorted(list(x) for x in members)


def corrupt_label_flip(b):
    swap_arms(b["months"]["2019-10"], "file", "shared7")


def corrupt_label_flip_forged(b):
    m = "2019-10"
    swap_arms(b["months"][m], "file", "shared7")
    _, rec = run_checks(b)
    mine, claimed = rec["months"][m], b["analysis"]["months"][m]
    claimed["primary"] = {k: v for k, v in mine["primary"].items() if k in claimed["primary"]}
    for k, v in mine["secondary_descriptive"].items():
        if isinstance(v, dict) and "verdict" in v:
            claimed["secondary_descriptive"][k] = {x: y for x, y in v.items() if x in claimed["secondary_descriptive"][k]}
    for x in ("top30_file_vs_pickup_differ", "seed_pair_max"):
        claimed["secondary_descriptive"]["time_reading"][x] = mine["secondary_descriptive"]["time_reading"][x]
    b["analysis"]["primary_month_verdicts"] = rec["primary_month_verdicts"]
    b["analysis"]["overall_verdict"] = rec["overall_verdict"]
    if b.get("diagnostic"):
        b["diagnostic"]["months"][m] = rec["diagnostic_file_vs_pickup"][m]


def corrupt_analysis_value(b):
    b["analysis"]["months"]["2019-04"]["primary"]["top30_differ_median"] += 1


def corrupt_pin(b):
    pin = b["pins"]["2019-07"]
    pin["sha256"] = ("0" if pin["sha256"][0] != "0" else "1") + pin["sha256"][1:]


NOTES = {
    "blindness": ("validate/ was written before any producer code was read. Its author had read the stage 9 entry of "
                  "CONTINUATION.md, which states the headline results, because the stage brief asked for that file; "
                  "analysis.json values enter only through the comparison checks."),
    "ranking": "top 30 by group score, ties by ascending group key (PROTOCOL.md, Methods); stored lists are in key order",
    "image_reference": ("file arm: all 6,720 images per month rebuilt from the parquet; pickup and numpy_default: 480 "
                        "images per month (every 14th aggregate); seeded readings: 2019-04 only, informational"),
    "scope": ("extension run-001 (3 months x 42 arms), the authored diagnostic file-vs-pickup.json and the development "
              "check run-002; the stage 6 baseline counts are not covered"),
}

CORRUPTIONS = [
    ("reorder: file-arm top 30 list of 2019-04 written in reverse order", corrupt_reorder_top30),
    ("reorder: file-arm top 30 of 2019-07 taken from the wrong end of the ranking", corrupt_bottom30),
    ("score change: highest and lowest file-arm group scores of 2019-07 swapped", corrupt_swap_group_scores),
    ("score change: one file-arm image score of 2019-10 raised by 0.01", corrupt_image_score),
    ("membership change: the 56 images of group (2, 9) dropped from the 2019-04 file arm", corrupt_drop_group),
    ("membership change: one 2019-10 file-arm top 30 member replaced by the 31st group", corrupt_replace_member),
    ("label flip: 2019-10 file arm and shared seed 7 exchanged in every file", corrupt_label_flip),
    ("label flip, forged: the same exchange with analysis.json and the diagnostic rewritten to agree",
     corrupt_label_flip_forged),
    ("claim change: 2019-04 D_file in analysis.json raised by 1", corrupt_analysis_value),
    ("hash change: one digit of the 2019-07 input pin altered", corrupt_pin),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/extension/run-001", help="run directory relative to the package")
    ap.add_argument("--receipts", default="results/extension/receipts", help="receipt directory for that run")
    ap.add_argument("--out", help="validation record to create (refuses to overwrite)")
    args = ap.parse_args()
    out = open(os.path.join(PKG, args.out), "x") if args.out else None

    bundle = load_bundle(args.run, args.receipts)
    checks, recomputed = run_checks(bundle)
    clean_failures = set(checks.failed())
    corruption_tests = []
    for name, fn in CORRUPTIONS:
        bad = clone(bundle)
        fn(bad)
        cc, _ = run_checks(bad)
        new = [f for f in cc.failed() if f not in clean_failures]
        corruption_tests.append({"name": name, "rejected": bool(new), "failed_checks": new})

    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "image_reference": "validate/recompute_images.py",
        "inputs": dict(sorted(bundle["hashes"].items())),
        "parquet_sha256": {m: bundle["months"][m]["parquet_sha256"] for m in bundle["months"]},
        "passed": not checks.failed() and all(t["rejected"] for t in corruption_tests),
        "checks": checks.items,
        "corruption_tests": corruption_tests,
        "recomputed": recomputed,
        "notes": NOTES,
    }
    text = json.dumps(record, indent=1, default=float)
    if out:
        out.write(text + "\n")
        out.close()
    for ch in checks.items:
        print(("ok   " if ch["ok"] else "FAIL ") + ch["name"] + (f"  [{ch['detail']}]" if ch["detail"] else ""))
    for t in corruption_tests:
        print(("rejected " if t["rejected"] else "ACCEPTED ") + t["name"] + f"  {t['failed_checks']}")
    print("passed" if record["passed"] else "NOT passed", recomputed["primary_endpoint"], recomputed["overall_verdict"])
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
