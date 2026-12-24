#!/usr/bin/env python3
"""Search Typst Universe and vendor packages into this skill (offline, version-pinned).

  typst-packages.py search letter            # names (+ description when the index is reachable)
  typst-packages.py fetch letterloom 3.0.2   # -> assets/typst/packages/preview/letterloom/3.0.2
  typst-packages.py list                     # vendored packages

Search uses packages.typst.org's index; if that is blocked it falls back to the
typst/packages GitHub repo listing (names only). Fetch always uses GitHub raw files.
Compile with --package-cache-path assets/typst/packages so @preview imports resolve locally.
"""

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "assets" / "typst" / "packages" / "preview"
INDEX = "https://packages.typst.org/preview/index.json"
API = "https://api.github.com/repos/typst/packages"
RAW = "https://raw.githubusercontent.com/typst/packages/main"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "md-to-pdf"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def search(term: str) -> None:
    term = term.lower()
    try:
        idx = json.loads(get(INDEX))
        latest = {}
        for p in idx:
            latest[p["name"]] = p
        for name, p in sorted(latest.items()):
            text = " ".join([name, p.get("description", ""), " ".join(p.get("keywords", []))])
            if term in text.lower():
                print(f"{name} {p['version']}  {p.get('description', '')}")
        return
    except Exception as e:  # blocked network, etc.
        print(f"(index unreachable: {e}; falling back to GitHub names)", file=sys.stderr)
    tree = json.loads(get(f"{API}/git/trees/main?recursive=1"))["tree"]
    names = sorted({t["path"].split("/")[2] for t in tree if t["path"].count("/") == 2
                    and t["path"].startswith("packages/preview/")})
    for n in names:
        if term in n.lower():
            print(n)


def fetch(name: str, version: str) -> None:
    prefix = f"packages/preview/{name}/{version}/"
    tree = json.loads(get(f"{API}/git/trees/main?recursive=1"))["tree"]
    files = [t["path"] for t in tree if t["type"] == "blob" and t["path"].startswith(prefix)]
    if not files:
        sys.exit(f"not found: {name} {version}")
    dest = ROOT / name / version
    for f in files:
        rel = f[len(prefix):]
        if rel.startswith(("docs/", "tests/")) or rel.endswith((".pdf", ".png", ".svg")):
            continue  # docs/thumbnails not needed to compile
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(get(f"{RAW}/{f}"))
    print(f"vendored {name} {version} -> {dest}")


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "search":
        search(argv[1])
    elif len(argv) == 3 and argv[0] == "fetch":
        fetch(argv[1], argv[2])
    elif argv[:1] == ["list"]:
        for p in sorted(ROOT.glob("*/*")):
            print(f"{p.parent.name} {p.name}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main(sys.argv[1:])
