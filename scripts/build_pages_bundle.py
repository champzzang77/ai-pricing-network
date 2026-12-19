#!/usr/bin/env python3
"""Assemble the static GitHub Pages artifact in _site/.

Copies the root hub (index.html, llms.txt, .nojekyll), the three generated
sites/ trees, api/, data/ and mcp/ into a clean _site/ directory that
actions/upload-pages-artifact publishes.

The output is deterministic and contains no build tooling, git metadata,
tests, screenshots, or Python caches.

It also verifies that the GPU rates site ships live verified data
(data/gpu_rates.json + sites/gpu-rates/data.json with rates_collected > 0 and
status=verified on every row); a placeholder/empty GPU dataset fails the build.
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


def check_gpu_rates(root: Path) -> dict:
    """Validate that the GPU rates dataset is live, verified data (not placeholders)."""
    errors: list[str] = []
    src = root / "data" / "gpu_rates.json"
    site_data = root / "sites" / "gpu-rates" / "data.json"
    for path in (src, site_data):
        if not path.exists():
            errors.append(f"missing {path.relative_to(root)}")
    if errors:
        return {"ok": False, "errors": errors}
    doc = json.loads(src.read_text(encoding="utf-8"))
    site = json.loads(site_data.read_text(encoding="utf-8"))
    rates = doc.get("rates") or []
    if not rates:
        errors.append("data/gpu_rates.json has no rates")
    if doc.get("status", {}).get("collection_status") != "live":
        errors.append("data/gpu_rates.json collection_status is not 'live'")
    for r in rates:
        if r.get("status") != "verified":
            errors.append(f"row {r.get('row_id')} status != verified")
        if not r.get("source_url"):
            errors.append(f"row {r.get('row_id')} missing source_url")
        if not (r.get("fetched_at") or r.get("collected_at")):
            errors.append(f"row {r.get('row_id')} missing fetched_at/collected_at")
        if r.get("price_per_gpu_hour_usd") is None:
            errors.append(f"row {r.get('row_id')} missing price_per_gpu_hour_usd")
    if site.get("status", {}).get("collection_status") != "live":
        errors.append("sites/gpu-rates/data.json collection_status is not 'live'")
    if len(site.get("rates") or []) != len(rates):
        errors.append("sites/gpu-rates/data.json rates count differs from data/gpu_rates.json")
    html_path = root / "sites" / "gpu-rates" / "index.html"
    if html_path.exists():
        html_text = html_path.read_text(encoding="utf-8")
        if "PLACEHOLDER — NOT COLLECTED" in html_text.upper():
            errors.append("sites/gpu-rates/index.html still contains the placeholder banner")
        if "LIVE DATA" not in html_text:
            errors.append("sites/gpu-rates/index.html does not show LIVE DATA")
    return {
        "ok": not errors,
        "rates_collected": len(rates),
        "providers_collected": len({r.get("provider") for r in rates}),
        "collected_at": doc.get("generated_at"),
        "errors": errors,
    }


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
        "gpu_rates": check_gpu_rates(out),
    }


def main() -> int:
    result = assemble()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["missing"]:
        print(f"[ERROR] missing required bundle inputs: {result['missing']}", file=sys.stderr)
        return 1
    if not result["gpu_rates"]["ok"]:
        print(f"[ERROR] GPU rates dataset is not live verified data: {result['gpu_rates']['errors']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
