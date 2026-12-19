#!/usr/bin/env python3
"""Fetch live model pricing from the public OpenRouter Models API and build the
AI Pricing Network MVP data files.

Produces:
  data/models.json         normalized model catalog (USD per 1M tokens)
  data/free_tiers.json     free ($0 input/output) entries + free-variant limits
  data/diff_log.json       baseline snapshot + price/added/removed diffs per run
  data/endpoints.json      real per-provider endpoint data for featured models
  data/snapshots/latest.json  normalized state used for the next diff
  sites/**, api/network.json  via scripts/build_sites.py (unless --no-build)

No synthetic prices are ever generated. If the network fetch fails, the script
exits non-zero and leaves the previous data files untouched.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import sponsor_inject as si  # noqa: E402

PROJECT_ROOT = Path(__file__).resolve().parent.parent
API_URL = "https://openrouter.ai/api/v1/models"
ENDPOINTS_URL = "https://openrouter.ai/api/v1/models/{model_id}/endpoints"
USER_AGENT = "ai-pricing-network-mvp/1.0 (OpenRouter public models API client)"
PRICING_DOC_URL = "https://openrouter.ai/docs/pricing/overview"

TOKEN_KEYS = {
    "prompt": "input_per_1m",
    "completion": "output_per_1m",
    "input_cache_read": "cache_read_per_1m",
    "input_cache_write": "cache_write_per_1m",
    "input_cache_write_1h": "cache_write_1h_per_1m",
    "input_audio_cache": "audio_cache_read_per_1m",
    "image": "image_input_per_1m",
    "audio": "audio_input_per_1m",
    "image_output": "image_output_per_1m",
    "internal_reasoning": "reasoning_output_per_1m",
    "audio_output": "audio_output_per_1m",
}
CORE_PRICE_KEYS = [
    "input_per_1m",
    "output_per_1m",
    "cache_read_per_1m",
    "cache_write_per_1m",
    "cache_write_1h_per_1m",
]
EXTRA_TOKEN_KEYS = [
    "audio_cache_read_per_1m",
    "image_input_per_1m",
    "audio_input_per_1m",
    "image_output_per_1m",
    "reasoning_output_per_1m",
    "audio_output_per_1m",
]
PER_REQUEST_KEYS = {
    "web_search": "web_search_per_request_usd",
    "request": "per_request_usd",
}


# --------------------------------------------------------------------------- #
# HTTP helpers
# --------------------------------------------------------------------------- #
def http_get_json(url: str, timeout: int = 30, retries: int = 4, backoff: float = 2.0) -> tuple[Any, int]:
    last_err: Exception | None = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                status = getattr(resp, "status", 200)
                body = resp.read().decode("utf-8")
                return json.loads(body), status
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
    raise RuntimeError(f"GET {url} failed: {last_err!r}")


# --------------------------------------------------------------------------- #
# Normalization helpers
# --------------------------------------------------------------------------- #
def _dec(value: Any) -> Decimal | None:
    if value is None or value == "":
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def per_1m(raw_per_token: Any) -> float | None:
    """OpenRouter returns USD per token; convert to USD per 1M tokens."""
    d = _dec(raw_per_token)
    if d is None:
        return None
    return float((d * Decimal(1_000_000)).quantize(Decimal("0.000001")))


def convert_pricing(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Convert an OpenRouter pricing object to USD per 1M tokens.

    OpenRouter reports -1 for route-dependent / variable pricing (auto routers,
    Pareto routers, etc.). Negative sentinel values are NOT real prices: they
    are stored as null (the raw string stays in raw_per_token) and the model is
    flagged is_variable_priced=True. No synthetic price is invented.
    """
    raw = raw or {}
    out: dict[str, Any] = {k: None for k in CORE_PRICE_KEYS}
    extras: dict[str, float] = {}
    for src, dst in TOKEN_KEYS.items():
        if src in raw and raw[src] is not None:
            val = per_1m(raw[src])
            if val is not None and val >= 0:
                if dst in out:
                    out[dst] = val
                elif val != 0:
                    extras[dst] = val
    out["extras_per_1m"] = extras or None
    for src, dst in PER_REQUEST_KEYS.items():
        d = _dec(raw.get(src))
        out[dst] = float(d) if d is not None else None
    out["raw_per_token"] = {
        k: v for k, v in raw.items() if k in TOKEN_KEYS or k in PER_REQUEST_KEYS
    }
    out["overrides"] = convert_overrides(raw.get("overrides"))
    return out


def convert_overrides(overrides: Any) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    if not isinstance(overrides, list):
        return result
    for ov in overrides:
        if not isinstance(ov, dict):
            continue
        cond: dict[str, Any] = {}
        for k in ("min_prompt_tokens", "utc_days", "utc_start", "utc_end"):
            if k in ov:
                cond[k] = ov[k]
        prices: dict[str, Any] = {}
        for k, v in ov.items():
            if k in TOKEN_KEYS:
                val = per_1m(v)
                prices[TOKEN_KEYS[k]] = val if (val is not None and val >= 0) else None
            elif k in PER_REQUEST_KEYS:
                d = _dec(v)
                prices[PER_REQUEST_KEYS[k]] = float(d) if (d is not None and d >= 0) else None
        result.append({"condition": cond, "pricing": prices})
    return result


def variant_of(model_id: str) -> str | None:
    if ":" not in model_id:
        return None
    suffix = model_id.rsplit(":", 1)[1]
    return suffix or None


def slug_of(model_id: str) -> str:
    return model_id.lstrip("~").split("/", 1)[0]


def _iso(ts: Any) -> str | None:
    if not ts:
        return None
    try:
        return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (ValueError, OSError, TypeError):
        return None


def build_provider_display(models: list[dict[str, Any]]) -> dict[str, str]:
    """Display provider name from the majority name prefix in the API response."""
    counts: dict[str, Counter] = defaultdict(Counter)
    for m in models:
        slug = slug_of(m["id"])
        name = m.get("name") or ""
        prefix = name.split(":", 1)[0].strip() if ":" in name else ""
        if prefix:
            counts[slug][prefix] += 1
    display: dict[str, str] = {}
    fallback = {
        "openai": "OpenAI", "anthropic": "Anthropic", "google": "Google", "deepseek": "DeepSeek",
        "meta": "Meta", "meta-llama": "Meta", "x-ai": "xAI", "mistralai": "Mistral",
        "qwen": "Qwen", "z-ai": "Z.ai", "moonshotai": "MoonshotAI", "nvidia": "NVIDIA",
        "openrouter": "OpenRouter", "amazon": "Amazon", "microsoft": "Microsoft",
    }
    for m in models:
        slug = slug_of(m["id"])
        if slug in display:
            continue
        if counts[slug]:
            display[slug] = counts[slug].most_common(1)[0][0]
        else:
            display[slug] = fallback.get(slug, slug.replace("-", " ").title())
    return display


def normalize_model(raw: dict[str, Any], provider_display: dict[str, str], fetched_at: str) -> dict[str, Any]:
    model_id = raw["id"]
    is_alias = model_id.startswith("~")
    slug = slug_of(model_id)
    variant = variant_of(model_id)
    arch = raw.get("architecture") or {}
    top = raw.get("top_provider") or {}
    pricing = convert_pricing(raw.get("pricing"))
    raw_prompt = _dec((raw.get("pricing") or {}).get("prompt"))
    raw_completion = _dec((raw.get("pricing") or {}).get("completion"))
    is_variable_priced = bool(
        (raw_prompt is not None and raw_prompt < 0) or (raw_completion is not None and raw_completion < 0)
    )
    input_p = pricing["input_per_1m"]
    output_p = pricing["output_per_1m"]
    per_request = pricing.get("per_request_usd")
    zero_priced = input_p == 0 and output_p == 0
    # Free = :free variant, or truly $0 input+output without a per-request fee
    # (e.g. openrouter/free). Per-request media models (Lyria: $0 per token but
    # $0.04-$0.10 per request) are zero-priced but NOT free.
    is_free = bool(variant == "free" or (zero_priced and not per_request))
    alias_target = raw.get("alias_target")
    alias_of = None
    if isinstance(alias_target, dict):
        alias_of = alias_target.get("slug") or alias_target.get("id")
    elif isinstance(alias_target, str):
        alias_of = alias_target
    url_id = alias_of if is_alias and alias_of else model_id
    supported = raw.get("supported_parameters") or []
    description = (raw.get("description") or "").strip()
    if len(description) > 360:
        description = description[:357].rstrip() + "..."
    return {
        "id": model_id,
        "name": raw.get("name") or model_id,
        "provider": slug,
        "provider_name": provider_display.get(slug, slug),
        "canonical_slug": raw.get("canonical_slug"),
        "is_alias": is_alias,
        "alias_of": alias_of if is_alias else None,
        "variant": variant,
        "is_free": is_free,
        "is_zero_priced": zero_priced,
        "is_variable_priced": is_variable_priced,
        "is_open_weight": bool(raw.get("is_open_weight", False)),
        "context_length": raw.get("context_length"),
        "max_completion_tokens": top.get("max_completion_tokens"),
        "top_provider_context_length": top.get("context_length"),
        "is_moderated": top.get("is_moderated"),
        "modality": arch.get("modality"),
        "input_modalities": arch.get("input_modalities") or [],
        "output_modalities": arch.get("output_modalities") or [],
        "tokenizer": arch.get("tokenizer"),
        "pricing": pricing,
        "price_overrides_count": len(pricing.get("overrides") or []),
        "supports_tools": "tools" in supported,
        "supports_structured_outputs": "structured_outputs" in supported,
        "supports_reasoning": "reasoning" in supported or bool(raw.get("reasoning")),
        "created_ts": raw.get("created"),
        "created": _iso(raw.get("created")),
        "knowledge_cutoff": raw.get("knowledge_cutoff"),
        "expiration_date": raw.get("expiration_date"),
        "openrouter_url": f"https://openrouter.ai/{url_id}",
        "description": description,
        "fetched_at": fetched_at,
    }


def compute_stats(all_models: list[dict[str, Any]], raw_count: int) -> dict[str, Any]:
    canonical = [m for m in all_models if not m["is_alias"]]
    free_all = [m for m in all_models if m["is_free"]]
    free_canonical = [m for m in canonical if m["is_free"]]
    providers = sorted({m["provider"] for m in canonical})
    variants = Counter(m["variant"] or "standard" for m in canonical)
    zero_non_free = [m for m in canonical if m["is_zero_priced"] and not m["is_free"]]
    return {
        "api_entries_total": raw_count,
        "entries_total": len(all_models),
        "canonical_models": len(canonical),
        "alias_entries": len(all_models) - len(canonical),
        "providers": len(providers),
        "free_entries": len(free_all),
        "free_canonical_models": len(free_canonical),
        "free_alias_entries": len(free_all) - len(free_canonical),
        "zero_priced_but_not_free": len(zero_non_free),
        "variable_priced_canonical": sum(1 for m in canonical if m["is_variable_priced"]),
        "variants_canonical": dict(variants),
        "open_weight_canonical": sum(1 for m in canonical if m["is_open_weight"]),
        "models_with_price_overrides": sum(1 for m in canonical if m["price_overrides_count"] > 0),
    }


def build_providers_index(all_models: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_provider: dict[str, dict[str, Any]] = {}
    for m in all_models:
        if m["is_alias"]:
            continue
        entry = by_provider.setdefault(
            m["provider"],
            {"slug": m["provider"], "name": m["provider_name"], "model_count": 0, "free_count": 0},
        )
        entry["model_count"] += 1
        if m["is_free"]:
            entry["free_count"] += 1
    return sorted(by_provider.values(), key=lambda x: (-x["model_count"], x["slug"]))


# --------------------------------------------------------------------------- #
# Free tiers
# --------------------------------------------------------------------------- #
def build_free_tiers(
    all_models: list[dict[str, Any]], policy: dict[str, Any], fetched_at: str
) -> dict[str, Any]:
    free = [m for m in all_models if m["is_free"]]
    tiers = []
    for m in sorted(free, key=lambda x: (x["is_alias"], -(x["context_length"] or 0), x["id"])):
        is_free_variant = m["variant"] == "free"
        tiers.append(
            {
                "id": m["id"],
                "name": m["name"],
                "provider": m["provider"],
                "provider_name": m["provider_name"],
                "is_alias": m["is_alias"],
                "alias_of": m["alias_of"],
                "context_length": m["context_length"],
                "max_completion_tokens": m["max_completion_tokens"],
                "modality": m["modality"],
                "input_modalities": m["input_modalities"],
                "output_modalities": m["output_modalities"],
                "is_open_weight": m["is_open_weight"],
                "pricing": {
                    "input_per_1m": m["pricing"]["input_per_1m"],
                    "output_per_1m": m["pricing"]["output_per_1m"],
                    "cache_read_per_1m": m["pricing"]["cache_read_per_1m"],
                },
                "rate_limit_group": (
                    "openrouter_free_variant" if is_free_variant else "openrouter_free_router"
                ),
                "rate_limit_note": (
                    "OpenRouter free-model limits apply to :free variant IDs: 20 req/min; 50 req/day "
                    "(<10 credits purchased) or 1,000 req/day (>=10 credits)."
                    if is_free_variant
                    else "Free Models Router (openrouter/free): auto-selects free models at $0. "
                    "Use the same free-model request caps as a guide (not a :free ID)."
                ),
                "created": m["created"],
                "openrouter_url": m["openrouter_url"],
                "description": m["description"],
                "fetched_at": fetched_at,
            }
        )
    return {
        "schema_version": "1.0",
        "generated_at": fetched_at,
        "source": {
            "name": "OpenRouter Models API",
            "url": API_URL,
            "fetched_at": fetched_at,
            "definition": "is_free = id ends with ':free', OR input & output price are $0 and no per-request fee is set (catches openrouter/free). Per-request-only media models (e.g. Lyria) are zero-priced per token but NOT counted as free.",
        },
        "stats": {
            "free_entries": len(tiers),
            "free_canonical_models": sum(1 for t in tiers if not t["is_alias"]),
            "free_alias_entries": sum(1 for t in tiers if t["is_alias"]),
            "providers_with_free_models": len({t["provider"] for t in tiers if not t["is_alias"]}),
        },
        "rate_limit_policy": policy,
        "free_tiers": tiers,
        "sponsors": None,  # filled by build_sites when rendering site data
    }


# --------------------------------------------------------------------------- #
# Provider endpoints (real data for compare_providers)
# --------------------------------------------------------------------------- #
def summarize_endpoint_prices(eps: list[dict[str, Any]]) -> dict[str, Any]:
    inputs = [e["pricing"]["input_per_1m"] for e in eps if e["pricing"].get("input_per_1m") is not None]
    outputs = [e["pricing"]["output_per_1m"] for e in eps if e["pricing"].get("output_per_1m") is not None]
    if not inputs:
        return {}
    cheapest = min(
        eps,
        key=lambda e: (
            e["pricing"].get("input_per_1m") if e["pricing"].get("input_per_1m") is not None else 1e9,
            e["pricing"].get("output_per_1m") if e["pricing"].get("output_per_1m") is not None else 1e9,
        ),
    )
    return {
        "endpoints": len(eps),
        "providers": len({e["provider_name"] for e in eps}),
        "min_input_per_1m": min(inputs),
        "max_input_per_1m": max(inputs),
        "median_input_per_1m": round(statistics.median(inputs), 6),
        "min_output_per_1m": min(outputs) if outputs else None,
        "max_output_per_1m": max(outputs) if outputs else None,
        "cheapest_endpoint": {
            "provider_name": cheapest["provider_name"],
            "service_tier": cheapest.get("service_tier"),
            "input_per_1m": cheapest["pricing"].get("input_per_1m"),
            "output_per_1m": cheapest["pricing"].get("output_per_1m"),
        },
    }


def fetch_endpoints_for_models(model_ids: list[str], timeout: int = 25, pause: float = 1.2) -> tuple[dict[str, Any], list[str]]:
    out: dict[str, Any] = {}
    errors: list[str] = []
    for i, model_id in enumerate(model_ids):
        url = ENDPOINTS_URL.format(model_id=model_id)
        try:
            payload, status = http_get_json(url, timeout=timeout, retries=3, backoff=2.5)
            data = payload.get("data") or {}
            raw_eps = data.get("endpoints") or []
            eps = []
            for ep in raw_eps:
                pricing = convert_pricing(ep.get("pricing") or {})
                eps.append(
                    {
                        "provider_name": ep.get("provider_name"),
                        "tag": ep.get("tag"),
                        "name": ep.get("name"),
                        "service_tier": ep.get("service_tier"),
                        "quantization": ep.get("quantization"),
                        "status": ep.get("status"),
                        "context_length": ep.get("context_length"),
                        "max_completion_tokens": ep.get("max_completion_tokens"),
                        "max_prompt_tokens": ep.get("max_prompt_tokens"),
                        "pricing": {
                            "input_per_1m": pricing["input_per_1m"],
                            "output_per_1m": pricing["output_per_1m"],
                            "cache_read_per_1m": pricing["cache_read_per_1m"],
                            "cache_write_per_1m": pricing["cache_write_per_1m"],
                            "web_search_per_request_usd": pricing.get("web_search_per_request_usd"),
                            "overrides": pricing.get("overrides") or [],
                        },
                        "uptime_last_30m": ep.get("uptime_last_30m"),
                        "uptime_last_5m": ep.get("uptime_last_5m"),
                        "uptime_last_1d": ep.get("uptime_last_1d"),
                        "latency_last_30m": ep.get("latency_last_30m"),
                        "throughput_last_30m": ep.get("throughput_last_30m"),
                        "supports_implicit_caching": ep.get("supports_implicit_caching"),
                    }
                )
            out[model_id] = {
                "id": model_id,
                "name": data.get("name"),
                "source_url": url,
                "endpoint_count": len(eps),
                "summary": summarize_endpoint_prices(eps),
                "endpoints": eps,
            }
        except Exception as e:  # network failure for one model shouldn't kill the run
            errors.append(f"{model_id}: {type(e).__name__}: {e}")
        if i < len(model_ids) - 1:
            time.sleep(pause)
    return out, errors


# --------------------------------------------------------------------------- #
# Diffing
# --------------------------------------------------------------------------- #
SNAPSHOT_PRICE_FIELDS = [
    ("input_per_1m", "pricing", "input_per_1m"),
    ("output_per_1m", "pricing", "output_per_1m"),
    ("cache_read_per_1m", "pricing", "cache_read_per_1m"),
    ("cache_write_per_1m", "pricing", "cache_write_per_1m"),
]


def make_state(all_models: list[dict[str, Any]], fetched_at: str) -> dict[str, Any]:
    entries: dict[str, Any] = {}
    for m in all_models:
        if m["is_alias"]:
            continue
        entries[m["id"]] = {
            "name": m["name"],
            "provider": m["provider"],
            "variant": m["variant"],
            "is_free": m["is_free"],
            "is_variable_priced": m["is_variable_priced"],
            "context_length": m["context_length"],
            "max_completion_tokens": m["max_completion_tokens"],
            "price": {
                "input_per_1m": m["pricing"]["input_per_1m"],
                "output_per_1m": m["pricing"]["output_per_1m"],
                "cache_read_per_1m": m["pricing"]["cache_read_per_1m"],
                "cache_write_per_1m": m["pricing"]["cache_write_per_1m"],
            },
            "per_request_usd": m["pricing"].get("per_request_usd"),
        }
    return {"captured_at": fetched_at, "count": len(entries), "models": entries}


def diff_states(prev: dict[str, Any] | None, cur: dict[str, Any]) -> dict[str, Any]:
    if prev is None:
        return {
            "type": "initial_snapshot",
            "changed": False,
            "summary": {
                "models_compared": cur["count"],
                "added": 0,
                "removed": 0,
                "price_changes": 0,
                "context_changes": 0,
                "free_flag_changes": 0,
            },
            "changes": {"price": [], "added": [], "removed": [], "context": [], "free_flag": []},
        }
    prev_models = prev.get("models", {})
    cur_models = cur["models"]
    added = sorted(set(cur_models) - set(prev_models))
    removed = sorted(set(prev_models) - set(cur_models))
    price_changes: list[dict[str, Any]] = []
    context_changes: list[dict[str, Any]] = []
    free_flag_changes: list[dict[str, Any]] = []
    for mid in sorted(set(cur_models) & set(prev_models)):
        p, c = prev_models[mid], cur_models[mid]
        for field in ("input_per_1m", "output_per_1m", "cache_read_per_1m", "cache_write_per_1m"):
            old = (p.get("price") or {}).get(field)
            new = (c.get("price") or {}).get(field)
            if old != new:
                price_changes.append({"id": mid, "field": field, "old": old, "new": new})
        if p.get("per_request_usd") != c.get("per_request_usd"):
            price_changes.append({
                "id": mid, "field": "per_request_usd",
                "old": p.get("per_request_usd"), "new": c.get("per_request_usd"),
            })
        if p.get("context_length") != c.get("context_length"):
            context_changes.append({
                "id": mid, "field": "context_length",
                "old": p.get("context_length"), "new": c.get("context_length"),
            })
        if p.get("is_free") != c.get("is_free"):
            free_flag_changes.append({"id": mid, "old": p.get("is_free"), "new": c.get("is_free")})
    changed = bool(added or removed or price_changes or context_changes or free_flag_changes)
    return {
        "type": "price_diff" if changed else "no_change",
        "changed": changed,
        "summary": {
            "models_compared": len(cur_models),
            "added": len(added),
            "removed": len(removed),
            "price_changes": len(price_changes),
            "context_changes": len(context_changes),
            "free_flag_changes": len(free_flag_changes),
        },
        "changes": {
            "price": price_changes,
            "added": added,
            "removed": removed,
            "context": context_changes,
            "free_flag": free_flag_changes,
        },
    }


def update_diff_log(out_dir: Path, fetched_at: str, state: dict[str, Any]) -> dict[str, Any]:
    snapshots_dir = out_dir / "data" / "snapshots"
    snapshots_dir.mkdir(parents=True, exist_ok=True)
    latest_path = snapshots_dir / "latest.json"
    prev_state = None
    if latest_path.exists():
        try:
            prev_state = json.loads(latest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            prev_state = None
    diff = diff_states(prev_state, state)
    log_path = out_dir / "data" / "diff_log.json"
    if log_path.exists():
        log = json.loads(log_path.read_text(encoding="utf-8"))
    else:
        log = {
            "schema_version": "1.0",
            "source": {"name": "OpenRouter Models API", "url": API_URL},
            "created_at": fetched_at,
            "entries": [],
        }
    entry = {
        "run_id": fetched_at,
        "baseline_snapshot_created": prev_state is None,
        "type": diff["type"],
        "changed": diff["changed"],
        "summary": diff["summary"],
        "changes": diff["changes"],
        "compared_against": prev_state.get("captured_at") if prev_state else None,
    }
    log["entries"].append(entry)
    log["updated_at"] = fetched_at
    log["source"]["url"] = API_URL
    log["note"] = (
        "Each run compares normalized prices/context/free flags by canonical model id against "
        "data/snapshots/latest.json (alias entries starting with '~' are excluded from diffs). "
        "The first entry is the baseline snapshot."
    )
    log_path.write_text(json.dumps(log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    latest_path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return entry


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch OpenRouter model pricing and rebuild the AI Pricing Network MVP.")
    parser.add_argument("--project-root", default=str(PROJECT_ROOT), help="Project folder (default: parent of scripts/)")
    parser.add_argument("--api-url", default=API_URL)
    parser.add_argument("--raw-file", help="Use a saved OpenRouter /models JSON response instead of the network")
    parser.add_argument("--skip-endpoints", action="store_true", help="Do not fetch per-provider endpoint data")
    parser.add_argument("--no-build", action="store_true", help="Skip regenerating sites/ and api/network.json")
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args(argv)

    root = Path(args.project_root).resolve()
    data_dir = root / "data"
    (data_dir / "raw").mkdir(parents=True, exist_ok=True)
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1) Fetch or load raw API response
    if args.raw_file:
        raw_payload = json.loads(Path(args.raw_file).read_text(encoding="utf-8"))
        http_status = 200
        source_mode = f"offline raw file {args.raw_file}"
    else:
        try:
            raw_payload, http_status = http_get_json(args.api_url, timeout=args.timeout)
        except Exception as e:
            print(f"[FATAL] OpenRouter fetch failed: {type(e).__name__}: {e}", file=sys.stderr)
            print("No data files were modified. Existing data/ files (if any) are untouched.", file=sys.stderr)
            return 2
        source_mode = "live network fetch"
    raw_models = raw_payload.get("data")
    if not isinstance(raw_models, list) or not raw_models:
        print("[FATAL] Unexpected API response: 'data' missing or empty. No data files modified.", file=sys.stderr)
        return 3
    if not args.raw_file:
        (data_dir / "raw" / "openrouter_models.json").write_text(
            json.dumps(raw_payload, ensure_ascii=False), encoding="utf-8"
        )
    raw_count = len(raw_models)
    total_count_reported = raw_payload.get("total_count")

    # 2) Normalize
    provider_display = build_provider_display(raw_models)
    models = [normalize_model(m, provider_display, fetched_at) for m in raw_models]
    stats = compute_stats(models, raw_count)
    providers_index = build_providers_index(models)
    sponsors_cfg = load_json(root / "config" / "sponsors.json", {})

    # 3) data/models.json
    models_doc = {
        "schema_version": "1.0",
        "generated_at": fetched_at,
        "currency": "USD",
        "unit": "USD per 1,000,000 tokens (per_1m) unless a field name says per_request",
        "source": {
            "name": "OpenRouter Models API",
            "url": args.api_url,
            "fetched_at": fetched_at,
            "http_status": http_status,
            "source_mode": source_mode,
            "entries_returned": raw_count,
            "total_count_field": total_count_reported,
            "conversion": "OpenRouter pricing values are USD per token; multiplied by 1,000,000 and rounded to 6 decimals. raw_per_token keeps the original strings.",
            "notes": [
                "No prices are synthesized or estimated. Every number comes from the API response or official OpenRouter docs.",
                "'~' prefixed IDs are OpenRouter aliases (e.g. -latest) and are flagged is_alias=true; stats count canonical IDs separately.",
                "Suffix variants: ':batch' (batch pricing), ':tee' (TEE pricing), ':free' (free variant).",
                "price_overrides lists tiered conditions from the API (long-context thresholds, UTC time-of-day/day pricing).",
                "OpenRouter reports -1 for route-dependent pricing (auto/Pareto routers). Those are NOT prices: per_1m values are null, raw_per_token keeps '-1', and is_variable_priced=true.",
            ],
        },
        "stats": stats,
        "data_dictionary": {
            "pricing.input_per_1m": "USD per 1M input tokens",
            "pricing.output_per_1m": "USD per 1M output tokens",
            "pricing.cache_read_per_1m": "USD per 1M cached input tokens (null if not offered)",
            "pricing.cache_write_per_1m": "USD per 1M cache-write tokens (null if not offered)",
            "pricing.per_request_usd": "USD per request (set for per-request billed media models such as Lyria)",
            "pricing.web_search_per_request_usd": "USD per web search request when the model offers web search",
            "pricing.extras_per_1m": "Additional per-1M modality prices when the API lists them (image/audio/reasoning output)",
            "pricing.overrides": "Conditional prices (min_prompt_tokens, utc_days/utc_start/utc_end)",
            "is_free": ":free variant OR $0 input+output with no per-request fee",
            "is_zero_priced": "input and output are both $0 (may still have a per-request fee)",
            "is_variable_priced": "OpenRouter returned a negative (-1) sentinel: pricing depends on the routed model. per_1m values are null, not negative; raw_per_token keeps the sentinel.",
        },
        "providers": providers_index,
        "sponsors": si.sponsor_summary_for_data(sponsors_cfg, "llm-pricing", ["top", "inline", "hosting"]),
        "models": models,
    }
    (data_dir / "models.json").write_text(json.dumps(models_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 4) data/free_tiers.json
    policy = load_json(root / "config" / "free_tier_policy.json", {})
    free_doc = build_free_tiers(models, policy, fetched_at)
    free_doc["sponsors"] = si.sponsor_summary_for_data(sponsors_cfg, "free-tiers", ["top", "inline", "hosting"])
    (data_dir / "free_tiers.json").write_text(json.dumps(free_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 5) data/endpoints.json (real per-provider endpoints for featured models)
    featured = load_json(root / "config" / "featured.json", {}) or {}
    endpoint_ids = [mid for mid in featured.get("endpoint_models", []) if any(m["id"] == mid for m in models)]
    endpoints_path = data_dir / "endpoints.json"
    endpoint_errors: list[str] = []
    if not args.skip_endpoints:
        fetched_eps, endpoint_errors = fetch_endpoints_for_models(endpoint_ids, timeout=max(args.timeout, 20))
        if fetched_eps:
            existing = load_json(endpoints_path, {}) or {}
            merged = dict(existing.get("models") or {})
            merged.update(fetched_eps)
            # Keep only IDs that still exist in the current catalog
            valid_ids = {m["id"] for m in models}
            merged = {k: v for k, v in merged.items() if k in valid_ids}
            endpoints_doc = {
                "schema_version": "1.0",
                "generated_at": fetched_at,
                "source": {
                    "name": "OpenRouter Model Endpoints API",
                    "url_template": ENDPOINTS_URL,
                    "fetched_at": fetched_at,
                    "note": "Per-provider serving endpoints (provider_name, service_tier, quantization, uptime, per-1M prices) for featured models. Prices converted from USD/token to USD/1M tokens.",
                },
                "models": dict(sorted(merged.items())),
                "errors": endpoint_errors,
            }
            endpoints_path.write_text(json.dumps(endpoints_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        elif endpoint_errors:
            print("[WARN] Endpoint fetch failed for all models; keeping existing endpoints.json if present:", endpoint_errors[:2], file=sys.stderr)
    elif not endpoints_path.exists():
        endpoints_doc = {
            "schema_version": "1.0",
            "generated_at": fetched_at,
            "source": {"name": "OpenRouter Model Endpoints API", "url_template": ENDPOINTS_URL, "fetched_at": None},
            "models": {},
            "errors": ["endpoints skipped with --skip-endpoints"],
        }
        endpoints_path.write_text(json.dumps(endpoints_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # 6) Diff log + snapshot
    state = make_state(models, fetched_at)
    entry = update_diff_log(root, fetched_at, state)

    # 7) Build sites + api
    build_summary = None
    if not args.no_build:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import build_sites  # type: ignore

        build_summary = build_sites.build_all(root)

    summary = {
        "ok": True,
        "fetched_at": fetched_at,
        "source_mode": source_mode,
        "http_status": http_status,
        "api_entries_total": raw_count,
        "stats": stats,
        "diff_entry": entry,
        "endpoints_models_cached": len(load_json(endpoints_path, {}).get("models") or {}),
        "endpoint_errors": endpoint_errors,
        "build": build_summary,
        "sponsors_configured_slots": len(sponsors_cfg.get("slots") or []),
        "sponsors_active_slots": sum(1 for s in sponsors_cfg.get("slots") or [] if s.get("active")),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
