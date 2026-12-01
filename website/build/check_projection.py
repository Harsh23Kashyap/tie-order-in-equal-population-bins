"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference.

Written separately from project_data.py: it recomputes ranks, top 30 sets and counts from month.json
instead of trusting the projection, and checks every number the page can print against claims.json.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
DIST = os.path.join(HERE, "..", "dist", "data.json")
ALLOW = os.path.join(HERE, "..", "claims-allow.txt")
NUMBER = re.compile(r"(?<![\w.#-])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%)?(?![\w-])")


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def tokens(text):
    return [m.group(1).replace(",", "") + (f".{m.group(2)}" if m.group(2) else "") for m in NUMBER.finditer(text)]


def main():
    problems = []
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in load("claims.json")["claims"]}
    allowed_extra = set()
    if os.path.exists(ALLOW):
        allowed_extra = {line.strip() for line in open(ALLOW) if line.strip() and not line.startswith("#")}

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")

    shown = {c["id"] for c in data["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "label", "evidence", "display_values"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")
        for tok in tokens(c["text"]):
            if tok not in {t for v in src["display_values"] for t in tokens(v)}:
                problems.append(f"claim {c['id']}: number {tok} is not among its display values")
    if shown != {k for k in claims if k.startswith("C")}:
        problems.append("the site claim set is not every C claim in claims.json")

    validation = load("results/extension-validation.json")
    if not validation["passed"] or not all(t["rejected"] for t in validation["corruption_tests"]):
        problems.append("validation did not pass")
    for key, rec in data["provenance"].items():
        if sha(rec["path"]) != rec["sha256"]:
            problems.append(f"provenance {key}: {rec['path']} hash differs")

    groups = [tuple(g) for g in data["groups"]]
    for month in data["month_order"]:
        p = data["months"][month]
        rel = p["source"]
        if sha(rel) != p["source_sha256"] or validation["inputs"].get(rel) != p["source_sha256"]:
            problems.append(f"{month}: source hash differs from the file or from the validation inputs")
        m = load(rel)
        if [c["field"] for c in data["columns"]] != m["dimensions"]:
            problems.append(f"{month}: columns differ")
        if [tuple(k) for k in m["group_keys"]] != groups:
            problems.append(f"{month}: groups differ")
        if p["heavy_tie"] != sorted(m["heavy_tie_dimensions"]):
            problems.append(f"{month}: heavy-tie columns differ")
        for rule, rec in p["rules"].items():
            scores = m["group_scores"][rule]
            order = sorted(range(len(scores)), key=lambda i: -scores[i])
            ranks = [0] * len(scores)
            for pos, i in enumerate(order, start=1):
                ranks[i] = pos
            if rec["ranks"] != ranks:
                problems.append(f"{month} {rule}: ranks differ")
            listed = sorted(groups.index(tuple(k)) for k in m["top30"][rule])
            if rec["top30"] != listed:
                problems.append(f"{month} {rule}: top 30 differs from month.json")
        for key, pair in p["pairs"].items():
            a, b = key.split("|")
            count = len(set(p["rules"][a]["top30"]) - set(p["rules"][b]["top30"]))
            if pair["count"] != str(count):
                problems.append(f"{month} {key}: count {pair['count']} != recomputed {count}")
            values = {v for cid in pair["claims"] for v in claims[cid]["display_values"]}
            if pair["count"] not in values:
                problems.append(f"{month} {key}: {pair['count']} is not a display value of {pair['claims']}")

    # Every other string the page prints from data.json (labels, details) must carry no unbacked number.
    backed = {t for c in claims.values() for v in c["display_values"] for t in tokens(v)} | allowed_extra
    texts = [r["label"] for r in data["rules"]] + [r["detail"] for r in data["rules"]]
    texts += [c["label"] for c in data["columns"]] + [data["months"][m]["label"] for m in data["month_order"]]
    for text in texts:
        for tok in tokens(text):
            if tok not in backed:
                problems.append(f"label '{text}': number {tok} is not backed by a claim or the allow list")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['month_order'])} months)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
