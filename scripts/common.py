"""Shared helpers for the run scripts: pinned input lookup, write-once outputs, JSONL progress."""
import hashlib
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))


def pinned_input(name):
    with open(os.path.join(PKG, "environment", "inputs.json")) as f:
        spec = json.load(f)[name]
    path = os.path.normpath(os.path.join(PKG, spec["path"]))
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    if h.hexdigest() != spec["sha256"]:
        raise SystemExit(f"input hash mismatch for {path}")
    return path, spec


def new_run_dir(path):
    """Refuse to reuse a run directory; first outputs are never overwritten."""
    os.makedirs(path, exist_ok=False)
    return path


def write_json(path, obj):
    with open(path, "x") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


class Progress:
    def __init__(self, path):
        self.path = path
        self.t0 = time.time()

    def log(self, **record):
        record["t"] = round(time.time() - self.t0, 3)
        with open(self.path, "a") as f:
            f.write(json.dumps(record) + "\n")
