"""Download the three evaluation months named in PROTOCOL.md and pin their sha256, once, after the seal.

Run outside the network-denied sandbox. Refuses to start without a matching seal or when the pin file exists.
A month that still fails after three tries, will not open as parquet or lacks a study column is pinned as
failed. No other month replaces it, and the runners refuse to score it.
"""
import http.client
import json
import os
import sys
import time
import urllib.request

import pyarrow.parquet as pq

from common import PKG, write_json
from sealed import EVAL_PINS, require_seal, sha256
from tiebin.data import DIMENSIONS

MONTHS = ("2019-04", "2019-07", "2019-10")
URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_{}.parquet"
CACHE = os.path.join("..", "..", "cache", "tlc")
TRIES = 3


def download(url, path):
    """Stream into path.part, then link it into place, so a partial file never sits under the final name."""
    part = path + ".part"
    with urllib.request.urlopen(url, timeout=120) as resp, open(part, "wb") as out:
        last_modified = resp.headers.get("Last-Modified")
        while block := resp.read(1 << 20):
            out.write(block)
    os.link(part, path)
    os.unlink(part)
    return last_modified


def fetch(month, pkg=PKG, tries=TRIES, wait=30):
    rel = os.path.join(CACHE, f"yellow_tripdata_{month}.parquet")
    path = os.path.normpath(os.path.join(pkg, rel))
    url = URL.format(month)
    errors, last_modified, downloaded = [], None, False
    while not os.path.exists(path) and len(errors) < tries:
        try:
            last_modified, downloaded = download(url, path), True
        except (OSError, http.client.HTTPException) as exc:
            errors.append(f"{type(exc).__name__}: {exc}")
            if len(errors) < tries:
                time.sleep(wait)
    if not os.path.exists(path):
        return {"url": url, "failed": errors}
    try:
        names = set(pq.read_schema(path).names)
    except (OSError, ValueError) as exc:
        return {"url": url, "failed": [f"unreadable parquet: {exc}"], "sha256_unpinned": sha256(path)}
    missing = sorted(set(DIMENSIONS) - names)
    if missing:
        return {"url": url, "failed": [f"missing study columns: {missing}"], "sha256_unpinned": sha256(path)}
    return {"url": url, "path": rel, "bytes": os.path.getsize(path), "sha256": sha256(path),
            "last_modified": last_modified, "downloaded_now": downloaded, "role": "evaluation cohort"}


def main():
    require_seal()
    pins_path = os.path.join(PKG, EVAL_PINS)
    if os.path.exists(pins_path):
        raise SystemExit(f"refusing to run: {pins_path} exists")
    pins = {}
    for month in MONTHS:
        pins[month] = fetch(month)
        print(json.dumps({month: pins[month]}))
    os.makedirs(os.path.dirname(pins_path), exist_ok=True)
    write_json(pins_path, pins)
    return 0 if all("sha256" in p for p in pins.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
