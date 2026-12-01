"""Check the built pages in dist/: claims, numbers, links, noindex and the footer lines. Exit 1 on any problem.

This repeats the toolkit's claims scan without needing the toolkit, so the source archive can be checked alone.
"""
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))
DIST = os.path.join(HERE, "..", "dist")
ALLOW = os.path.join(HERE, "..", "claims-allow.txt")
NUMBER = re.compile(r"(?<![\w.#-])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%)?(?![\w-])")
FOOTER = ["Built by Harsh Kashyap.", "not affiliated with or endorsed by its authors."]


def tokens(text):
    return [m.group(1).replace(",", "") + (f".{m.group(2)}" if m.group(2) else "") for m in NUMBER.finditer(text)]


def visible(raw):
    raw = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?is)<!--.*?-->", " ", raw)
    return html.unescape(re.sub(r"<[^>]+>", " ", raw))


class Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.claims, self._claim, self._buf = set(), [], [], None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if key in a:
                self.links.append((tag, a[key]))
        if "data-claim" in a:
            self._claim, self._buf = a["data-claim"], []

    def handle_data(self, data):
        if self._claim:
            self._buf.append(data)

    def handle_endtag(self, tag):
        if self._claim:
            self.claims.append((self._claim, "".join(self._buf)))
            self._claim = None


def main():
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    backed = {t for c in claims.values() for v in c["display_values"] for t in tokens(v)}
    if os.path.exists(ALLOW):
        backed |= {line.strip() for line in open(ALLOW) if line.strip() and not line.startswith("#")}
    for name in ("index.html", "404.html", "data.json"):
        if not os.path.exists(os.path.join(DIST, name)):
            problems.append(f"dist/{name} missing")
    pages = [f for f in os.listdir(DIST) if f.endswith(".html")] if os.path.isdir(DIST) else []
    for page in pages:
        raw = open(os.path.join(DIST, page), encoding="utf-8").read()
        if '<meta name="robots" content="noindex">' not in raw:
            problems.append(f"{page}: no noindex meta")
        for line in FOOTER:
            if line not in html.unescape(raw):
                problems.append(f"{page}: footer line missing: {line}")
        for tok in tokens(visible(raw)):
            if tok not in backed:
                problems.append(f"{page}: number {tok} is not a claims.json display value or on the allow list")
        c = Collect()
        c.feed(raw)
        for tag, url in c.links:
            if url.startswith("#"):
                if url[1:] and url[1:] not in c.ids:
                    problems.append(f"{page}: anchor {url} has no target")
            elif url.startswith("/") and not url.startswith("//"):
                problems.append(f"{page}: absolute path {url} breaks under a base path")
            elif not re.match(r"(https?:|\./|[\w.-]+/|[\w.-]+\.\w+$)", url):
                problems.append(f"{page}: unexpected link {url}")
        for cid, text in c.claims:
            if cid not in claims:
                problems.append(f"{page}: unknown claim {cid}")
            elif text != claims[cid]["text"]:
                problems.append(f"{page}: claim {cid} text differs from claims.json")
        if page == "index.html":
            shown = {cid for cid, _ in c.claims}
            missing = sorted({k for k in claims if k.startswith("C")} - shown, key=lambda k: int(k[1:]))
            if missing:
                problems.append(f"index.html: claims never shown: {missing}")
    for p in problems:
        print("FAIL", p)
    print("site check", "FAIL" if problems else "PASS", f"({len(pages)} pages)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
