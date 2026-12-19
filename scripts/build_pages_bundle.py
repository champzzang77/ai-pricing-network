#!/usr/bin/env python3
"""Assemble the static GitHub Pages artifact in _site/.

Copies the root hub (index.html, llms.txt, .nojekyll), the three generated
sites/ trees, api/, data/ and mcp/ into a clean _site/ directory that
actions/upload-pages-artifact publishes.

The output is deterministic and contains no build tooling, git metadata,
tests, screenshots, or Python caches.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

INCLUDE_FILES = ["index.html", "llms.txt", ".nojekyll", "README.md"]
INCLUDE_DIRS = ["sites", "api", "data", "mcp"]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def assemble(root: Path = ROOT, out: Path = OUT) -> dict:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    missing: list[str] = []
    for name in INCLUDE_FILES:
        src = root / name
        if src.exists():
            shutil.copy2(src, out / name)
        else:
            missing.append(name)
    for name in INCLUDE_DIRS:
        src = root / name
        if src.exists():
            shutil.copytree(src, out / name, ignore=IGNORE)
        else:
            missing.append(name)
    (out / ".nojekyll").touch()
    files = [p for p in out.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    return {
        "out": str(out),
        "files": len(files),
        "bytes": total,
        "missing": missing,
    }


def main() -> int:
    result = assemble()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["missing"]:
        print(f"[ERROR] missing required bundle inputs: {result['missing']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
