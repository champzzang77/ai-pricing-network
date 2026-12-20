#!/usr/bin/env python3
"""Assemble the static GitHub Pages artifact in _site/.

Copies the root hub (index.html, llms.txt, .nojekyll, robots.txt, sitemap.xml),
the three generated sites/ trees, api/, data/ and mcp/ into a clean _site/
directory that actions/upload-pages-artifact publishes.

The output is deterministic and contains no build tooling, git metadata,
tests, screenshots, or Python caches.

It also verifies that the GPU rates site ships live verified data
(data/gpu_rates.json + sites/gpu-rates/data.json with rates_collected > 0 and
status=verified on every row); a placeholder/empty GPU dataset fails the build.

It also verifies the SEO/discovery layer: robots.txt, sitemap.xml (absolute
URLs + UTC lastmod), canonical/Open Graph/Twitter meta tags, JSON-LD
(WebSite + Organization on the hub, Dataset on each data site), CSV exports,
and that no analytics script is shipped while config/analytics.json is disabled.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import build_sites as bs  # noqa: E402

INCLUDE_FILES = ["index.html", "llms.txt", ".nojekyll", "README.md", "robots.txt", "sitemap.xml"]
INCLUDE_DIRS = ["sites", "api", "data", "mcp"]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

SITE_ORDER = ["llm-pricing", "free-tiers", "gpu-rates"]
BASE_URL = "https://champzzang77.github.io/ai-pricing-network"
ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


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


def _extract_meta(html_text: str) -> dict[tuple[str, str], str]:
    out: dict[tuple[str, str], str] = {}
    for attrs in re.findall(r"<meta\s+([^>]+)>", html_text):
        content = re.search(r'content="([^"]*)"', attrs)
        if not content:
            continue
        name = re.search(r'name="([^"]+)"', attrs)
        prop = re.search(r'property="([^"]+)"', attrs)
        if name:
            out[("name", name.group(1))] = content.group(1)
        if prop:
            out[("property", prop.group(1))] = content.group(1)
    return out


def _extract_json_ld(html_text: str) -> list:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html_text, re.S)
    parsed = []
    for b in blocks:
        parsed.append(json.loads(b))
    return parsed


def check_seo(bundle: Path, analytics_cfg: dict | None = None) -> dict:
    """Validate robots.txt, sitemap.xml, head metadata, JSON-LD, CSV exports, analytics-off."""
    errors: list[str] = []
    robots_path = bundle / "robots.txt"
    sitemap_path = bundle / "sitemap.xml"
    if not robots_path.exists():
        errors.append("missing robots.txt")
    else:
        robots = robots_path.read_text(encoding="utf-8")
        if "User-agent: *" not in robots or "Allow: /" not in robots:
            errors.append("robots.txt missing User-agent: * / Allow: /")
        if f"Sitemap: {BASE_URL}/sitemap.xml" not in robots:
            errors.append("robots.txt missing Sitemap directive")
        for ua in ["GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot"]:
            if f"User-agent: {ua}" not in robots:
                errors.append(f"robots.txt missing explicit AI crawler allow: {ua}")
    sitemap_urls: list[str] = []
    if not sitemap_path.exists():
        errors.append("missing sitemap.xml")
    else:
        try:
            tree = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
        except ET.ParseError as exc:
            errors.append(f"sitemap.xml is not valid XML: {exc}")
            tree = None
        if tree is not None:
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            for url_el in tree.findall("sm:url", ns):
                loc = (url_el.findtext("sm:loc", default="", namespaces=ns) or "").strip()
                lastmod = (url_el.findtext("sm:lastmod", default="", namespaces=ns) or "").strip()
                if not loc.startswith(BASE_URL + "/"):
                    errors.append(f"sitemap loc is not an absolute site URL: {loc!r}")
                if not ISO_UTC_RE.match(lastmod):
                    errors.append(f"sitemap lastmod is not ISO UTC for {loc}: {lastmod!r}")
                sitemap_urls.append(loc)
            required = [
                BASE_URL + "/",
                BASE_URL + "/llms.txt",
                BASE_URL + "/api/network.json",
                BASE_URL + "/api/schema.json",
            ]
            for slug in SITE_ORDER:
                s = f"{BASE_URL}/sites/{slug}/"
                required += [s, s + "index.md", s + "llms.txt", s + "data.json"]
            for req in required:
                if req not in sitemap_urls:
                    errors.append(f"sitemap.xml missing required URL: {req}")

    if analytics_cfg is None:
        analytics_cfg = json.loads((ROOT / "config" / "analytics.json").read_text(encoding="utf-8"))
    analytics_script = bs.analytics_script_html(analytics_cfg)
    analytics_enabled = analytics_script != ""

    pages = {"hub": bundle / "index.html"}
    for slug in SITE_ORDER:
        pages[slug] = bundle / "sites" / slug / "index.html"
    descriptions: list[str] = []
    for name, path in pages.items():
        if not path.exists():
            errors.append(f"missing page {name}: {path}")
            continue
        html_text = path.read_text(encoding="utf-8")
        meta = _extract_meta(html_text)
        canon = re.search(r'<link rel="canonical" href="([^"]+)">', html_text)
        if not canon:
            errors.append(f"{name}: missing canonical link")
        desc = meta.get(("name", "description"), "")
        if len(desc) < 40:
            errors.append(f"{name}: missing/too-short meta description")
        descriptions.append(desc)
        for prop in ["og:title", "og:description", "og:url", "og:type"]:
            if not meta.get(("property", prop)):
                errors.append(f"{name}: missing {prop}")
        if meta.get(("name", "twitter:card")) != "summary":
            errors.append(f"{name}: missing twitter:card=summary")
        if canon and meta.get(("property", "og:url")) != canon.group(1):
            errors.append(f"{name}: og:url differs from canonical")
        try:
            lds = _extract_json_ld(html_text)
        except json.JSONDecodeError as exc:
            errors.append(f"{name}: invalid JSON-LD: {exc}")
            lds = []
        if not lds:
            errors.append(f"{name}: missing JSON-LD")
        else:
            ld = lds[0]
            if name == "hub":
                graph = ld.get("@graph") or []
                types = {g.get("@type") for g in graph}
                if not {"WebSite", "Organization"} <= types:
                    errors.append(f"hub: JSON-LD must include WebSite and Organization, got {types}")
            else:
                if ld.get("@type") != "Dataset":
                    errors.append(f"{name}: JSON-LD type is not Dataset")
                if not str(ld.get("license") or "").startswith("http"):
                    errors.append(f"{name}: Dataset JSON-LD missing license URL")
                dist = ld.get("distribution") or []
                formats = {str(d.get("encodingFormat")) for d in dist}
                if "application/json" not in formats or "text/csv" not in formats:
                    errors.append(f"{name}: Dataset distribution missing JSON/CSV")
                for d in dist:
                    cu = str(d.get("contentUrl") or "")
                    if not cu.startswith(f"{BASE_URL}/sites/{name}/"):
                        errors.append(f"{name}: distribution contentUrl not absolute: {cu}")
                    rel = cu.replace(f"{BASE_URL}/", "")
                    if not (bundle / rel).exists():
                        errors.append(f"{name}: distribution target missing in bundle: {rel}")
        csv_path = bundle / "sites" / name / "data.csv"
        if name != "hub" and (not csv_path.exists() or csv_path.stat().st_size < 100):
            errors.append(f"{name}: missing/empty sites/{name}/data.csv")
        if not analytics_enabled:
            for needle in ["cloudflareinsights", "beacon.min.js", "goatcounter", "gc.zgo.at"]:
                if needle in html_text:
                    errors.append(f"{name}: analytics script/URL present while analytics is disabled ({needle})")
    if len(descriptions) == len(set(descriptions)):
        pass
    else:
        errors.append("meta descriptions are not unique across pages")

    return {
        "ok": not errors,
        "sitemap_urls": len(sitemap_urls),
        "analytics_enabled": analytics_enabled,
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
    # Refresh robots.txt + sitemap.xml from the checked-out data so the deployed
    # lastmod reflects the latest data refresh even when a CI run only commits data/sites.
    if (root / "config" / "sites.json").exists() and (root / "data" / "models.json").exists():
        gen_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        crawler = bs.generate_crawler_files(root, gen_at)
        for name, text in crawler.items():
            (out / name).write_text(text, encoding="utf-8")
    (out / ".nojekyll").touch()
    analytics_cfg = None
    if (root / "config" / "analytics.json").exists():
        analytics_cfg = json.loads((root / "config" / "analytics.json").read_text(encoding="utf-8"))
    files = [p for p in out.rglob("*") if p.is_file()]
    total = sum(p.stat().st_size for p in files)
    return {
        "out": str(out),
        "files": len(files),
        "bytes": total,
        "missing": missing,
        "gpu_rates": check_gpu_rates(out),
        "seo": check_seo(out, analytics_cfg),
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
    if not result["seo"]["ok"]:
        print(f"[ERROR] SEO/discovery bundle check failed: {result['seo']['errors']}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
