"""Contextual sponsor slot matching / rendering / redirect helpers.

Sponsor configuration lives in config/sponsors.json. Every slot defaults to
active=false with placeholder affiliate IDs. Inactive slots are never rendered
to visitors (only an HTML comment marks the injection point) and inactive
/go/{provider} redirect pages refuse to redirect.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SPONSORS_PATH = PROJECT_ROOT / "config" / "sponsors.json"


def load_sponsors(path: Path | None = None) -> dict[str, Any]:
    with open(path or SPONSORS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _context_matches(slot: dict[str, Any], context: dict[str, Any] | None) -> bool:
    rule = slot.get("context") or {}
    ctx = context or {}
    providers = rule.get("providers")
    if providers:
        target_providers = set()
        if "provider" in ctx and ctx["provider"]:
            target_providers.add(str(ctx["provider"]).lower())
        if "providers" in ctx and ctx["providers"]:
            target_providers.update(str(p).lower() for p in ctx["providers"])
        if "*" not in providers and not (set(p.lower() for p in providers) & target_providers):
            return False
    tags = rule.get("tags")
    if tags:
        target_tags = set(ctx.get("tags") or [])
        if "*" not in tags and not (set(tags) & target_tags):
            return False
    return True


def active_slots(
    cfg: dict[str, Any],
    site: str,
    placement: str,
    context: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Return slots for a site/placement that are active AND context-matched."""
    out = []
    for slot in cfg.get("slots", []):
        if slot.get("site") != site or slot.get("placement") != placement:
            continue
        if not slot.get("active", cfg.get("default_active", False)):
            continue
        if not _context_matches(slot, context):
            continue
        out.append(slot)
    return out


def configured_slots(cfg: dict[str, Any], site: str, placement: str | None = None) -> list[dict[str, Any]]:
    out = []
    for slot in cfg.get("slots", []):
        if slot.get("site") != site:
            continue
        if placement is not None and slot.get("placement") != placement:
            continue
        out.append(slot)
    return out


def sponsor_url(slot: dict[str, Any], relative: bool = True, link_prefix: str | None = None) -> str:
    if link_prefix is not None:
        prefix = link_prefix
    elif relative:
        prefix = "go/"
    else:
        prefix = "/go/"
    return prefix + str(slot["provider"]) + "/"


AFFILIATE_DISCLOSURE = (
    "Affiliate link — we may earn a commission if you sign up through this link, "
    "at no extra cost to you."
)


def render_slot_html(
    slot: dict[str, Any], site_disclosure: str = "Sponsored", link_prefix: str = "go/"
) -> str:
    """Render one active sponsor slot as a labeled, disclosure-bearing aside."""
    url = sponsor_url(slot, link_prefix=link_prefix)
    title = html.escape(slot.get("headline", ""))
    body = html.escape(slot.get("body", ""))
    cta = html.escape(slot.get("cta", "Learn more"))
    name = html.escape(slot.get("sponsor_name", slot.get("provider", "")))
    slot_id = html.escape(slot.get("slot_id", ""))
    label = f"{site_disclosure} · Affiliate link"
    return (
        f'<aside class="sponsor-card" data-slot-id="{slot_id}" data-affiliate="true" aria-label="{html.escape(label)}">'
        f'<div class="sponsor-label">{html.escape(label)}</div>'
        f'<div class="sponsor-body">'
        f'<div><div class="sponsor-headline">{title}</div>'
        f'<p>{body} <span class="sponsor-name">via {name}</span></p>'
        f'<p class="sponsor-affiliate-note">{html.escape(AFFILIATE_DISCLOSURE)}</p></div>'
        f'<a class="sponsor-cta" href="{html.escape(url)}" rel="sponsored nofollow noopener" '
        f'target="_blank">{cta} &rarr;</a>'
        f'</div></aside>'
    )


def render_slot_area(
    cfg: dict[str, Any],
    site: str,
    placement: str,
    context: dict[str, Any] | None = None,
    site_disclosure: str = "Sponsored",
    link_prefix: str = "go/",
) -> str:
    """Return active slot HTML, or an HTML comment marking the (inactive) slot."""
    slots = active_slots(cfg, site, placement, context)
    if slots:
        return "\n".join(render_slot_html(s, site_disclosure, link_prefix=link_prefix) for s in slots)
    ids = [s.get("slot_id", "?") for s in configured_slots(cfg, site, placement)]
    if ids:
        return f"<!-- sponsor-slot: {', '.join(ids)} (configured, inactive placeholder - not rendered) -->"
    return f"<!-- sponsor-slot: {site}:{placement} (no slot configured) -->"


def _sponsor_entry(slot: dict[str, Any]) -> dict[str, Any]:
    return {
        "slot_id": slot.get("slot_id"),
        "provider": slot.get("provider"),
        "sponsor_name": slot.get("sponsor_name"),
        "headline": slot.get("headline"),
        "body": slot.get("body"),
        "cta": slot.get("cta"),
        "url": "/go/" + str(slot.get("provider")),  # canonical /go/{provider}
        "active": True,
        "affiliate_id_status": (
            "placeholder"
            if "REPLACE_WITH" in str(slot.get("affiliate_id", ""))
            else "configured"
        ),
        "rel": "sponsored nofollow noopener",
    }


def sponsor_block(
    cfg: dict[str, Any],
    site: str,
    placement: str | None = None,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """JSON/MCP-safe sponsor payload. Only active, matched slots are listed."""
    slots = []
    for slot in cfg.get("slots", []):
        if slot.get("site") != site:
            continue
        if placement is not None and slot.get("placement") != placement:
            continue
        if not slot.get("active", cfg.get("default_active", False)):
            continue
        if not _context_matches(slot, context):
            continue
        slots.append(_sponsor_entry(slot))
    return {
        "disclosure": cfg.get("disclosure", "Sponsored placements are labeled."),
        "slots": slots,
    }


def sponsor_summary_for_data(cfg: dict[str, Any], site: str, placements: list[str]) -> dict[str, Any]:
    """Transparency block written into site data.json files."""
    configured = []
    for slot in configured_slots(cfg, site):
        configured.append(
            {
                "slot_id": slot.get("slot_id"),
                "placement": slot.get("placement"),
                "provider": slot.get("provider"),
                "active": bool(slot.get("active", cfg.get("default_active", False))),
                "affiliate_id": slot.get("affiliate_id"),
                "affiliate_id_status": (
                    "placeholder"
                    if "REPLACE_WITH" in str(slot.get("affiliate_id", ""))
                    else "configured"
                ),
                "redirect": f"/go/{slot.get('provider')}",
                "placement_wired": slot.get("placement") in placements or str(slot.get("placement", "")).startswith("mcp:"),
            }
        )
    active = []
    for placement in placements:
        active.extend(sponsor_block(cfg, site, placement)["slots"])
    return {
        "disclosure": cfg.get("disclosure"),
        "default_active": cfg.get("default_active", False),
        "active_slots": active,
        "configured_slots": configured,
        "note": "Slots default to active=false with placeholder affiliate IDs. Only active, context-matched slots render publicly (labeled 'Sponsored · Affiliate link'); inactive slots are omitted and their redirect pages do not redirect.",
    }


def redirect_page_html(provider: str, entry: dict[str, Any], site_name: str) -> str:
    """Build a /go/{provider} page. Redirects only when active and ID is real."""
    label = html.escape(entry.get("label", provider))
    target = str(entry.get("target_url", ""))
    is_active = bool(entry.get("active", False)) and "REPLACE_WITH" not in target and "PLACEHOLDER" not in target.upper()
    if is_active:
        t = html.escape(target, quote=True)
        return (
            "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"robots\" content=\"noindex,nofollow\">"
            f"<title>Redirecting to {label}</title>"
            f"<link rel=\"canonical\" href=\"{t}\">"
            f"<meta http-equiv=\"refresh\" content=\"0;url={t}\">"
            "<script>location.replace(" + json.dumps(target) + ");</script>"
            "</head><body>"
            f"<p>Redirecting to <a href=\"{t}\" rel=\"sponsored nofollow noopener\">{label}</a>&hellip;</p>"
            "</body></html>"
        )
    return (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"robots\" content=\"noindex,nofollow\">"
        f"<title>Sponsor link inactive - {label}</title>"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<style>body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:640px;"
        "margin:12vh auto;padding:0 20px;color:#0f172a;line-height:1.55}"
        ".tag{display:inline-block;background:#fef3c7;color:#92400e;border:1px solid #fcd34d;"
        "border-radius:999px;padding:2px 10px;font-size:12px;font-weight:700;letter-spacing:.04em}"
        "code{background:#f1f5f9;border-radius:4px;padding:1px 5px}</style></head><body>"
        f"<span class=\"tag\">SPONSOR LINK INACTIVE (PLACEHOLDER)</span>"
        f"<h1>{label} redirect is not enabled</h1>"
        f"<p>This demo build ships with <code>active: false</code> and a placeholder affiliate ID "
        f"for the <code>{html.escape(provider)}</code> redirect in <code>config/sponsors.json</code>. "
        "No redirect was performed.</p>"
        f"<p>Site: {html.escape(site_name)}. Replace the placeholder affiliate ID, set "
        "<code>active: true</code>, and rebuild to enable this link.</p>"
        "<p><a href=\"../../index.html\">&larr; Back to the index</a></p>"
        "</body></html>"
    )
