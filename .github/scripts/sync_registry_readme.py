#!/usr/bin/env python3
"""Refresh the registry-version column in README.md, not the submodule pins."""
import argparse
import json
import os
import time
import re
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

START, END = "<!-- registry-status:start -->\n", "\n<!-- registry-status:end -->"
STABLE = re.compile(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\Z")
SOURCES = {
    "dart_local_ai": ("pub", "https://pub.dev/api/packages/dart_local_ai"),
    "flutter_local_ai": ("pub", "https://pub.dev/api/packages/flutter_local_ai"),
    "rust_local_ai": ("crates", "https://index.crates.io/ru/st/rust_local_ai"),
    "python_local_ai": ("pypi", "https://pypi.org/pypi/python-local-ai/json"),
    "typescript_local_ai": ("npm", "https://registry.npmjs.org/typescript_local_ai"),
}
OPTIONAL = {"dart_local_ai", "typescript_local_ai"}


def version_key(version):
    return tuple(map(int, version.split(".")))


def stable_latest(kind, raw):
    if kind == "crates":
        rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
        options = [x["vers"] for x in rows if not x["yanked"]]
    else:
        data = json.loads(raw)
        if kind == "pub":
            options = [x["version"] for x in data["versions"] if not x.get("retracted", False)]
        elif kind == "pypi":
            options = [v for v, files in data["releases"].items()
                       if any(not f.get("yanked", False) for f in files)]
        else:
            # Honor npm's dist-tag rather than picking a release from another channel.
            options = [data["dist-tags"]["latest"]] if "latest" in data["dist-tags"] else []
    return max((v for v in options if STABLE.fullmatch(v)), key=version_key, default=None)


def fetch_version(name):
    kind, url = SOURCES[name]
    request = Request(url, headers={"User-Agent": "universal-local-ai-registry-sync"})
    try:
        with urlopen(request, timeout=20) as response:
            return stable_latest(kind, response.read())
    except HTTPError as exc:
        if exc.code == 404 and name in OPTIONAL:
            return None
        raise


def refresh(text, lookup=fetch_version):
    before, remainder = text.split(START)
    table, after = remainder.split(END)
    lines = table.splitlines()
    seen = set()
    for i, line in enumerate(lines):
        cols = line.split("|")
        if len(cols) != 6 or not cols[2].strip().startswith(chr(96)):
            continue
        name = cols[2].strip().strip(chr(96))
        if name not in SOURCES or name in seen:
            raise ValueError(f"Unexpected or duplicate registry row: {name}")
        seen.add(name)
        current = cols[4].strip()
        latest = lookup(name)
        if current not in {"Prepared", "Planned"} and not STABLE.fullmatch(current):
            raise ValueError(f"Unexpected README version for {name}: {current}")
        if latest and not STABLE.fullmatch(latest):
            raise ValueError(f"Unstable version returned for {name}: {latest}")
        if latest and (not STABLE.fullmatch(current) or version_key(latest) > version_key(current)):
            cols[4] = f" {latest} "
            lines[i] = "|".join(cols)
        print(f"{name}: {current} -> {cols[4].strip()} (registry: {latest or 'no stable version'})")
    if seen != SOURCES.keys():
        raise ValueError(f"Missing registry rows: {SOURCES.keys() - seen}")
    return before + START + "\n".join(lines) + END + after


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    readme = Path(__file__).resolve().parents[2] / "README.md"
    current = readme.read_text(encoding="utf-8")
    source = os.environ.get("RELEASE_SOURCE", "")
    minimum = os.environ.get("RELEASE_VERSION", "")
    if source or minimum:
        owner, _, package = source.partition("/")
        if owner != "kekko7072" or package not in SOURCES or not STABLE.fullmatch(minimum):
            raise ValueError("Invalid package release event")
        for attempt in range(6):
            latest = fetch_version(package)
            if latest and version_key(latest) >= version_key(minimum):
                break
            if attempt < 5:
                time.sleep(20)
        else:
            raise RuntimeError("Release is not yet visible in the registry; scheduled sync will retry")
    refreshed = refresh(current)
    if args.write and refreshed != current:
        readme.write_text(refreshed, encoding="utf-8")


if __name__ == "__main__":
    main()
