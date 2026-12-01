import json
import os
import sys
from itertools import combinations

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import common  # noqa: E402
import run_extension  # noqa: E402
import sealed  # noqa: E402
from tiebin.analysis import mc_pvalue, month_result, overall_verdict, tops_of  # noqa: E402

KEYS = list(combinations(range(16), 2))
SEEDS = [f"seed{s}" for s in range(1, 20)]
HEAVY = {k for k in KEYS if 0 in k}


def seed_scores(rng):
    base = np.arange(len(KEYS), 0, -1, dtype=float)
    return {s: dict(zip(KEYS, base + rng.normal(0, 1e-4, len(KEYS)))) for s in SEEDS}, base


def with_entrants(base, n):
    scores = dict(zip(KEYS, base))
    for j in range(n):
        scores[KEYS[30 + j]] = 1000.0 + j
    return scores


def test_rank_test_reaches_its_floor_only_when_the_test_arm_is_most_distant():
    scores, base = seed_scores(np.random.default_rng(0))
    scores["file"] = with_entrants(base, 5)
    assert mc_pvalue(tops_of(scores), "file", SEEDS) == 1 / 20
    scores["file"] = dict(scores["seed1"])
    assert mc_pvalue(tops_of(scores), "file", SEEDS) == 1.0


def test_effect_needs_the_minimum_detectable_change():
    scores, base = seed_scores(np.random.default_rng(1))
    scores["file"] = with_entrants(base, 5)
    res = month_result(scores, HEAVY, "file", SEEDS)
    assert res["verdict"] == "effect" and res["top30_differ_median"] == 5 and res["discordant_groups"] == 10
    scores["file"] = with_entrants(base, 2)
    assert month_result(scores, HEAVY, "file", SEEDS)["verdict"] == "inconclusive"


def test_tie_when_file_order_stays_inside_the_seed_margin():
    scores, _ = seed_scores(np.random.default_rng(2))
    scores["file"] = {k: float(np.mean([scores[s][k] for s in SEEDS])) for k in KEYS}
    res = month_result(scores, HEAVY, "file", SEEDS)
    assert res["verdict"] == "tie" and res["groups_beyond_margin"] == 0


def test_noisy_seeds_block_a_tie_but_not_a_larger_effect():
    scores, base = seed_scores(np.random.default_rng(3))
    for i, s in enumerate(SEEDS):
        for j in range(3):
            scores[s][KEYS[30 + 3 * i + j]] = 500.0 + j
    scores["file"] = dict(scores["seed1"])
    res = month_result(scores, HEAVY, "file", SEEDS)
    assert res["seed_pair_top30_differ_max"] == 3 and not res["precision_floor_met"]
    assert res["mc_pvalue"] == 1.0 and res["verdict"] == "inconclusive"
    scores["file"] = with_entrants(base, 5)
    res = month_result(scores, HEAVY, "file", SEEDS)
    assert res["top30_differ_median"] == 5 and res["mc_pvalue"] == 1 / 20 and res["verdict"] == "effect"
    scores["file"] = with_entrants(base, 3)
    assert month_result(scores, HEAVY, "file", SEEDS)["verdict"] == "inconclusive"


def test_overall_verdict_requires_all_three_months():
    assert overall_verdict(["effect"] * 3, 3) == "supported"
    assert overall_verdict(["tie"] * 3, 3) == "tie"
    assert overall_verdict(["effect", "effect", "tie"], 3) == "inconclusive"
    assert overall_verdict(["effect", "effect"], 3) == "inconclusive"


def test_every_arm_orders_values_and_only_permutes_ties():
    rng = np.random.default_rng(4)
    cols = [rng.integers(0, 3, 500), rng.integers(0, 1000, 500)]
    for arm in run_extension.ARMS[:-1]:
        for d, col in enumerate(cols):
            order = run_extension.order_for(arm, cols, d)
            assert sorted(order) == list(range(500)) and np.all(np.diff(col[order]) >= 0)
    assert len(run_extension.SEED_ARMS) == len(run_extension.SHARED_ARMS) == 19 and run_extension.ARMS[-1] == "null"


def test_shared_arms_use_one_order_for_every_column_and_seed_arms_do_not():
    const = [np.zeros(128 * 200), np.zeros(128 * 200)]
    shared = run_extension.bins_for("shared1", const)
    independent = run_extension.bins_for("seed1", const)
    assert np.array_equal(shared[0], shared[1]) and np.mean(independent[0] == independent[1]) < 0.05


def test_runner_refuses_without_a_matching_seal(tmp_path):
    sys.path.insert(0, sealed.TOOLKIT)
    from prt.integrity import seal

    (tmp_path / "PROTOCOL.md").write_text("sealed text\n")
    with pytest.raises(SystemExit, match="not sealed"):
        sealed.require_seal(str(tmp_path))
    seal(str(tmp_path), ["PROTOCOL.md"])
    sealed.require_seal(str(tmp_path))
    (tmp_path / "PROTOCOL.md").write_text("edited\n")
    with pytest.raises(SystemExit, match="seal mismatch"):
        sealed.require_seal(str(tmp_path))


def test_outputs_are_write_once(tmp_path):
    run = tmp_path / "run"
    common.new_run_dir(str(run))
    with pytest.raises(FileExistsError):
        common.new_run_dir(str(run))
    common.write_json(str(run / "month.json"), {"a": 1})
    with pytest.raises(FileExistsError):
        common.write_json(str(run / "month.json"), {"a": 2})


def test_evaluation_input_must_match_its_pin(tmp_path):
    data = tmp_path / "month.parquet"
    data.write_bytes(b"rows")
    pins = tmp_path / sealed.EVAL_PINS
    pins.parent.mkdir(parents=True)
    pins.write_text(json.dumps({"2019-04": {"path": "month.parquet", "sha256": sealed.sha256(str(data))}}))
    assert sealed.eval_input("2019-04", str(tmp_path))[0] == str(data)
    data.write_bytes(b"other rows")
    with pytest.raises(SystemExit, match="hash mismatch"):
        sealed.eval_input("2019-04", str(tmp_path))


def test_fetch_pins_good_months_and_records_failures_without_a_substitute(tmp_path, monkeypatch):
    import io
    import urllib.error

    import pyarrow as pa
    import pyarrow.parquet as pq

    import fetch_eval
    from tiebin.data import DIMENSIONS

    def parquet_bytes(names):
        buf = io.BytesIO()
        pq.write_table(pa.table({n: [1] for n in names}), buf)
        return buf.getvalue()

    served = {"2019-04": parquet_bytes(DIMENSIONS), "2019-10": parquet_bytes(DIMENSIONS[:-1])}
    calls = []

    class Response(io.BytesIO):
        headers = {"Last-Modified": "Sat, 01 Jun 2019 00:00:00 GMT"}

    def urlopen(url, timeout):
        calls.append(url[-15:-8])
        if url[-15:-8] not in served:
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        return Response(served[url[-15:-8]])

    monkeypatch.setattr(fetch_eval.urllib.request, "urlopen", urlopen)
    pkg = tmp_path / "projects" / "slug"
    pkg.mkdir(parents=True)
    cache = tmp_path / "cache" / "tlc"
    cache.mkdir(parents=True)
    pins = {m: fetch_eval.fetch(m, str(pkg), wait=0) for m in fetch_eval.MONTHS}

    assert pins["2019-04"]["sha256"] == sealed.sha256(str(cache / "yellow_tripdata_2019-04.parquet"))
    assert calls.count("2019-07") == 3 and len(pins["2019-07"]["failed"]) == 3
    assert "sha256" not in pins["2019-10"] and "missing study columns" in pins["2019-10"]["failed"][0]
    assert sorted(p.name for p in cache.iterdir()) == ["yellow_tripdata_2019-04.parquet", "yellow_tripdata_2019-10.parquet"]
    again = fetch_eval.fetch("2019-04", str(pkg), wait=0)
    assert calls.count("2019-04") == 1 and not again["downloaded_now"] and again["sha256"] == pins["2019-04"]["sha256"]

    (pkg / sealed.EVAL_PINS).parent.mkdir(parents=True)
    (pkg / sealed.EVAL_PINS).write_text(json.dumps(pins))
    assert sealed.eval_input("2019-04", str(pkg))[0] == str(cache / "yellow_tripdata_2019-04.parquet")
    for month in ("2019-07", "2019-10"):
        with pytest.raises(SystemExit, match="has no pin"):
            sealed.eval_input(month, str(pkg))
