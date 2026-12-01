"""Check a comparison file downloaded from the site against the saved results it came from.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder or anywhere)

It recomputes both top 30 lists from the month's month.json, which the separate validation covers,
and fails on any difference in the lists, the entered and left groups, the printed count, the claim
ids, the source hash or the data hash of the site build.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RULES = {"file", "pickup", "numpy_default", "shared1", "seed1"}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def top30(scores):
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    return set(order[:30])


def check(export):
    problems = []
    need = ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "month", "rule_a", "rule_b",
            "top30_a", "top30_b", "entered", "left", "changed_count", "source")
    missing = [k for k in need if k not in export]
    if missing:
        return [f"missing fields: {missing}"]
    if export["schema"] != 1:
        problems.append("schema is not 1")

    site = next((p for p in (os.path.join(PKG, "website", "dist", "data.json"), os.path.join(PKG, "website", "public", "data.json")) if os.path.exists(p)), None)
    if not site:
        return problems + ["no site data.json to compare with"]
    data = json.load(open(site))
    if export["data_sha256"] != data["data_sha256"] or export["package_version"] != data["package_version"]:
        problems.append("data_sha256 or package_version does not match the site build")

    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    unknown = [c for c in export["claim_ids"] if c not in claims]
    if unknown or not export["claim_ids"]:
        problems.append(f"unknown or empty claim ids: {unknown}")

    a, b, month = export["rule_a"], export["rule_b"], export["month"]
    if a not in RULES or b not in RULES or a == b:
        return problems + [f"rules must be two different ones of {sorted(RULES)}"]
    src = export["source"]
    if src.get("path") != f"results/extension/run-001/{month}/month.json":
        return problems + [f"source path {src.get('path')} is not the month's month.json"]
    path = os.path.join(PKG, src["path"])
    if not os.path.exists(path) or sha(path) != src.get("sha256"):
        return problems + ["source month.json is missing or its sha256 differs"]
    m = json.load(open(path))
    fields = m["dimensions"]
    keys = [tuple(k) for k in m["group_keys"]]
    name = lambda i: [fields[keys[i][0]], fields[keys[i][1]]]
    ta, tb = top30(m["group_scores"][a]), top30(m["group_scores"][b])
    for label, got, want in (("top30_a", export["top30_a"], ta), ("top30_b", export["top30_b"], tb),
                             ("entered", export["entered"], tb - ta), ("left", export["left"], ta - tb)):
        if sorted(map(tuple, got)) != sorted(tuple(name(i)) for i in want):
            problems.append(f"{label} differs from the recomputed list")
    if export["changed_count"] != str(len(ta - tb)):
        problems.append(f"changed_count {export['changed_count']} != {len(ta - tb)}")
    pair = data["months"][month]["pairs"].get(f"{a}|{b}") or data["months"][month]["pairs"].get(f"{b}|{a}")
    if not pair or not set(pair["claims"]) <= set(export["claim_ids"]):
        problems.append("the claims bound to this count are not listed in claim_ids")
    elif export["changed_count"] not in {v for cid in pair["claims"] for v in claims[cid]["display_values"]}:
        problems.append("changed_count is not a display value of its claims")

    group = export.get("group")
    if group:
        g = keys.index(tuple(fields.index(f) for f in group["fields"]))
        for rule, inside in group["in_top30"].items():
            if inside != (g in top30(m["group_scores"][rule])):
                problems.append(f"group membership under {rule} is wrong")
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    export = json.load(open(sys.argv[1]))
    problems = check(export)
    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"export ok: {export['month']} {export['rule_a']} against {export['rule_b']}, {export['changed_count']} of 30 changed, claims {', '.join(export['claim_ids'])}")


if __name__ == "__main__":
    main()
