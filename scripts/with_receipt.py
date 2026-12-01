"""Run one command and keep a gzip receipt: command, return code, stdout, stderr, seconds, input hashes.

Usage: with_receipt.py RECEIPT.json.gz [--input PATH ...] -- COMMAND ...
The receipt file must not exist yet.
"""
import gzip
import hashlib
import json
import os
import subprocess
import sys
import time


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def main(argv):
    sep = argv.index("--")
    receipt_path, opts, cmd = argv[0], argv[1:sep], argv[sep + 1:]
    inputs = [opts[i + 1] for i, o in enumerate(opts) if o == "--input"]
    os.makedirs(os.path.dirname(os.path.abspath(receipt_path)), exist_ok=True)
    with open(receipt_path, "xb") as raw:
        started = time.time()
        proc = subprocess.run(cmd, capture_output=True, text=True)
        receipt = {"cmd": cmd, "cwd": os.getcwd(), "returncode": proc.returncode, "timed_out": False,
                   "seconds": round(time.time() - started, 3), "stdout": proc.stdout, "stderr": proc.stderr,
                   "env_names": sorted(os.environ), "input_sha256": {p: sha256(p) for p in inputs}}
        with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as gz:
            gz.write(json.dumps(receipt).encode())
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
