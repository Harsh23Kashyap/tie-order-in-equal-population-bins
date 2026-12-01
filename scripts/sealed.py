"""Refuse to run sealed-protocol steps unless results/freeze.json still matches every file it covers."""
import hashlib
import json
import os
import sys

from common import PKG

TOOLKIT = os.path.normpath(os.path.join(PKG, "..", "..", "toolkit"))
EVAL_PINS = os.path.join("results", "extension", "inputs-eval.json")


def require_seal(pkg=PKG, toolkit=TOOLKIT):
    sys.path.insert(0, toolkit)
    from prt.integrity import check_seal

    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("refusing to run: no results/freeze.json, the protocol is not sealed")
    problems = check_seal(pkg)
    if problems:
        raise SystemExit("refusing to run: seal mismatch: " + "; ".join(problems))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def eval_input(month, pkg=PKG):
    """Path of a pinned evaluation month after checking its sha256 against the write-once pin file."""
    with open(os.path.join(pkg, EVAL_PINS)) as f:
        spec = json.load(f).get(month, {})
    if "sha256" not in spec:
        raise SystemExit(f"refusing to run: {month} has no pin: {spec.get('failed', 'not in the pin file')}")
    path = os.path.normpath(os.path.join(pkg, spec["path"]))
    if sha256(path) != spec["sha256"]:
        raise SystemExit(f"refusing to run: input hash mismatch for {path}")
    return path, spec
