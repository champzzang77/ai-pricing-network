#!/usr/bin/env python3
"""Collect real, publicly verifiable GPU cloud hourly rates and write data/gpu_rates.json.

Sources (all unauthenticated public endpoints / official pricing pages):
  1. Vast.ai   — public marketplace search API (POST https://console.vast.ai/api/v0/bundles)
                 on-demand offers; lowest and median $/GPU-hour over the offers returned.
  2. RunPod    — public GraphQL https://api.runpod.io/graphql (gpuTypes.lowestPrice,
                 secureCloud true/false) + official https://www.runpod.io/pricing JSON-LD.
  3. Lambda    — official https://lambda.ai/pricing (self-serve on-demand, 8x/4x/2x/1x plans).
  4. DigitalOcean — official https://www.digitalocean.com/pricing/gpu-droplets
                 (on-demand, 12-month reserved, spot).
  5. CoreWeave — official https://www.coreweave.com/pricing (on-demand & spot, instance price
                 divided by GPU count for $/GPU-hour).

Absolutely no prices are invented or estimated. Every record carries source_url, fetched_at
(and collected_at) timestamps, and status="verified". If a source cannot be fetched it is
listed in "unavailable" and its rows are omitted — nothing is filled in with guesses.
If no source yields any rate, the script exits non-zero and leaves the existing
data/gpu_rates.json untouched.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent

USER_AGENT = "ai-pricing-network-gpu-collector/1.0 (public pricing pages & APIs)"

VAST_API_URL = "https://console.vast.ai/api/v0/bundles"
RUNPOD_GRAPHQL_URL = "https://api.runpod.io/graphql"
RUNPOD_PRICING_URL = "https://www.runpod.io/pricing"
LAMBDA_PRICING_URL = "https://lambda.ai/pricing"
DO_PRICING_URL = "https://www.digitalocean.com/pricing/gpu-droplets"
COREWEAVE_PRICING_URL = "https://www.coreweave.com/pricing"

BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# Vast.ai marketplace targets: (API gpu_name, display gpu_model, vram_gb, min_vram_gb, max_vram_gb)
VAST_TARGETS = [
    ("H100 SXM", "NVIDIA H100 SXM", 80, None, None),
    ("H100 PCIE", "NVIDIA H100 PCIe", 80, None, None),
    ("H100 NVL", "NVIDIA H100 NVL", 94, None, None),
    ("H200", "NVIDIA H200 SXM", 141, None, None),
    ("B200", "NVIDIA B200", 180, None, None),
    ("A100 SXM4", "NVIDIA A100 80GB SXM4", 80, 70, None),
    ("A100 PCIE", "NVIDIA A100 80GB PCIe", 80, 70, None),
    ("L40S", "NVIDIA L40S", 48, None, None),
    ("L40", "NVIDIA L40", 48, None, None),
    ("RTX 5090", "NVIDIA GeForce RTX 5090", 32, None, None),
    ("RTX 4090", "NVIDIA GeForce RTX 4090", 24, 20, 32),
    ("RTX 3090", "NVIDIA GeForce RTX 3090", 24, None, None),
]


# --------------------------------------------------------------------------- #
# HTTP helpers
# --------------------------------------------------------------------------- #
def _request(url: str, *, method: str = "GET", body: dict[str, Any] | None = None,
             headers: dict[str, str] | None = None, timeout: int = 35,
             retries: int = 3, backoff: float = 2.0) -> tuple[int, bytes]:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        h = {"User-Agent": USER_AGENT}
        h.update(headers or {})
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            h.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return getattr(resp, "status", 200), resp.read()
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(backoff * attempt)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last_err = e
            if attempt < retries:
                time.sleep(backoff * attempt)
                continue
            raise
    raise RuntimeError(f"{method} {url} failed: {last_err!r}")


def http_get_text(url: str, timeout: int = 35) -> tuple[int, str]:
    status, raw = _request(url, headers=BROWSER_HEADERS, timeout=timeout)
    return status, raw.decode("utf-8", errors="replace")


def http_get_json(url: str, timeout: int = 35) -> tuple[int, Any]:
    status, raw = _request(url, headers={"Accept": "application/json"}, timeout=timeout)
    return status, json.loads(raw.decode("utf-8"))


def http_post_json(url: str, body: dict[str, Any], timeout: int = 40) -> tuple[int, Any]:
    status, raw = _request(url, method="POST", body=body, headers={"Accept": "application/json"}, timeout=timeout)
    return status, json.loads(raw.decode("utf-8"))


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def visible_lines(html_text: str) -> list[str]:
    t = re.sub(r"<script[^>]*>.*?</script>", " ", html_text, flags=re.S | re.I)
    t = re.sub(r"<style[^>]*>.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", "\n", t)
    t = html_lib.unescape(t)
    return [ln.strip() for ln in t.split("\n") if ln.strip()]


def parse_money(s: str) -> float | None:
    m = re.search(r"\$\s*([\d,]+(?:\.\d+)?)", s)
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", ""))
    except ValueError:
        return None


def parse_vram_gb(s: str) -> int | None:
    m = re.search(r"(\d+(?:\.\d+)?)\s*GB", s)
    if not m:
        return None
    return int(round(float(m.group(1))))


GPU_FAMILY_RULES = [
    (r"H100\s*SXM|HGX\s*H100", "H100 SXM"),
    (r"H100\s*PCIe|H100\s*PCIE", "H100 PCIe"),
    (r"H100\s*NVL", "H100 NVL"),
    (r"H200\s*NVL", "H200 NVL"),
    (r"\bH200\b", "H200"),
    (r"B300\s*PC|B300\s*PCIe", "B300 PCIe"),
    (r"B300", "B300"),
    (r"B200", "B200"),
    (r"A100.*SXM|A100\s*SXM|HGX\s*A100", "A100 SXM"),
    (r"A100.*PCIe|A100\s*PCIE", "A100 PCIe"),
    (r"\bA40\b", "A40"),
    (r"PRO\s*6000\s*MIG|MIG\s*\d+g", "PRO 6000 MIG"),
    (r"RTX\s*PRO\s*6000|PRO\s*6000|RTX\s*6000\s*Blackwell", "RTX PRO 6000"),
    (r"RTX\s*6000\s*Ada", "RTX 6000 Ada"),
    (r"Quadro\s*RTX\s*6000", "Quadro RTX 6000"),
    (r"A6000", "RTX A6000"),
    (r"A5000", "RTX A5000"),
    (r"A4500", "RTX A4500"),
    (r"A4000", "RTX A4000"),
    (r"A2000", "RTX A2000"),
    (r"L40S", "L40S"),
    (r"\bL40\b", "L40"),
    (r"\bL4\b", "L4"),
    (r"RTX\s*5090", "RTX 5090"),
    (r"RTX\s*5080", "RTX 5080"),
    (r"RTX\s*4090", "RTX 4090"),
    (r"RTX\s*3090\s*Ti", "RTX 3090 Ti"),
    (r"RTX\s*3090", "RTX 3090"),
    (r"RTX\s*3080", "RTX 3080"),
    (r"RTX\s*3070", "RTX 3070"),
    (r"RTX\s*5000\s*Ada", "RTX 5000 Ada"),
    (r"RTX\s*4000\s*Ada", "RTX 4000 Ada"),
    (r"RTX\s*5000\s*Blackwell", "RTX PRO 5000"),
    (r"RTX\s*4500\s*Blackwell", "RTX PRO 4500"),
    (r"RTX\s*4000\s*Blackwell", "RTX PRO 4000"),
    (r"GH200", "GH200"),
    (r"V100", "V100"),
    (r"MI355", "MI355X"),
    (r"MI350", "MI350X"),
    (r"MI325", "MI325X"),
    (r"MI300", "MI300X"),
]


def gpu_family(model: str) -> str:
    s = model
    for pattern, fam in GPU_FAMILY_RULES:
        if re.search(pattern, s, flags=re.I):
            return fam
    return re.sub(r"^NVIDIA\s+|^AMD\s+", "", model).strip()


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def make_record(
    *,
    provider: str,
    provider_slug: str,
    gpu_model: str,
    vram_gb: int | None,
    billing: str,
    price_type: str,
    price_per_gpu_hour_usd: float,
    source_url: str,
    source_note: str,
    fetched_at: str,
    region: str | None = None,
    plan: str | None = None,
    price_per_hour_usd: float | None = None,
    gpus_per_instance: int | None = None,
    offers_sampled: int | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    row_id = "-".join(
        x for x in [provider_slug, slugify(gpu_family(gpu_model)), slugify(price_type), slugify(plan or ""), billing] if x
    )
    rec: dict[str, Any] = {
        "row_id": row_id,
        "provider": provider,
        "provider_slug": provider_slug,
        "gpu_model": gpu_model,
        "gpu_family": gpu_family(gpu_model),
        "vram_gb": vram_gb,
        "region": region,
        "billing": billing,
        "price_type": price_type,
        "plan": plan,
        "price_per_gpu_hour_usd": round(float(price_per_gpu_hour_usd), 4),
        "price_per_hour_usd": round(float(price_per_hour_usd), 4) if price_per_hour_usd is not None else None,
        "gpus_per_instance": gpus_per_instance,
        "offers_sampled": offers_sampled,
        "source_url": source_url,
        "source_note": source_note,
        "fetched_at": fetched_at,
        "collected_at": fetched_at,
        "status": "verified",
    }
    if extra:
        rec.update(extra)
    return rec


# --------------------------------------------------------------------------- #
# 1) Vast.ai public marketplace API
# --------------------------------------------------------------------------- #
def fetch_vast(fetched_at: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    queried = 0
    errors: list[str] = []
    for api_name, display, vram, min_vram, max_vram in VAST_TARGETS:
        body = {
            "limit": 100,
            "type": "on-demand",
            "verified": {"eq": True},
            "rentable": {"eq": True},
            "rented": {"eq": False},
            "gpu_name": {"eq": api_name},
        }
        try:
            status, data = http_post_json(VAST_API_URL, body)
            queried += 1
        except Exception as e:  # keep going with other GPUs/providers
            errors.append(f"{api_name}: {type(e).__name__}: {e}")
            continue
        offers = data.get("offers") or []
        per_gpu: list[float] = []
        for o in offers:
            try:
                ng = int(o.get("num_gpus") or 0)
                dph = float(o.get("dph_total") or 0)
                ram_gb = float(o.get("gpu_ram") or 0) / 1024.0
            except (TypeError, ValueError):
                continue
            if ng < 1 or dph <= 0:
                continue
            if min_vram is not None and ram_gb < min_vram:
                continue
            if max_vram is not None and ram_gb > max_vram:
                continue
            per_gpu.append(dph / ng)
        if not per_gpu:
            errors.append(f"{api_name}: no matching offers in response")
            continue
        per_gpu.sort()
        n = len(per_gpu)
        lo = per_gpu[0]
        med = statistics.median(per_gpu)
        note_base = (
            f"Vast.ai public marketplace API (POST {VAST_API_URL}; type=on-demand, verified=true, "
            f"rentable=true, rented=false, gpu_name={api_name!r}); per-GPU hourly = dph_total / num_gpus "
            f"over {n} offer(s) returned (API returns up to 64 offers per query)."
        )
        if min_vram is not None or max_vram is not None:
            note_base += f" Offers filtered to gpu_ram {min_vram or 0}-{max_vram or '∞'} GB."
        rows.append(make_record(
            provider="Vast.ai", provider_slug="vastai", gpu_model=display, vram_gb=vram,
            region="Global marketplace", billing="on_demand", price_type="lowest_offer",
            price_per_gpu_hour_usd=lo, source_url=VAST_API_URL,
            source_note=note_base + " Price is the lowest per-GPU offer observed in the response.",
            fetched_at=fetched_at, offers_sampled=n,
        ))
        rows.append(make_record(
            provider="Vast.ai", provider_slug="vastai", gpu_model=display, vram_gb=vram,
            region="Global marketplace", billing="on_demand", price_type="median_offer",
            price_per_gpu_hour_usd=med, source_url=VAST_API_URL,
            source_note=note_base + " Price is the median per-GPU offer in the response sample.",
            fetched_at=fetched_at, offers_sampled=n,
        ))
    meta = {
        "id": "vastai",
        "provider": "Vast.ai",
        "source_url": VAST_API_URL,
        "method": "Public marketplace search API: POST https://console.vast.ai/api/v0/bundles (no auth) — on-demand, verified, rentable offers per GPU model; lowest and median $/GPU-hour (dph_total / num_gpus).",
        "status": "verified" if rows else "unavailable",
        "http_status": 200 if rows else None,
        "queries_ok": queried,
        "records": len(rows),
        "fetched_at": fetched_at,
        "errors": errors,
    }
    if not rows:
        meta["error"] = "; ".join(errors[:3]) or "no offers returned"
    return rows, meta


# --------------------------------------------------------------------------- #
# 2) RunPod public GraphQL + pricing page JSON-LD
# --------------------------------------------------------------------------- #
RUNPOD_QUERY = """
query GpuPrices($secure: Boolean!) {
  gpuTypes {
    id
    displayName
    memoryInGb
    secureCloud
    communityCloud
    lowestPrice(input: {gpuCount: 1, secureCloud: $secure}) {
      minimumBidPrice
      uninterruptablePrice
    }
  }
}
"""


def _runpod_display(display_name: str, mem: int | None) -> str:
    d = display_name.strip()
    if d.startswith("NVIDIA ") or d.startswith("AMD ") or d.startswith("Tesla "):
        return d
    if d.upper().startswith("MI") or d.upper().startswith("PRO "):
        return d
    if d.startswith("RTX "):
        if d in ("RTX 6000 Ada", "RTX 5000 Ada", "RTX 4000 Ada", "RTX 2000 Ada", "RTX A2000", "RTX A4000", "RTX A4500", "RTX A5000", "RTX A6000", "RTX PRO 4000", "RTX PRO 4500", "RTX PRO 4500 SE", "RTX PRO 5000", "RTX PRO 6000", "RTX PRO 6000 MaxQ", "RTX PRO 6000 WK"):
            return "NVIDIA " + d
        if d == "RTX A4500":
            return "NVIDIA RTX A4500"
        return "NVIDIA GeForce " + d
    if d.startswith("H") or d.startswith("A") or d.startswith("L") or d.startswith("B") or d.startswith("V"):
        return "NVIDIA " + d
    return d


def fetch_runpod(fetched_at: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    errors: list[str] = []
    by_key_secure: dict[str, dict[str, Any]] = {}
    mem_by_family: dict[str, int] = {}
    try:
        status, payload = http_post_json(
            RUNPOD_GRAPHQL_URL,
            {"query": RUNPOD_QUERY, "variables": {"secure": True}},
        )
        if payload.get("errors"):
            errors.append(f"secure graphql errors: {payload['errors'][:1]}")
        for g in ((payload.get("data") or {}).get("gpuTypes") or []):
            lp = g.get("lowestPrice") or {}
            price = lp.get("uninterruptablePrice")
            model = _runpod_display(g.get("displayName") or g.get("id") or "", g.get("memoryInGb"))
            if g.get("memoryInGb"):
                mem_by_family.setdefault(slugify(gpu_family(model)), int(g["memoryInGb"]))
            if price is None or not g.get("secureCloud"):
                continue
            key = (slugify(gpu_family(model)), g.get("memoryInGb"))
            rec = make_record(
                provider="RunPod", provider_slug="runpod", gpu_model=model, vram_gb=g.get("memoryInGb"),
                region="Secure Cloud", billing="on_demand", price_type="secure_cloud_lowest",
                price_per_gpu_hour_usd=float(price), source_url=RUNPOD_GRAPHQL_URL,
                source_note="RunPod public GraphQL gpuTypes.lowestPrice.uninterruptablePrice (gpuCount=1, secureCloud=true).",
                fetched_at=fetched_at, gpus_per_instance=1,
            )
            rows.append(rec)
            by_key_secure[key] = rec
    except Exception as e:
        errors.append(f"secure graphql: {type(e).__name__}: {e}")

    try:
        status, payload = http_post_json(
            RUNPOD_GRAPHQL_URL,
            {"query": RUNPOD_QUERY, "variables": {"secure": False}},
        )
        if payload.get("errors"):
            errors.append(f"community graphql errors: {payload['errors'][:1]}")
        for g in ((payload.get("data") or {}).get("gpuTypes") or []):
            lp = g.get("lowestPrice") or {}
            price = lp.get("uninterruptablePrice")
            model = _runpod_display(g.get("displayName") or g.get("id") or "", g.get("memoryInGb"))
            if g.get("memoryInGb"):
                mem_by_family.setdefault(slugify(gpu_family(model)), int(g["memoryInGb"]))
            if price is None or not g.get("communityCloud"):
                continue
            rows.append(make_record(
                provider="RunPod", provider_slug="runpod", gpu_model=model, vram_gb=g.get("memoryInGb"),
                region="Community Cloud", billing="on_demand", price_type="community_cloud_lowest",
                price_per_gpu_hour_usd=float(price), source_url=RUNPOD_GRAPHQL_URL,
                source_note="RunPod public GraphQL gpuTypes.lowestPrice.uninterruptablePrice (gpuCount=1, secureCloud=false).",
                fetched_at=fetched_at, gpus_per_instance=1,
            ))
    except Exception as e:
        errors.append(f"community graphql: {type(e).__name__}: {e}")

    # Official pricing page JSON-LD (Secure Cloud list prices) fills any gaps for display.
    page_ok = False
    try:
        status, page = http_get_text(RUNPOD_PRICING_URL)
        page_ok = True
        for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', page, flags=re.S | re.I):
            try:
                doc = json.loads(block)
            except json.JSONDecodeError:
                continue
            stack = [doc]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    if node.get("@type") == "Product" and node.get("offers"):
                        offers = node["offers"]
                        off = offers[0] if isinstance(offers, list) else offers
                        offer_name = str(off.get("name") or "")
                        try:
                            price = float(off.get("price"))
                        except (TypeError, ValueError):
                            price = None
                        pname = str(node.get("name") or "").replace(" GPU on Runpod", "").strip()
                        if price is not None and "Secure Cloud" in offer_name and pname:
                            model = _runpod_display(pname, None)
                            key = (slugify(gpu_family(model)), None)
                            # skip if GraphQL secure row already covers this family
                            if any(k[0] == key[0] for k in by_key_secure):
                                continue
                            dupe_key = (slugify(gpu_family(model)), "page")
                            if dupe_key in by_key_secure:
                                continue
                            mem = mem_by_family.get(slugify(gpu_family(model)))
                            rec = make_record(
                                provider="RunPod", provider_slug="runpod", gpu_model=model, vram_gb=mem,
                                region="Secure Cloud", billing="on_demand", price_type="secure_cloud_list",
                                price_per_gpu_hour_usd=price, source_url=RUNPOD_PRICING_URL,
                                source_note="RunPod official pricing page schema.org JSON-LD Offer (Secure Cloud on-demand rate).",
                                fetched_at=fetched_at, gpus_per_instance=1,
                            )
                            rows.append(rec)
                            by_key_secure[dupe_key] = rec
                    for v in node.values():
                        stack.append(v)
                elif isinstance(node, list):
                    stack.extend(node)
    except Exception as e:
        errors.append(f"pricing page: {type(e).__name__}: {e}")

    meta = {
        "id": "runpod",
        "provider": "RunPod",
        "source_url": RUNPOD_PRICING_URL,
        "api_url": RUNPOD_GRAPHQL_URL,
        "method": "Public GraphQL gpuTypes.lowestPrice (gpuCount=1, secureCloud true/false) + official pricing page JSON-LD (Secure Cloud list prices).",
        "status": "verified" if rows else "unavailable",
        "http_status": 200 if rows else None,
        "records": len(rows),
        "fetched_at": fetched_at,
        "errors": errors,
    }
    if not rows:
        meta["error"] = "; ".join(errors[:3]) or "no GPU prices returned"
    return rows, meta


# --------------------------------------------------------------------------- #
# 3) Lambda official pricing page
# --------------------------------------------------------------------------- #
def fetch_lambda(fetched_at: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        status, page = http_get_text(LAMBDA_PRICING_URL)
    except Exception as e:
        return [], {
            "id": "lambda", "provider": "Lambda", "source_url": LAMBDA_PRICING_URL,
            "method": "Official pricing page HTML (self-serve instance tables: 8x/4x/2x/1x, PRICE/GPU/HR).",
            "status": "unavailable", "http_status": None, "records": 0, "fetched_at": fetched_at,
            "error": f"{type(e).__name__}: {e}",
        }
    lines = visible_lines(page)
    try:
        start = next(i for i, l in enumerate(lines) if l == "Instances pricing")
    except StopIteration:
        start = 0
    plan_list = ["8x", "4x", "2x", "1x"]
    plan_idx = -1
    plan: str | None = None
    i = start
    header_marker = "PRICE/GPU/HR*"
    while i < len(lines):
        ln = lines[i]
        if ln == header_marker:
            plan_idx += 1
            plan = plan_list[plan_idx] if plan_idx < len(plan_list) else None
            i += 1
            # rows are 6 lines each: name, vram, vcpus, ram, storage, price
            while i + 5 < len(lines) and lines[i] != "* Plus applicable sales tax/VAT/GST.":
                if lines[i + 5].startswith("$"):
                    name, vram_s, price_s = lines[i], lines[i + 1], lines[i + 5]
                    price = parse_money(price_s)
                    if price is not None:
                        model = name if name.startswith(("NVIDIA ", "AMD ")) else f"NVIDIA {name}"
                        rows.append(make_record(
                            provider="Lambda", provider_slug="lambda", gpu_model=model,
                            vram_gb=parse_vram_gb(vram_s), region=None, billing="on_demand",
                            price_type="on_demand_list", plan=plan,
                            price_per_gpu_hour_usd=price, source_url=LAMBDA_PRICING_URL,
                            source_note=f"Lambda official pricing page, self-serve instance table ({plan} plan), PRICE/GPU/HR column.",
                            fetched_at=fetched_at, gpus_per_instance=int(plan[0]) if plan else None,
                        ))
                    i += 6
                    continue
                break
            continue
        i += 1
    meta = {
        "id": "lambda",
        "provider": "Lambda",
        "source_url": LAMBDA_PRICING_URL,
        "method": "Official pricing page HTML — self-serve on-demand instances, PRICE/GPU/HR for 8x/4x/2x/1x plans.",
        "status": "verified" if rows else "unavailable",
        "http_status": status if rows else None,
        "records": len(rows),
        "fetched_at": fetched_at,
        "errors": [] if rows else ["no pricing rows parsed"],
    }
    if not rows:
        meta["error"] = "no pricing rows parsed from pricing page"
    return rows, meta


# --------------------------------------------------------------------------- #
# 4) DigitalOcean GPU Droplets official pricing page
# --------------------------------------------------------------------------- #
def fetch_digitalocean(fetched_at: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        status, page = http_get_text(DO_PRICING_URL)
    except Exception as e:
        return [], {
            "id": "digitalocean", "provider": "DigitalOcean", "source_url": DO_PRICING_URL,
            "method": "Official GPU Droplets pricing page HTML (reserved, spot, on-demand $/GPU/hour).",
            "status": "unavailable", "http_status": None, "records": 0, "fetched_at": fetched_at,
            "error": f"{type(e).__name__}: {e}",
        }
    lines = visible_lines(page)
    section_map = {
        "12 Month Reserved Plans": ("reserved", "reserved_12mo", "12-month reserved"),
        "Spot Plans": ("spot", "spot", "spot"),
        "On-Demand Plans": ("on_demand", "on_demand_list", "on-demand"),
    }
    section = None
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln in section_map:
            section = section_map[ln]
            i += 1
            continue
        if ln == "GPU Droplet specific questions":
            break
        if section and re.match(r"^(NVIDIA\s|AMD\s)", ln) and i + 3 < len(lines) and lines[i + 2] == "/GPU/hour":
            price = parse_money(lines[i + 1])
            label = lines[i + 3]
            if price is not None and ("Price" in label or "On-Demand" in label):
                billing, ptype, desc = section
                # sanity: only accept items whose label matches the section
                if section[0] == "on_demand" and "On-Demand" not in label:
                    i += 1
                    continue
                if section[0] == "spot" and "Spot" not in label:
                    i += 1
                    continue
                if section[0] == "reserved" and "Reserved" not in label:
                    i += 1
                    continue
                vram = None
                for j in range(i + 4, min(i + 24, len(lines) - 1)):
                    if lines[j] == "GPU Memory":
                        vram = parse_vram_gb(lines[j + 1])
                        break
                model = ln.replace("™", "").strip()
                rows.append(make_record(
                    provider="DigitalOcean", provider_slug="digitalocean", gpu_model=model,
                    vram_gb=vram, region=None, billing=billing, price_type=ptype,
                    price_per_gpu_hour_usd=price, source_url=DO_PRICING_URL,
                    source_note=f"DigitalOcean GPU Droplets official pricing page — {desc} price ({label.replace('*', '').strip()}).",
                    fetched_at=fetched_at, gpus_per_instance=1,
                ))
                i += 4
                continue
        i += 1
    meta = {
        "id": "digitalocean",
        "provider": "DigitalOcean",
        "source_url": DO_PRICING_URL,
        "method": "Official GPU Droplets pricing page — 12-month reserved, spot, and on-demand $/GPU/hour.",
        "status": "verified" if rows else "unavailable",
        "http_status": status if rows else None,
        "records": len(rows),
        "fetched_at": fetched_at,
        "errors": [] if rows else ["no pricing rows parsed"],
    }
    if not rows:
        meta["error"] = "no pricing rows parsed from pricing page"
    return rows, meta


# --------------------------------------------------------------------------- #
# 5) CoreWeave official pricing page
# --------------------------------------------------------------------------- #
def fetch_coreweave(fetched_at: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    try:
        status, page = http_get_text(COREWEAVE_PRICING_URL)
    except Exception as e:
        return [], {
            "id": "coreweave", "provider": "CoreWeave", "source_url": COREWEAVE_PRICING_URL,
            "method": "Official pricing page HTML (on-demand & spot instance $/hour ÷ GPU count).",
            "status": "unavailable", "http_status": None, "records": 0, "fetched_at": fetched_at,
            "error": f"{type(e).__name__}: {e}",
        }
    def _price_in_span(block: str, cls: str) -> float | None:
        # Each price span looks like:
        #   <span class="instance-price">On-Demand Price: <span class="item-value">$64.56</span> / Hour<br/></span>
        # and "Contact sales" when no public price is listed.
        m = re.search(rf'class="{cls}">(.*?)</span>\s*/', block, flags=re.S)
        if not m:
            return None
        mm = re.search(r'\$([\d,]+(?:\.\d+)?)', m.group(1))
        if not mm:
            return None
        try:
            return float(mm.group(1).replace(",", ""))
        except ValueError:
            return None

    blocks = re.split(r'role="listitem"', page)[1:]
    for block in blocks:
        m_name = re.search(r'<h3[^>]*class="table-model-name"[^>]*>([^<]+)</h3>', block)
        if not m_name:
            continue
        name = html_lib.unescape(m_name.group(1)).strip()
        od_total = _price_in_span(block, "instance-price")
        spot_total = _price_in_span(block, "spot-price")
        m_gpu = re.search(r'class="table-meta-value"[^>]*>([\d^]+)</div>\s*<div[^>]*>\s*GPU Count', block, flags=re.S)
        m_vram = re.search(r'class="table-meta-value"[^>]*>(\d+)</div>\s*<div[^>]*>\s*VRAM', block, flags=re.S)
        gpu_count = int(m_gpu.group(1).split("^")[0]) if m_gpu else 1
        vram = int(m_vram.group(1)) if m_vram else None
        model = name if name.startswith(("NVIDIA ", "AMD ")) else f"NVIDIA {name}"
        plan = None
        if "(High Memory)" in model:
            plan = "High Memory"
        elif "(Standard Memory)" in model:
            plan = "Standard Memory"
        if od_total is None and spot_total is None:
            continue
        if od_total is not None:
            rows.append(make_record(
                provider="CoreWeave", provider_slug="coreweave", gpu_model=model,
                vram_gb=vram, region=None, billing="on_demand", price_type="on_demand_instance", plan=plan,
                price_per_gpu_hour_usd=od_total / gpu_count, price_per_hour_usd=od_total,
                gpus_per_instance=gpu_count, source_url=COREWEAVE_PRICING_URL,
                source_note=f"CoreWeave official pricing page: On-Demand Price ${od_total:.2f}/hour per {gpu_count}-GPU instance; per-GPU rate = instance price / {gpu_count} GPUs.",
                fetched_at=fetched_at,
            ))
        if spot_total is not None:
            rows.append(make_record(
                provider="CoreWeave", provider_slug="coreweave", gpu_model=model,
                vram_gb=vram, region=None, billing="spot", price_type="spot_instance", plan=plan,
                price_per_gpu_hour_usd=spot_total / gpu_count, price_per_hour_usd=spot_total,
                gpus_per_instance=gpu_count, source_url=COREWEAVE_PRICING_URL,
                source_note=f"CoreWeave official pricing page: Spot Price ${spot_total:.2f}/hour per {gpu_count}-GPU instance; per-GPU rate = instance price / {gpu_count} GPUs.",
                fetched_at=fetched_at,
            ))
    meta = {
        "id": "coreweave",
        "provider": "CoreWeave",
        "source_url": COREWEAVE_PRICING_URL,
        "method": "Official pricing page HTML — on-demand and spot instance $/hour divided by GPU count per instance.",
        "status": "verified" if rows else "unavailable",
        "http_status": status if rows else None,
        "records": len(rows),
        "fetched_at": fetched_at,
        "errors": [] if rows else ["no pricing rows parsed"],
    }
    if not rows:
        meta["error"] = "no pricing rows parsed from pricing page"
    return rows, meta


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def collect() -> dict[str, Any]:
    fetched_at = now_iso()
    collectors = [
        ("vastai", fetch_vast),
        ("runpod", fetch_runpod),
        ("lambda", fetch_lambda),
        ("digitalocean", fetch_digitalocean),
        ("coreweave", fetch_coreweave),
    ]
    all_rows: list[dict[str, Any]] = []
    sources: list[dict[str, Any]] = []
    unavailable: list[dict[str, Any]] = []
    for sid, fn in collectors:
        try:
            rows, meta = fn(fetched_at)
        except Exception as e:  # defensive: a source must never break the run
            rows, meta = [], {
                "id": sid, "provider": sid, "status": "unavailable", "records": 0,
                "fetched_at": fetched_at, "error": f"{type(e).__name__}: {e}",
            }
        all_rows.extend(rows)
        sources.append(meta)
        if meta.get("status") != "verified" or not rows:
            unavailable.append({
                "provider": meta.get("provider", sid),
                "source_url": meta.get("source_url"),
                "reason": meta.get("error", "source returned no verified prices"),
            })
    # fill missing VRAM from other verified rows of the same GPU family (hardware spec, not a price)
    vram_by_family: dict[str, int] = {}
    for r in all_rows:
        if r.get("vram_gb") and r.get("gpu_family"):
            vram_by_family.setdefault(r["gpu_family"], int(r["vram_gb"]))
    for r in all_rows:
        if not r.get("vram_gb"):
            r["vram_gb"] = vram_by_family.get(r.get("gpu_family"))

    # de-duplicate row_id collisions (should not happen, but keep deterministic unique ids)
    seen: dict[str, int] = {}
    for r in all_rows:
        rid = r["row_id"]
        if rid in seen:
            seen[rid] += 1
            r["row_id"] = f"{rid}-{seen[rid]}"
        else:
            seen[rid] = 1
    all_rows.sort(key=lambda r: (r["price_per_gpu_hour_usd"], r["provider"], r["gpu_model"], r["price_type"]))
    providers = sorted({r["provider"] for r in all_rows})
    gpus = sorted({r["gpu_family"] for r in all_rows})
    prices = [r["price_per_gpu_hour_usd"] for r in all_rows if r["price_per_gpu_hour_usd"] is not None]
    doc = {
        "schema_version": "1.0",
        "site": "gpu-rates",
        "currency": "USD",
        "unit": "USD per GPU per hour (price_per_gpu_hour_usd); price_per_hour_usd is the full-instance hourly price when instance-billed",
        "generated_at": fetched_at,
        "status": {
            "collection_status": "live" if all_rows else "unavailable",
            "rates_collected": len(all_rows),
            "providers_collected": len(providers),
            "gpus_covered": len(gpus),
            "sources_attempted": len(sources),
            "sources_verified": sum(1 for s in sources if s.get("status") == "verified"),
            "providers_unavailable": [u["provider"] for u in unavailable],
            "min_price_per_gpu_hour_usd": min(prices) if prices else None,
            "max_price_per_gpu_hour_usd": max(prices) if prices else None,
            "collected_at": fetched_at,
            "note": (
                "Every rate was read from the provider's public API or official pricing page during collection; "
                "each row carries source_url, fetched_at/collected_at, and status=verified. "
                "Vast.ai rows are lowest and median per-GPU hourly rates over the offers returned by the public marketplace API. "
                "No price is estimated or synthesized; sources that could not be fetched are listed in unavailable."
            ),
        },
        "providers": [
            {
                "slug": s["id"],
                "name": s.get("provider"),
                "status": s.get("status"),
                "records": s.get("records", 0),
                "source_url": s.get("source_url"),
                "api_url": s.get("api_url"),
                "method": s.get("method"),
                "fetched_at": s.get("fetched_at"),
                "http_status": s.get("http_status"),
            }
            for s in sources
        ],
        "sources": sources,
        "unavailable": unavailable,
        "gpu_families": gpus,
        "rates": all_rows,
    }
    return doc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Collect verified public GPU cloud hourly rates into data/gpu_rates.json.")
    ap.add_argument("--project-root", default=str(PROJECT_ROOT))
    ap.add_argument("--no-build", action="store_true", help="Only write data/gpu_rates.json; do not rebuild sites.")
    args = ap.parse_args(argv)
    root = Path(args.project_root).resolve()
    out_path = root / "data" / "gpu_rates.json"

    doc = collect()
    if not doc["rates"]:
        print("[FATAL] No GPU rates could be verified from any source. Existing data/gpu_rates.json left untouched.", file=sys.stderr)
        for s in doc["sources"]:
            print(f"  - {s.get('provider')}: {s.get('status')} {s.get('error', '')}", file=sys.stderr)
        return 2

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(out_path)

    build_summary = None
    if not args.no_build:
        sys.path.insert(0, str(SCRIPT_DIR))
        import build_sites  # type: ignore

        build_summary = build_sites.build_all(root)

    print(json.dumps({
        "ok": True,
        "output": str(out_path),
        "collected_at": doc["status"]["collected_at"],
        "rates_collected": doc["status"]["rates_collected"],
        "providers_collected": doc["status"]["providers_collected"],
        "gpus_covered": doc["status"]["gpus_covered"],
        "sources": [{k: s.get(k) for k in ("id", "status", "records", "errors")} for s in doc["sources"]],
        "unavailable": doc["unavailable"],
        "build": build_summary,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
