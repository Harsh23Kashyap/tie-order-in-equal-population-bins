"""Write public/data.json from validated results only.

Fails if a validation did not pass, if any file it checked has changed since, or if a number the page
would print is not one of the display values of the claim it is bound to.
"""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
PACKAGE_VERSION = "1.0.0"
MONTHS = ["2019-04", "2019-07", "2019-10"]
MONTH_LABELS = {"2019-04": "April 2019", "2019-07": "July 2019", "2019-10": "October 2019"}
RUN = "results/extension/run-001"
DIAGNOSTIC = "results/extension/diagnostics/top30-membership.json"
VALIDATION = "results/extension-validation.json"

# The five tie rules a visitor can compare. shared1 and seed1 stand for their 19-seed families, which
# project() checks: every seed of a family gives the same top 30.
RULES = [
    ("file", "File order", "Ties keep the order of rows in the TLC file"),
    ("pickup", "Pickup time", "Ties are ordered by pickup time"),
    ("numpy_default", "numpy default sort", "Ties fall where numpy's default argsort puts them"),
    ("shared1", "Shared random order", "One random order of rows, shared by every column"),
    ("seed1", "One stream per column", "A separate random order for each column"),
]
FAMILIES = {"shared1": "shared_arms", "seed1": "seed_arms"}

# Each printed count of changed top 30 groups is bound to the claims that state it.
# Pairs with pickup rest on C15 (pickup and file order give the same top 30), which project() asserts.
PAIR_CLAIMS = {
    ("file", "pickup"): ["C15", "C20"],
    ("file", "numpy_default"): ["C19"],
    ("file", "shared1"): ["C2"],
    ("file", "seed1"): ["C12"],
    ("pickup", "numpy_default"): ["C15", "C19"],
    ("pickup", "shared1"): ["C15"],
    ("pickup", "seed1"): ["C12", "C15"],
    ("numpy_default", "shared1"): ["C19"],
    ("numpy_default", "seed1"): ["C14"],
    ("shared1", "seed1"): ["C13"],
}
PLAYBACK = [("file", "pickup"), ("pickup", "numpy_default"), ("numpy_default", "shared1"), ("shared1", "seed1")]

COLUMN_LABELS = {
    "tpep_pickup_datetime": "pickup time", "tpep_dropoff_datetime": "dropoff time", "passenger_count": "passenger count",
    "trip_distance": "trip distance", "RatecodeID": "rate code", "store_and_fwd_flag": "store-and-forward flag",
    "PULocationID": "pickup zone", "DOLocationID": "dropoff zone", "payment_type": "payment type", "fare_amount": "fare",
    "extra": "extra", "mta_tax": "MTA tax", "tip_amount": "tip", "tolls_amount": "tolls",
    "improvement_surcharge": "improvement surcharge", "total_amount": "total amount",
}

# The saved example on the first screen and the claims that print its ranks.
EXAMPLE = {"group": ["tpep_pickup_datetime", "extra"], "rank_claim": "C8", "score_claim": "C9",
           "ranks": {"file": ["91", "91", "92"], "shared1": [["8"], ["9"], ["11", "12"]], "seed1": ["2", "1", "1"]}}


def sha256(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def check_validations():
    names = sorted(f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json"))
    assert names, "no validation results"
    for name in names:
        rec = load(f"results/{name}")
        assert rec["passed"] is True, f"{name} did not pass"
        assert rec["corruption_tests"] and all(t["rejected"] for t in rec["corruption_tests"]), f"{name}: a corruption test was not rejected"
        for rel, digest in rec["inputs"].items():
            assert sha256(rel) == digest, f"{rel} changed after {name}"
    return load(VALIDATION)


def ranks_of(scores):
    order = sorted(range(len(scores)), key=lambda i: (-scores[i], i))
    ranks = [0] * len(scores)
    for position, index in enumerate(order, start=1):
        ranks[index] = position
    return ranks


def top30_of(scores):
    ranks = ranks_of(scores)
    return sorted(i for i, r in enumerate(ranks) if r <= 30)


def project():
    validation = check_validations()
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    site_claims = [claims[k] for k in sorted(claims, key=lambda k: (k[0], int(k[1:]))) if k.startswith("C")]
    diagnostic = load(DIAGNOSTIC)

    months, dimensions, group_keys = {}, None, None
    for month in MONTHS:
        rel = f"{RUN}/{month}/month.json"
        assert rel in validation["inputs"], f"{rel} is not covered by the validation"
        assert diagnostic["inputs"][rel] == validation["inputs"][rel], f"diagnostic read a different {rel}"
        m = load(rel)
        if dimensions is None:
            dimensions, group_keys = m["dimensions"], [tuple(k) for k in m["group_keys"]]
        assert m["dimensions"] == dimensions and [tuple(k) for k in m["group_keys"]] == group_keys, f"{month}: columns or groups differ"
        index = {k: i for i, k in enumerate(group_keys)}
        rules = {}
        for rule, _, _ in RULES:
            scores = m["group_scores"][rule]
            top = top30_of(scores)
            assert top == sorted(index[tuple(k)] for k in m["top30"][rule]), f"{month} {rule}: recomputed top 30 differs from month.json"
            if rule in FAMILIES:
                for arm in m[FAMILIES[rule]]:
                    assert top30_of(m["group_scores"][arm]) == top, f"{month}: {arm} gives a different top 30 than {rule}"
            rules[rule] = {"top30": top, "ranks": ranks_of(scores)}
        assert rules["pickup"]["top30"] == rules["file"]["top30"], f"{month}: pickup and file top 30 differ, so the C15 binding fails"

        pairs = {}
        for (a, b), claim_ids in PAIR_CLAIMS.items():
            count = len(set(rules[a]["top30"]) - set(rules[b]["top30"]))
            assert count == diagnostic["months"][month]["top30_missing"][a][b], f"{month} {a}/{b}: count differs from the diagnostic"
            allowed = {v for cid in claim_ids for v in claims[cid]["display_values"]}
            assert str(count) in allowed, f"{month} {a}/{b}: {count} is not a display value of {claim_ids}"
            pairs[f"{a}|{b}"] = {"count": str(count), "claims": claim_ids}

        diag = diagnostic["months"][month]["file_vs_shared1"]
        entered = sorted(index[tuple(dimensions.index(c) for c in g)] for g in diag["entered"])
        left = sorted(index[tuple(dimensions.index(c) for c in g)] for g in diag["left"])
        # The diagnostic reads the change from the shared random order to file order.
        assert entered == sorted(set(rules["file"]["top30"]) - set(rules["shared1"]["top30"])), f"{month}: entered list differs"
        assert left == sorted(set(rules["shared1"]["top30"]) - set(rules["file"]["top30"])), f"{month}: left list differs"

        months[month] = {"label": MONTH_LABELS[month], "source": rel, "source_sha256": validation["inputs"][rel],
                         "heavy_tie": sorted(m["heavy_tie_dimensions"]), "rules": rules, "pairs": pairs}

    ex_index = group_keys.index(tuple(dimensions.index(c) for c in EXAMPLE["group"]))
    for i, month in enumerate(MONTHS):
        r = months[month]["rules"]
        assert str(r["file"]["ranks"][ex_index]) == EXAMPLE["ranks"]["file"][i], f"{month}: example file rank"
        assert str(r["shared1"]["ranks"][ex_index]) in EXAMPLE["ranks"]["shared1"][i], f"{month}: example shared rank"
        assert str(r["seed1"]["ranks"][ex_index]) == EXAMPLE["ranks"]["seed1"][i], f"{month}: example stream rank"
    for values in (EXAMPLE["ranks"]["file"], EXAMPLE["ranks"]["seed1"]):
        assert set(values) <= set(claims[EXAMPLE["rank_claim"]]["display_values"])
    assert {v for vs in EXAMPLE["ranks"]["shared1"] for v in vs} <= set(claims[EXAMPLE["rank_claim"]]["display_values"])

    data = {
        "schema": 1,
        "package_version": PACKAGE_VERSION,
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in site_claims],
        "columns": [{"field": d, "label": COLUMN_LABELS[d]} for d in dimensions],
        "groups": [list(k) for k in group_keys],
        "rules": [{"id": r, "label": label, "detail": detail} for r, label, detail in RULES],
        "months": months,
        "month_order": MONTHS,
        "playback": [f"{a}|{b}" for a, b in PLAYBACK],
        "example": {"group": ex_index, "rank_claim": EXAMPLE["rank_claim"], "score_claim": EXAMPLE["score_claim"]},
        "provenance": {
            "validation": {"path": VALIDATION, "sha256": sha256(VALIDATION), "passed": validation["passed"],
                           "checks": len(validation["checks"]), "corruption_tests": len(validation["corruption_tests"])},
            "claims": {"path": "claims.json", "sha256": sha256("claims.json")},
            "analysis": {"path": f"{RUN}/analysis.json", "sha256": sha256(f"{RUN}/analysis.json")},
            "diagnostic": {"path": DIAGNOSTIC, "sha256": sha256(DIAGNOSTIC), "label": diagnostic["label"]},
        },
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), data["data_sha256"])


if __name__ == "__main__":
    project()
