#!/usr/bin/env python3
"""Render the three interlinked static sites, their data.json / llms.txt /
index.md files, /go/{provider} redirect pages, and api/network.json from the
data files produced by fetch_openrouter.py.

All prices shown come from data/models.json (live OpenRouter API).
GPU cloud rates come from data/gpu_rates.json (live verified public provider APIs / pricing pages).
"""
from __future__ import annotations

import csv
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import sponsor_inject as si  # noqa: E402

PROJECT_ROOT = SCRIPT_DIR.parent

SITE_ORDER = ["llm-pricing", "free-tiers", "gpu-rates"]

ORGANIZATION_NAME = "AI Pricing Network"
REPO_URL = "https://github.com/champzzang77/ai-pricing-network"
# No separate LICENSE file is published in the repository, so Dataset JSON-LD
# points its `license` field at the public repository (publication + terms source).
DATASET_LICENSE_URL = REPO_URL

AI_CRAWLERS = [
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "ClaudeBot",
    "Claude-User",
    "Claude-SearchBot",
    "anthropic-ai",
    "PerplexityBot",
    "Perplexity-User",
    "Google-Extended",
    "Applebot-Extended",
    "Amazonbot",
    "Bytespider",
    "CCBot",
    "cohere-ai",
    "meta-externalagent",
    "DuckAssistBot",
]

ANALYTICS_PLACEHOLDER_MARKERS = ("REPLACE_WITH", "PLACEHOLDER", "YOUR_", "TODO", "CHANGEME")


def site_base_url(sites_cfg: dict[str, Any]) -> str:
    """Absolute base URL of the published network (no trailing slash), or ''."""
    base = sites_cfg.get("site_base_url")
    if base:
        return str(base).rstrip("/")
    root = str(sites_cfg.get("root_url") or "")
    if root.startswith("http"):
        return root.rstrip("/")
    return ""


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def esc(v: Any) -> str:
    return html.escape("" if v is None else str(v), quote=True)


# --------------------------------------------------------------------------- #
# SEO / analytics helpers (no external requests unless analytics is enabled)
# --------------------------------------------------------------------------- #
_ISO_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def iso_lastmod(value: Any, fallback: str) -> str:
    """Return a W3C ISO-8601 UTC timestamp (YYYY-MM-DDTHH:MM:SSZ) for sitemap lastmod."""
    text = str(value or "").strip()
    if _ISO_UTC_RE.match(text):
        return text
    if re.match(r"^\d{4}-\d{2}-\d{2}", text):
        return text[:10]
    fb = str(fallback or "").strip()
    if _ISO_UTC_RE.match(fb):
        return fb
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def max_iso(*values: Any) -> str:
    vals = [str(v) for v in values if v and _ISO_UTC_RE.match(str(v))]
    return max(vals) if vals else datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean_analytics_value(value: Any, pattern: str) -> str:
    """Trim + validate a credential; empty/placeholder/malformed values yield ''."""
    text = str(value or "").strip()
    if not text:
        return ""
    if any(marker in text.upper() for marker in ANALYTICS_PLACEHOLDER_MARKERS):
        return ""
    if not re.match(pattern, text):
        return ""
    return text


def analytics_script_html(analytics_cfg: dict[str, Any] | None) -> str:
    """Return the analytics <script> snippet ONLY when analytics is explicitly enabled
    with a real credential. Disabled/empty/placeholder config returns '' (zero external requests)."""
    cfg = analytics_cfg or {}
    if cfg.get("enabled") is not True:
        return ""
    provider = str(cfg.get("provider") or "").strip().lower()
    if provider in ("cloudflare_web_analytics", "cloudflare"):
        section = cfg.get("cloudflare_web_analytics") or {}
        token = _clean_analytics_value(
            section.get("beacon_token") or cfg.get("beacon_token"), r"^[A-Za-z0-9_-]{8,128}$"
        )
        if not token:
            return ""
        payload = json.dumps({"token": token}, ensure_ascii=False)
        return (
            '<script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
            f"data-cf-beacon='{payload}'></script>"
        )
    if provider == "goatcounter":
        section = cfg.get("goatcounter") or {}
        code = _clean_analytics_value(
            section.get("site_code") or cfg.get("site_code"), r"^[a-z0-9][a-z0-9-]{1,62}$"
        )
        if not code:
            return ""
        return (
            f'<script data-goatcounter="https://{code}.goatcounter.com/count" async '
            'src="https://gc.zgo.at/count.js"></script>'
        )
    return ""


def json_ld_script_html(obj: Any) -> str:
    if not obj:
        return ""
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">{raw}</script>'


def render_head_seo(
    *,
    sites_cfg: dict[str, Any],
    canonical_url: str,
    title: str,
    description: str,
    json_ld: dict[str, Any] | None = None,
    analytics_cfg: dict[str, Any] | None = None,
    og_type: str = "website",
) -> str:
    """Canonical, description, Open Graph, Twitter Card, JSON-LD, analytics slot."""
    site_name = sites_cfg["network_name"]
    parts = [
        f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{esc(canonical_url)}">',
        f'<meta property="og:site_name" content="{esc(site_name)}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(description)}">',
        f'<meta property="og:url" content="{esc(canonical_url)}">',
        f'<meta property="og:type" content="{esc(og_type)}">',
        '<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(description)}">',
    ]
    ld = json_ld_script_html(json_ld)
    if ld:
        parts.append(ld)
    analytics = analytics_script_html(analytics_cfg)
    if analytics:
        parts.append(analytics)
    return "\n".join(parts)


def make_dataset_json_ld(
    *,
    sites_cfg: dict[str, Any],
    slug: str,
    name: str,
    description: str,
    date_modified: str,
    keywords: list[str],
) -> dict[str, Any]:
    base = site_public_url(sites_cfg, slug)
    hub_url = (site_base_url(sites_cfg) + "/") if site_base_url(sites_cfg) else "/"
    org = {"@type": "Organization", "@id": hub_url + "#organization", "name": ORGANIZATION_NAME, "url": hub_url}
    return {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": name,
        "description": description,
        "url": base,
        "isAccessibleForFree": True,
        "license": DATASET_LICENSE_URL,
        "creator": org,
        "publisher": org,
        "dateModified": date_modified,
        "keywords": keywords,
        "distribution": [
            {
                "@type": "DataDownload",
                "encodingFormat": "application/json",
                "contentUrl": base + "data.json",
            },
            {
                "@type": "DataDownload",
                "encodingFormat": "text/csv",
                "contentUrl": base + "data.csv",
            },
        ],
    }


def write_csv_rows(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        for row in rows:
            w.writerow(["" if v is None else v for v in row])


def fmt_usd(v: Any, dash: str = "—") -> str:
    if v is None:
        return dash
    try:
        v = float(v)
    except (TypeError, ValueError):
        return dash
    if v == 0:
        return "$0.00"
    s = f"{v:.6f}".rstrip("0")
    if "." in s:
        whole, frac = s.split(".", 1)
        frac = frac.ljust(2, "0")
    else:
        whole, frac = s, "00"
    if v >= 1:
        return f"${float(v):,.2f}"
    return f"${whole}.{frac}"


def fmt_int(n: Any) -> str:
    if n is None:
        return "—"
    try:
        return f"{int(n):,}"
    except (TypeError, ValueError):
        return "—"


def fmt_ctx(n: Any) -> str:
    if n is None:
        return "—"
    n = int(n)
    if n >= 1_000_000:
        return f"{n/1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n/1_000:.0f}K"
    return str(n)


def fmt_time(iso: str | None) -> str:
    if not iso:
        return "—"
    return iso.replace("T", " ").replace("Z", " UTC")


def fmt_date(iso: str | None) -> str:
    if not iso:
        return "—"
    return str(iso)[:10]


def site_public_url(sites_cfg: dict[str, Any], slug: str) -> str:
    site = sites_cfg["sites"][slug]
    url = site.get("public_url") or f"{sites_cfg.get('root_url', '/sites').rstrip('/')}/{slug}/"
    if not url.endswith("/"):
        url += "/"
    return url


def site_href(sites_cfg: dict[str, Any], slug: str) -> str:
    return site_public_url(sites_cfg, slug) + "index.html"


def network_links(sites_cfg: dict[str, Any], exclude: str | None = None) -> list[dict[str, Any]]:
    out = []
    for slug in SITE_ORDER:
        if slug == exclude:
            continue
        site = sites_cfg["sites"][slug]
        base = site_public_url(sites_cfg, slug)
        out.append(
            {
                "slug": slug,
                "title": site["title"],
                "short": site["short"],
                "description": site["description"],
                "url": base + "index.html",
                "data_url": base + "data.json",
                "llms_txt_url": base + "llms.txt",
                "index_md_url": base + "index.md",
            }
        )
    return out


def own_links(sites_cfg: dict[str, Any], slug: str) -> dict[str, str]:
    base = site_public_url(sites_cfg, slug)
    return {
        "html": base + "index.html",
        "data_json": base + "data.json",
        "data_csv": base + "data.csv",
        "llms_txt": base + "llms.txt",
        "index_md": base + "index.md",
        "redirect_base": base + "go/{provider}/",
    }


# --------------------------------------------------------------------------- #
# Shared CSS / layout
# --------------------------------------------------------------------------- #
CSS = r"""
:root{
  --bg:#f6f8fb; --surface:#ffffff; --ink:#0f172a; --muted:#5b6b83; --line:#e2e8f0;
  --accent:#4338ca; --accent-soft:#eef2ff; --good:#0f766e; --good-soft:#ccfbf1;
  --warn:#92400e; --warn-soft:#fef3c7; --warn-line:#fcd34d; --free:#15803d; --free-soft:#dcfce7;
  --radius:14px; --mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",Arial,sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
code{font-family:var(--mono);font-size:.86em;background:#eef2f7;border-radius:5px;padding:1px 5px;color:#1e293b;word-break:break-all}
.wrap{max-width:1180px;margin:0 auto;padding:0 22px}
.topbar{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;gap:18px;min-height:58px;flex-wrap:wrap;padding-top:8px;padding-bottom:8px}
.brand{font-weight:800;font-size:16px;color:var(--ink);letter-spacing:-.01em;display:flex;align-items:center;gap:8px;white-space:nowrap}
.brand span.mark{display:inline-grid;place-items:center;width:26px;height:26px;border-radius:8px;background:var(--accent);color:#fff;font-size:13px}
nav.sites{display:flex;gap:6px;flex-wrap:wrap;flex:1}
nav.sites a{padding:6px 11px;border-radius:999px;color:var(--muted);font-size:14px;font-weight:600}
nav.sites a:hover{background:#eef2f7;text-decoration:none;color:var(--ink)}
nav.sites a.active{background:var(--accent-soft);color:var(--accent)}
.topbar .agent-pill{font-size:12.5px;font-weight:700;color:var(--accent);background:var(--accent-soft);border:1px solid #c7d2fe;padding:5px 10px;border-radius:999px;white-space:nowrap}
main{padding:34px 0 20px}
.hero{padding:8px 0 10px}
.eyebrow{font-size:12px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--accent);margin:0 0 8px}
h1{font-size:clamp(28px,4vw,42px);line-height:1.12;letter-spacing:-.025em;margin:0 0 12px}
.lede{font-size:17px;color:var(--muted);max-width:820px;margin:0 0 20px}
.meta-line{font-size:13px;color:var(--muted);margin:10px 0 0}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0 8px}
.stat{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px}
.stat .v{font-size:24px;font-weight:800;letter-spacing:-.02em;line-height:1.15}
.stat .l{font-size:12.5px;color:var(--muted);margin-top:3px}
section{margin:34px 0 0}
.sec-head{display:flex;align-items:baseline;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-bottom:12px}
h2{font-size:22px;letter-spacing:-.015em;margin:0}
h3{font-size:16.5px;margin:0 0 8px}
.sub{color:var(--muted);font-size:13.5px;margin:4px 0 0}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px}
.table-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden}
.table-scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{padding:9px 12px;text-align:left;border-bottom:1px solid #edf1f6;vertical-align:top}
thead th{background:#f8fafc;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:#64748b;font-weight:700;white-space:nowrap;position:sticky;top:0}
tbody tr:last-child td{border-bottom:none}
tbody tr:hover{background:#fafbff}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.model-name{font-weight:650;color:var(--ink)}
.model-id{font-family:var(--mono);font-size:11.5px;color:var(--muted);display:block;margin-top:1px}
.badges{display:inline-flex;gap:4px;flex-wrap:wrap;margin-left:4px;vertical-align:middle}
.badge{display:inline-block;font-size:10.5px;font-weight:700;letter-spacing:.03em;text-transform:uppercase;padding:1px 6px;border-radius:999px;border:1px solid var(--line);background:#f8fafc;color:#475569;white-space:nowrap}
.badge.free{background:var(--free-soft);color:var(--free);border-color:#86efac}
.badge.batch{background:#e0f2fe;color:#0369a1;border-color:#7dd3fc}
.badge.tee{background:#f3e8ff;color:#6b21a8;border-color:#d8b4fe}
.badge.open{background:#fff7ed;color:#9a3412;border-color:#fdba74}
.badge.tiered{background:var(--warn-soft);color:var(--warn);border-color:var(--warn-line)}
.badge.alias{background:#f1f5f9;color:#64748b}
.badge.live{background:var(--good-soft);color:var(--good);border-color:#5eead4}
.price-zero{color:var(--free);font-weight:700}
.note-small{font-size:12px;color:var(--muted);margin-top:8px}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;padding:14px 16px;border-bottom:1px solid var(--line);background:#fbfcfe}
.toolbar input,.toolbar select{font:inherit;font-size:14px;padding:8px 10px;border:1px solid #cbd5e1;border-radius:9px;background:#fff;color:var(--ink)}
.toolbar input{flex:1;min-width:220px}
.toolbar .count{font-size:13px;color:var(--muted);margin-left:auto;white-space:nowrap}
.sortbtn{cursor:pointer;user-select:none}
.sortbtn:hover{color:var(--accent)}
.sortbtn::after{content:" ↕";opacity:.4;font-size:10px}
.sortbtn.asc::after{content:" ↑";opacity:.8}
.sortbtn.desc::after{content:" ↓";opacity:.8}
.sponsor-card{background:linear-gradient(135deg,#fffbeb,#fff7ed);border:1px solid var(--warn-line);border-radius:var(--radius);padding:12px 16px;margin:18px 0;display:flex;flex-direction:column;gap:4px}
.sponsor-label{font-size:10.5px;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:var(--warn)}
.sponsor-body{display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.sponsor-headline{font-weight:750;font-size:15.5px}
.sponsor-body p{margin:2px 0 0;color:#78350f;font-size:13.5px}
.sponsor-name{opacity:.75}
.sponsor-cta{background:#b45309;color:#fff !important;font-weight:700;font-size:13.5px;padding:8px 14px;border-radius:999px;white-space:nowrap;text-decoration:none !important}
.sponsor-cta:hover{background:#92400e}
.sponsor-affiliate-note{font-size:12px;color:#92400e;margin:6px 0 0;max-width:640px}
.callout{border-radius:var(--radius);padding:14px 18px;border:1px solid var(--line);background:#f8fafc;font-size:14px}
.callout.warn{background:var(--warn-soft);border-color:var(--warn-line);color:#78350f}
.callout.warn strong{color:var(--warn)}
.callout.info{background:var(--accent-soft);border-color:#c7d2fe;color:#312e81}
.callout.ok{background:var(--good-soft);border-color:#5eead4;color:#115e59}
.banner-xl{border:2px dashed #d97706;background:#fffbeb;border-radius:18px;padding:20px 22px;margin:18px 0}
.banner-xl .tag{display:inline-block;background:#f59e0b;color:#1c1917;font-weight:800;font-size:11px;letter-spacing:.08em;text-transform:uppercase;padding:3px 9px;border-radius:999px}
.banner-xl h2{color:#78350f;margin:8px 0 4px}
.banner-xl p{margin:0;color:#78350f;font-size:14.5px}
.network-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.net-card{display:flex;flex-direction:column;gap:6px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px 18px}
.net-card .site-short{font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--accent)}
.net-card .t{font-size:16.5px;font-weight:750;letter-spacing:-.01em}
.net-card .d{font-size:13.5px;color:var(--muted);flex:1}
.net-card .links{display:flex;gap:10px;flex-wrap:wrap;font-size:13px;font-weight:600;margin-top:4px}
.agent-box{background:#0f172a;color:#e2e8f0;border-radius:var(--radius);padding:18px 20px}
.agent-box h2{color:#fff}
.agent-box p{color:#94a3b8;font-size:13.5px;margin:4px 0 12px}
.agent-links{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
.agent-links a{display:block;background:#1e293b;border:1px solid #334155;border-radius:10px;padding:10px 12px;color:#e2e8f0;font-size:13.5px;font-weight:600}
.agent-links a:hover{background:#273449;text-decoration:none;border-color:#6366f1}
.agent-links code{background:#0f172a;color:#a5b4fc}
.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.chip{background:#eef2f7;border-radius:999px;padding:4px 10px;font-size:12.5px;color:#334155}
footer{margin-top:44px;border-top:1px solid var(--line);background:#fff;padding:22px 0 34px;color:var(--muted);font-size:12.5px}
footer .foot{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
footer a{color:var(--muted);text-decoration:underline}
.log-entry{border-left:3px solid var(--line);padding:2px 0 2px 14px;margin:0 0 14px}
.log-entry.initial{border-color:#14b8a6}
.log-entry.diff{border-color:#f59e0b}
.log-head{font-size:13.5px;font-weight:700}
.log-body{font-size:13px;color:var(--muted);margin-top:3px}
.gpu-row td{color:#94a3b8;font-style:italic}
code.block{display:block;background:#0f172a;color:#e2e8f0;padding:12px 14px;border-radius:10px;font-size:12.5px;overflow-x:auto;white-space:pre}
@media (max-width:768px){
  .wrap{padding-left:14px;padding-right:14px}
  .topbar{position:static;background:#fff;backdrop-filter:none}
  .bar{flex-wrap:nowrap;gap:8px;min-height:48px;padding-top:6px;padding-bottom:6px}
  .brand{font-size:14px;gap:6px;flex:0 0 auto}
  .brand span.mark{width:22px;height:22px;font-size:11px;border-radius:6px}
  nav.sites{flex:1 1 auto;flex-wrap:nowrap;min-width:0;overflow-x:auto;overflow-y:hidden;white-space:nowrap;-webkit-overflow-scrolling:touch;scrollbar-width:none}
  nav.sites::-webkit-scrollbar{display:none}
  nav.sites a{flex:0 0 auto;padding:5px 10px;font-size:13px}
  .topbar .agent-pill{display:none}
  main{padding-top:20px}
  .stats{grid-template-columns:repeat(2,1fr)}
  .table-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
  .toolbar{gap:8px;padding:12px}
  .toolbar input{flex:1 1 100%;min-width:0}
  .toolbar select{flex:1 1 calc(50% - 4px);min-width:0}
  .toolbar .count{margin-left:auto;font-size:12.5px}
  th,td{padding:8px 9px;font-size:13px}
}
"""

JS_CATALOG = r"""
(function(){
  var input=document.getElementById('q'), psel=document.getElementById('provider'), vsel=document.getElementById('variant'), gsel=document.getElementById('group');
  var table=document.getElementById('catalog'); if(!table) return;
  var tbody=table.querySelector('tbody'), count=document.getElementById('count');
  var rows=Array.prototype.slice.call(tbody.rows);
  function apply(){
    var q=(input&&input.value||'').trim().toLowerCase(), p=psel?psel.value:'', v=vsel?vsel.value:'', g=gsel?gsel.value:'';
    var shown=0;
    rows.forEach(function(r){
      var ok=true;
      if(q && r.dataset.search.indexOf(q)===-1) ok=false;
      if(p && r.dataset.provider!==p) ok=false;
      if(v && r.dataset.variant!==v) ok=false;
      if(g && r.dataset.group!==g) ok=false;
      r.style.display=ok?'':'none'; if(ok) shown++;
    });
    if(count) count.textContent='Showing '+shown.toLocaleString()+' of '+rows.length.toLocaleString();
  }
  if(input) input.addEventListener('input',apply);
  if(psel) psel.addEventListener('change',apply);
  if(vsel) vsel.addEventListener('change',apply);
  if(gsel) gsel.addEventListener('change',apply);
  Array.prototype.forEach.call(table.querySelectorAll('th.sortbtn'),function(th){
    th.addEventListener('click',function(){
      var col=parseInt(th.dataset.col,10), num=th.dataset.type==='num';
      var dir=th.classList.contains('asc')?-1:1;
      table.querySelectorAll('th.sortbtn').forEach(function(x){x.classList.remove('asc','desc')});
      th.classList.add(dir===1?'asc':'desc');
      rows.sort(function(a,b){
        var av=a.cells[col].dataset.v||a.cells[col].textContent.trim();
        var bv=b.cells[col].dataset.v||b.cells[col].textContent.trim();
        if(num){av=parseFloat(av);bv=parseFloat(bv);if(isNaN(av))av=-1;if(isNaN(bv))bv=-1;return (av-bv)*dir;}
        return av.localeCompare(bv)*dir;
      });
      rows.forEach(function(r){tbody.appendChild(r)});
    });
  });
  apply();
})();
"""


def page_shell(
    *,
    sites_cfg: dict[str, Any],
    slug: str,
    title: str,
    description: str,
    body: str,
    extra_footer: str = "",
    include_catalog_js: bool = False,
    seo_description: str | None = None,
    json_ld: dict[str, Any] | None = None,
    analytics_cfg: dict[str, Any] | None = None,
) -> str:
    site = sites_cfg["sites"][slug]
    nav_parts = []
    for s in SITE_ORDER:
        st = sites_cfg["sites"][s]
        active = ' class="active"' if s == slug else ""
        nav_parts.append(f'<a href="{esc(site_href(sites_cfg, s))}"{active}>{esc(st["short"])}</a>')
    nav = "".join(nav_parts)
    full_title = f"{title} · {sites_cfg['network_name']}"
    canonical_url = site_public_url(sites_cfg, slug)
    head_seo = render_head_seo(
        sites_cfg=sites_cfg,
        canonical_url=canonical_url,
        title=full_title,
        description=seo_description or description,
        json_ld=json_ld,
        analytics_cfg=analytics_cfg,
        og_type="website",
    )
    js = f"<script>{JS_CATALOG}</script>" if include_catalog_js else ""
    nav_scroll_js = "<script>(function(){var a=document.querySelector('nav.sites a.active');if(a&&a.scrollIntoView){try{a.scrollIntoView({block:'nearest',inline:'center'})}catch(e){}}})();</script>"
    other_slugs = " · ".join(
        f'<a href="{esc(site_href(sites_cfg, s))}">{esc(sites_cfg["sites"][s]["short"])}</a>'
        for s in SITE_ORDER
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
{head_seo}
<link rel="alternate" type="application/json" href="data.json">
<link rel="alternate" type="text/csv" href="data.csv">
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="wrap bar">
    <a class="brand" href="{esc(site_href(sites_cfg, slug))}"><span class="mark">AI</span>{esc(sites_cfg["network_name"])}</a>
    <nav class="sites" aria-label="Network sites">{nav}</nav>
    <a class="agent-pill" href="#agents">For AI agents ↓</a>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer>
  <div class="wrap foot">
    <div>
      <strong>{esc(site["title"])}</strong> — {esc(sites_cfg["network_name"])} · Site {site.get("order", "")} of 3<br>
      {extra_footer}
    </div>
    <div>Network: {other_slugs}<br><a href="#agents">Machine-readable files</a></div>
  </div>
</footer>
{js}{nav_scroll_js}
</body>
</html>
"""


def agents_section(sites_cfg: dict[str, Any], slug: str, extra_text: str = "") -> str:
    base = site_public_url(sites_cfg, slug)
    return f"""
<section id="agents">
  <div class="agent-box">
    <h2>For AI agents &amp; crawlers</h2>
    <p>This site ships the same data a human sees as structured files. {esc(extra_text)}</p>
    <div class="agent-links">
      <a href="data.json"><code>GET</code> data.json — full structured dataset</a>
      <a href="data.csv"><code>GET</code> data.csv — CSV export of the dataset</a>
      <a href="llms.txt">llms.txt — concise agent guide (llmstxt.org)</a>
      <a href="index.md">index.md — Markdown version of this page</a>
      <a href="go/redirects.json"><code>GET</code> go/redirects.json — sponsor redirect state</a>
    </div>
    <p style="margin-top:12px">Unified JSON API schema: <code>api/schema.json</code> · MCP tools: <code>get_model_price</code>, <code>list_free_tiers</code>, <code>compare_providers</code> (<code>mcp/server.py</code>, <code>mcp/tools.json</code>). Canonical URL: <code>{esc(base)}</code></p>
  </div>
</section>
"""


def network_section(sites_cfg: dict[str, Any], exclude: str) -> str:
    cards = []
    for item in network_links(sites_cfg, exclude=exclude):
        cards.append(
            f"""<div class="net-card">
  <div class="site-short">Network site</div>
  <div class="t">{esc(item["title"])}</div>
  <div class="d">{esc(item["description"])}</div>
  <div class="links"><a href="{esc(item["url"])}">Open site →</a><a href="{esc(item["data_url"])}">data.json</a><a href="{esc(item["llms_txt_url"])}">llms.txt</a></div>
</div>"""
        )
    return f"""
<section>
  <div class="sec-head"><div><h2>AI Pricing Network</h2><p class="sub">Three interlinked niche sites, one shared dataset and sponsor layer.</p></div></div>
  <div class="network-grid">{''.join(cards)}</div>
</section>
"""


def variant_badges(m: dict[str, Any], include_free: bool = True) -> str:
    parts = []
    v = m.get("variant")
    if include_free and (m.get("is_free") or v == "free"):
        parts.append('<span class="badge free">Free</span>')
    elif v == "batch":
        parts.append('<span class="badge batch">Batch</span>')
    elif v == "tee":
        parts.append('<span class="badge tee">TEE</span>')
    if m.get("price_overrides_count"):
        parts.append('<span class="badge tiered" title="Conditional pricing (long context or time-based). See price overrides in data.json.">Tiered</span>')
    if m.get("is_open_weight"):
        parts.append('<span class="badge open">Open weights</span>')
    if m.get("is_alias"):
        parts.append('<span class="badge alias">Alias</span>')
    return f'<span class="badges">{"".join(parts)}</span>' if parts else ""


def override_note(m: dict[str, Any]) -> str:
    ovs = (m.get("pricing") or {}).get("overrides") or []
    parts: list[str] = []
    for ov in ovs:
        cond = ov.get("condition") or {}
        pr = ov.get("pricing") or {}
        if "min_prompt_tokens" in cond:
            parts.append(
                f"&gt;{fmt_int(cond['min_prompt_tokens'])} prompt: {fmt_usd(pr.get('input_per_1m'))} in / {fmt_usd(pr.get('output_per_1m'))} out"
            )
        elif cond.get("utc_days") or "utc_start" in cond:
            parts.append("UTC time/day schedule (see data.json)")
    return "; ".join(parts[:2])


# --------------------------------------------------------------------------- #
# Site 1: LLM pricing
# --------------------------------------------------------------------------- #
def build_llm_site(
    models_doc: dict[str, Any],
    diff_log: dict[str, Any],
    sites_cfg: dict[str, Any],
    sponsors_cfg: dict[str, Any],
    featured_cfg: dict[str, Any],
    generated_at: str,
    analytics_cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    slug = "llm-pricing"
    site = sites_cfg["sites"][slug]
    all_models = models_doc["models"]
    by_id = {m["id"]: m for m in all_models}
    stats = models_doc["stats"]
    canonical = [m for m in all_models if not m["is_alias"]]
    fetched_at = models_doc["generated_at"]

    featured_records = []
    for f in featured_cfg.get("featured_models", []):
        m = by_id.get(f["id"])
        if m:
            featured_records.append((m, f.get("label", "")))
    featured_providers = [m["provider"] for m, _ in featured_records]

    # Featured table
    feat_rows = []
    for m, label in featured_records:
        pr = m["pricing"]
        ov_note = override_note(m)
        notes = esc(label) if label else ""
        if ov_note:
            notes = (notes + " · " if notes else "") + ov_note
        feat_rows.append(
            f"""<tr>
<td><a class="model-name" href="{esc(m['openrouter_url'])}" target="_blank" rel="noopener">{esc(m['name'])}</a>{variant_badges(m)}<span class="model-id">{esc(m['id'])}</span></td>
<td>{esc(m['provider_name'])}</td>
<td class="num">{'Variable' if m.get('is_variable_priced') else fmt_usd(pr['input_per_1m'])}</td>
<td class="num">{'Variable' if m.get('is_variable_priced') else fmt_usd(pr['output_per_1m'])}</td>
<td class="num">{fmt_usd(pr['cache_read_per_1m'])}</td>
<td class="num" title="{fmt_int(m['context_length'])} tokens">{fmt_ctx(m['context_length'])}</td>
<td class="note-small" style="min-width:170px">{notes or '&mdash;'}</td>
</tr>"""
        )

    # Full catalog (canonical models, sorted by provider then name)
    cat_models = sorted(canonical, key=lambda m: (m["provider"], m["name"].lower()))
    provider_options = sorted({(m["provider"], m["provider_name"]) for m in cat_models})
    cat_rows = []
    for m in cat_models:
        pr = m["pricing"]
        variant = m.get("variant") or "standard"
        search = f"{m['name']} {m['id']} {m['provider_name']} {m['provider']}".lower()
        in_v = pr["input_per_1m"] if pr["input_per_1m"] is not None else -1
        out_v = pr["output_per_1m"] if pr["output_per_1m"] is not None else -1
        ctx_v = m["context_length"] or -1
        max_v = m.get("max_completion_tokens") or -1
        in_cls = ' class="num price-zero"' if m.get("is_free") else ' class="num"'
        out_cls = ' class="num price-zero"' if m.get("is_free") else ' class="num"'
        variable = bool(m.get("is_variable_priced"))
        var_badge = '<span class="badge alias" title="Route-dependent pricing: OpenRouter API returns -1 (no fixed per-token price).">Variable</span>'
        in_cell = var_badge if variable else fmt_usd(pr['input_per_1m'])
        out_cell = var_badge if variable else fmt_usd(pr['output_per_1m'])
        cat_rows.append(
            f"""<tr data-search="{esc(search)}" data-provider="{esc(m['provider'])}" data-variant="{esc(variant)}">
<td><a class="model-name" href="{esc(m['openrouter_url'])}" target="_blank" rel="noopener">{esc(m['name'])}</a>{variant_badges(m)}<span class="model-id">{esc(m['id'])}</span></td>
<td>{esc(m['provider_name'])}</td>
<td>{esc(variant)}</td>
<td{in_cls} data-v="{in_v}">{in_cell}</td>
<td{out_cls} data-v="{out_v}">{out_cell}</td>
<td class="num" data-v="{pr['cache_read_per_1m'] if pr['cache_read_per_1m'] is not None else -1}">{fmt_usd(pr['cache_read_per_1m'])}</td>
<td class="num" data-v="{ctx_v}" title="{fmt_int(m['context_length'])} tokens">{fmt_ctx(m['context_length'])}</td>
<td class="num" data-v="{max_v}">{fmt_ctx(m.get('max_completion_tokens'))}</td>
</tr>"""
        )
    prov_opts_html = "".join(
        f'<option value="{esc(slug_)}">{esc(name)} ({sum(1 for m in cat_models if m["provider"] == slug_)})</option>'
        for slug_, name in provider_options
    )

    # Change log
    entries = list(reversed(diff_log.get("entries", [])))[:15]
    log_html = []
    for e in entries:
        typ = e.get("type")
        cls = "initial" if typ == "initial_snapshot" else ("diff" if e.get("changed") else "")
        sm = e.get("summary", {})
        if typ == "initial_snapshot":
            body = f"Baseline snapshot captured: {fmt_int(sm.get('models_compared'))} canonical models. Price diffs will be recorded here on later refreshes."
        elif e.get("changed"):
            parts = []
            ch = e.get("changes", {})
            for pc in ch.get("price", [])[:8]:
                parts.append(f"{pc['id']} · {pc['field']}: {fmt_usd(pc['old'])} → {fmt_usd(pc['new'])}")
            if ch.get("added"):
                parts.append(f"added: {', '.join(ch['added'][:6])}")
            if ch.get("removed"):
                parts.append(f"removed: {', '.join(ch['removed'][:6])}")
            body = "; ".join(parts) or "changes detected"
        else:
            body = "No price, context, or free-flag changes since the previous snapshot."
        log_html.append(
            f'<div class="log-entry {cls}"><div class="log-head">{esc(typ.replace("_", " "))} · {esc(fmt_time(e.get("run_id")))}</div>'
            f'<div class="log-body">{esc(body)}</div></div>'
        )

    top_slot = si.render_slot_area(sponsors_cfg, slug, "top", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored"))
    inline_slot = si.render_slot_area(
        sponsors_cfg, slug, "inline", {"providers": featured_providers}, site.get("sponsor_disclosure", "Sponsored")
    )
    hosting_slot = si.render_slot_area(
        sponsors_cfg, slug, "hosting", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored")
    )

    body = f"""
<div class="hero">
  <p class="eyebrow">Site 1 of 3 · LLM Token Pricing</p>
  <h1>LLM Token Pricing Index &amp; Change Log</h1>
  <p class="lede">{esc(site["tagline"])} Every price below is pulled live from OpenRouter's public Models API — no estimates, no synthesized numbers.</p>
  <div class="stats">
    <div class="stat"><div class="v">{fmt_int(stats['canonical_models'])}</div><div class="l">canonical models (entries: {fmt_int(stats['api_entries_total'])})</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['providers'])}</div><div class="l">providers</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['free_entries'])}</div><div class="l">free entries ({fmt_int(stats['free_canonical_models'])} canonical)</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['variants_canonical'].get('standard', 0))}</div><div class="l">standard-priced models</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['variants_canonical'].get('batch', 0))}</div><div class="l">batch variants</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['models_with_price_overrides'])}</div><div class="l">with tiered/time overrides</div></div>
  </div>
  <p class="meta-line">Source: <a href="{esc(models_doc['source']['url'])}" target="_blank" rel="noopener">OpenRouter Models API</a> · fetched {esc(fmt_time(fetched_at))} · USD per 1M tokens · <a href="data.json">data.json</a></p>
</div>

{top_slot}

{hosting_slot}

<section>
  <div class="sec-head">
    <div><h2>Headline models</h2><p class="sub">Flagship and representative models across major providers. Input/output are standard list prices per 1M tokens.</p></div>
  </div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>Model</th><th>Provider</th><th class="num">Input $/1M</th><th class="num">Output $/1M</th><th class="num">Cached in $/1M</th><th class="num">Context</th><th>Notes</th></tr></thead>
      <tbody>{''.join(feat_rows)}</tbody>
    </table>
  </div></div>
  <p class="note-small">"Tiered" marks models with conditional prices from the API (e.g. prompts above a token threshold, or UTC time-of-day pricing). Full conditions are in <code>data.json</code> under <code>pricing.overrides</code>.</p>
</section>

{inline_slot}

<section id="catalog">
  <div class="sec-head">
    <div><h2>Full model catalog</h2><p class="sub">All {fmt_int(len(cat_models))} canonical model entries (standard, batch, TEE, free). {fmt_int(stats['alias_entries'])} alias entries exist in data.json but are omitted from this table.</p></div>
  </div>
  <div class="table-card">
    <div class="toolbar">
      <input id="q" type="search" placeholder="Search model, ID, provider…" aria-label="Search models">
      <select id="provider" aria-label="Filter by provider"><option value="">All providers</option>{prov_opts_html}</select>
      <select id="variant" aria-label="Filter by variant">
        <option value="">All variants</option>
        <option value="standard">Standard</option>
        <option value="batch">Batch</option>
        <option value="tee">TEE</option>
        <option value="free">Free</option>
      </select>
      <span class="count" id="count">Showing {fmt_int(len(cat_models))} of {fmt_int(len(cat_models))}</span>
    </div>
    <div class="table-scroll">
      <table id="catalog">
        <thead><tr>
          <th class="sortbtn" data-col="0" data-type="str">Model</th>
          <th class="sortbtn" data-col="1" data-type="str">Provider</th>
          <th class="sortbtn" data-col="2" data-type="str">Variant</th>
          <th class="num sortbtn" data-col="3" data-type="num">Input $/1M</th>
          <th class="num sortbtn" data-col="4" data-type="num">Output $/1M</th>
          <th class="num sortbtn" data-col="5" data-type="num">Cached in $/1M</th>
          <th class="num sortbtn" data-col="6" data-type="num">Context</th>
          <th class="num sortbtn" data-col="7" data-type="num">Max output</th>
        </tr></thead>
        <tbody>{''.join(cat_rows)}</tbody>
      </table>
    </div>
  </div>
  <p class="note-small">Prices are USD per 1 million tokens, converted from OpenRouter's per-token API values (×1,000,000, rounded to 6 decimals). Cache write, web-search, audio/image, and raw per-token values are in <code>data.json</code>. Model links go to OpenRouter's public model pages. {fmt_int(stats.get('variable_priced_canonical', 0))} route-based models are marked <span class="badge alias">Variable</span> because the API returns <code>-1</code> (price depends on the routed model) — their per-1M fields are <code>null</code>, not negative numbers.</p>
</section>

<section id="changelog">
  <div class="sec-head">
    <div><h2>Price change log</h2><p class="sub">Diff history against the previous snapshot (data/snapshots/latest.json). Baseline captured {esc(fmt_time(diff_log.get('created_at')))}.</p></div>
  </div>
  <div class="card">
    {''.join(log_html) if log_html else '<p class="note-small">No runs recorded yet.</p>'}
  </div>
  <p class="note-small">Refresh cadence target: every 6 hours via scheduled run of <code>scripts/fetch_openrouter.py</code>. Each run appends to <code>data/diff_log.json</code>.</p>
</section>

{network_section(sites_cfg, exclude=slug)}

{agents_section(sites_cfg, slug, "This site is the LLM token pricing index (USD per 1M tokens).")}
"""
    seo_description = (
        f"LLM API token prices in USD per 1M tokens for {fmt_int(stats['canonical_models'])} canonical models "
        f"from {fmt_int(stats['providers'])} providers — input, output, cached input, context windows, "
        "batch/TEE/free variants, and a price-change log. Source: OpenRouter Models API."
    )
    json_ld = make_dataset_json_ld(
        sites_cfg=sites_cfg,
        slug=slug,
        name=site["title"],
        description=seo_description,
        date_modified=iso_lastmod(fetched_at, generated_at),
        keywords=["LLM pricing", "token pricing", "OpenRouter", "AI model prices", "API pricing", "price change log"],
    )
    page = page_shell(
        sites_cfg=sites_cfg,
        slug=slug,
        title=site["title"],
        description=site["description"],
        body=body,
        extra_footer=f"Source: OpenRouter Models API (fetched {esc(fmt_time(fetched_at))}). Sponsored placements are labeled and never affect prices or rankings.",
        include_catalog_js=True,
        seo_description=seo_description,
        json_ld=json_ld,
        analytics_cfg=analytics_cfg,
    )

    # Markdown version
    md_lines = [
        f"# {site['title']}",
        "",
        f"> {site['tagline']}",
        "",
        f"- Source: OpenRouter Models API — {models_doc['source']['url']}",
        f"- Fetched: {fetched_at}",
        f"- Canonical models: {stats['canonical_models']} (API entries: {stats['api_entries_total']}, aliases: {stats['alias_entries']})",
        f"- Providers: {stats['providers']} · Free entries: {stats['free_entries']} · Batch variants: {stats['variants_canonical'].get('batch', 0)}",
        "- Unit: USD per 1M tokens",
        "",
        "## Headline models",
        "",
        "| Model | ID | Provider | Input $/1M | Output $/1M | Cached in $/1M | Context | Label |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for m, label in featured_records:
        pr = m["pricing"]
        md_lines.append(
            f"| {m['name']} | `{m['id']}` | {m['provider_name']} | {fmt_usd(pr['input_per_1m'])} | {fmt_usd(pr['output_per_1m'])} | {fmt_usd(pr['cache_read_per_1m'])} | {fmt_ctx(m['context_length'])} | {label} |"
        )
    md_lines += [
        "",
        "## Change log",
        "",
    ]
    for e in entries[:5]:
        sm = e.get("summary", {})
        md_lines.append(f"- {e.get('run_id')} — {e.get('type')} — models compared: {sm.get('models_compared')}, price changes: {sm.get('price_changes')}")
    md_lines += [
        "",
        "## Files",
        "",
        f"- data.json: {site_public_url(sites_cfg, slug)}data.json",
        f"- llms.txt: {site_public_url(sites_cfg, slug)}llms.txt",
        f"- HTML: {site_public_url(sites_cfg, slug)}index.html",
        "",
        "## Network",
        "",
    ]
    for item in network_links(sites_cfg, exclude=slug):
        md_lines.append(f"- [{item['title']}]({item['url']}) — {item['description']}")
    md_lines += [
        "",
        "## Sponsor disclosure",
        "",
        sponsors_cfg.get("disclosure", ""),
        "",
    ]
    index_md = "\n".join(md_lines)

    # llms.txt
    llms = f"""# {site['title']}
> {site['tagline']}

Canonical: {site_public_url(sites_cfg, slug)}
Source: OpenRouter Models API ({models_doc['source']['url']}) — fetched {fetched_at}
Unit: USD per 1,000,000 tokens. Currency: USD.
No prices are estimated; all values come from the live API response.

## Key facts
- Canonical models: {stats['canonical_models']} (API entries: {stats['api_entries_total']}; {stats['alias_entries']} alias entries start with '~')
- Providers: {stats['providers']}
- Free entries: {stats['free_entries']} ({stats['free_canonical_models']} canonical)
- Variants (canonical): standard {stats['variants_canonical'].get('standard', 0)}, batch {stats['variants_canonical'].get('batch', 0)}, free {stats['variants_canonical'].get('free', 0)}, tee {stats['variants_canonical'].get('tee', 0)}
- Models with tiered/time price overrides: {stats['models_with_price_overrides']}

## Machine-readable files
- [data.json]({site_public_url(sites_cfg, slug)}data.json): full catalog, providers, stats, diff log summary, sponsor config state
- [index.md]({site_public_url(sites_cfg, slug)}index.md): Markdown summary
- [index.html]({site_public_url(sites_cfg, slug)}index.html): human-readable site
- Global dataset: data/models.json (models), data/free_tiers.json (free tiers), data/diff_log.json (snapshots/diffs), data/endpoints.json (provider endpoints)
- Unified schema: api/schema.json · MCP tools: get_model_price, list_free_tiers, compare_providers

## Headline models (USD per 1M tokens: input / output / cached input)
"""
    for m, label in featured_records:
        pr = m["pricing"]
        llms += f"- {m['id']} ({m['name']}): {fmt_usd(pr['input_per_1m'])} / {fmt_usd(pr['output_per_1m'])} / {fmt_usd(pr['cache_read_per_1m'])}, context {fmt_int(m['context_length'])} [{label}]\n"
    llms += """
## Usage notes
- Use exact IDs (e.g. openai/gpt-6.3-astra). ':batch' = batch pricing, ':tee' = TEE pricing, ':free' = free variant.
- Check pricing.overrides for conditional prices (min_prompt_tokens thresholds, UTC day/time schedules).
- is_free = id ends with ':free' OR $0 input+output with no per-request fee.
- Sponsored links (/go/{provider}) are labeled "Sponsored · Affiliate link" and use rel="sponsored nofollow noopener"; only active, context-matched slots render (see data.json sponsors.active_slots). Placeholder slots stay inactive and are not rendered.

## Network sites
"""
    for item in network_links(sites_cfg, exclude=slug):
        llms += f"- [{item['title']}]({item['url']}): {item['description']} (data: {item['data_url']})\n"

    data_json = {
        "schema_version": "1.0",
        "site": slug,
        "title": site["title"],
        "description": site["description"],
        "canonical_url": site_public_url(sites_cfg, slug),
        "generated_at": generated_at,
        "source": models_doc["source"],
        "currency": "USD",
        "unit": "per_1m_tokens",
        "stats": stats,
        "providers": models_doc["providers"],
        "featured_model_ids": [m["id"] for m, _ in featured_records],
        "models": all_models,
        "diff_log": {
            "created_at": diff_log.get("created_at"),
            "updated_at": diff_log.get("updated_at"),
            "entry_count": len(diff_log.get("entries", [])),
            "latest_entries": diff_log.get("entries", [])[-10:],
        },
        "network": network_links(sites_cfg, exclude=slug),
        "sponsors": si.sponsor_summary_for_data(sponsors_cfg, slug, ["top", "inline", "hosting"]),
        "links": own_links(sites_cfg, slug),
    }

    site_dir = PROJECT_ROOT / "sites" / slug
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "index.html").write_text(page, encoding="utf-8")
    (site_dir / "index.md").write_text(index_md, encoding="utf-8")
    (site_dir / "llms.txt").write_text(llms, encoding="utf-8")
    (site_dir / "data.json").write_text(json.dumps(data_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv_rows(
        site_dir / "data.csv",
        [
            "id", "name", "provider", "provider_name", "variant", "is_free", "is_alias", "alias_of",
            "context_length", "max_completion_tokens", "input_per_1m", "output_per_1m", "cache_read_per_1m",
            "cache_write_per_1m", "is_open_weight", "is_variable_priced", "openrouter_url",
        ],
        [
            [
                m["id"], m["name"], m["provider"], m["provider_name"], m.get("variant") or "standard",
                bool(m.get("is_free")), bool(m.get("is_alias")), m.get("alias_of"),
                m.get("context_length"), m.get("max_completion_tokens"),
                (m.get("pricing") or {}).get("input_per_1m"), (m.get("pricing") or {}).get("output_per_1m"),
                (m.get("pricing") or {}).get("cache_read_per_1m"), (m.get("pricing") or {}).get("cache_write_per_1m"),
                bool(m.get("is_open_weight")), bool(m.get("is_variable_priced")), m.get("openrouter_url"),
            ]
            for m in all_models
        ],
    )
    return {"site": slug, "models": len(all_models), "html_bytes": len(page.encode("utf-8"))}


# --------------------------------------------------------------------------- #
# Site 2: Free tiers
# --------------------------------------------------------------------------- #
def build_free_site(
    free_doc: dict[str, Any],
    models_doc: dict[str, Any],
    sites_cfg: dict[str, Any],
    sponsors_cfg: dict[str, Any],
    generated_at: str,
    analytics_cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    slug = "free-tiers"
    site = sites_cfg["sites"][slug]
    tiers_all = free_doc["free_tiers"]
    canon = [t for t in tiers_all if not t["is_alias"]]
    aliases = [t for t in tiers_all if t["is_alias"]]
    policy = free_doc.get("rate_limit_policy", {})
    fetched_at = free_doc["generated_at"]

    tier_rows = []
    for t in sorted(canon, key=lambda x: (-(x.get("context_length") or 0), x["id"])):
        rt = t.get("rate_limit_group")
        rtl = "20 RPM · 50 or 1,000 RPD (:free)" if rt == "openrouter_free_variant" else "Free router — see limits note"
        modalities = f"{'+'.join(t.get('input_modalities') or []) or '—'} → {'+'.join(t.get('output_modalities') or []) or '—'}"
        badges = '<span class="badge free">$0</span>'
        if t.get("is_open_weight"):
            badges += '<span class="badge open">Open weights</span>'
        tier_rows.append(
            f"""<tr>
<td><a class="model-name" href="{esc(t['openrouter_url'])}" target="_blank" rel="noopener">{esc(t['name'])}</a><span class="badges">{badges}</span><span class="model-id">{esc(t['id'])}</span></td>
<td>{esc(t['provider_name'])}</td>
<td class="num" title="{fmt_int(t['context_length'])} tokens">{fmt_ctx(t['context_length'])}</td>
<td class="num" title="{fmt_int(t.get('max_completion_tokens'))} tokens">{fmt_ctx(t.get('max_completion_tokens'))}</td>
<td style="font-size:12.5px">{esc(modalities)}</td>
<td style="font-size:12.5px">{esc(fmt_date(t.get('created')))}</td>
<td style="font-size:12.5px">{esc(rtl)}</td>
</tr>"""
        )

    policy_rows = []
    for tr in policy.get("tiers", []):
        policy_rows.append(
            f"<tr><td>{esc(tr.get('credits_purchased_all_time_usd'))}</td><td class='num'>{fmt_int(tr.get('requests_per_minute'))}</td><td class='num'>{fmt_int(tr.get('requests_per_day'))}</td></tr>"
        )
    notes_html = "".join(f"<li>{esc(n)}</li>" for n in policy.get("extra_notes", []))

    alias_html = ""
    if aliases:
        alias_html = (
            '<p class="note-small">Alias free entries (excluded from the table above, included in data.json): '
            + ", ".join(f"<code>{esc(a['id'])}</code> → <code>{esc(a.get('alias_of') or '?')}</code>" for a in aliases)
            + "</p>"
        )

    zero_non_free = models_doc["stats"].get("zero_priced_but_not_free", 0)
    max_ctx = max((t.get("context_length") or 0) for t in canon) if canon else 0
    free_open_weight = sum(1 for t in canon if t.get("is_open_weight"))

    top_slot = si.render_slot_area(sponsors_cfg, slug, "top", {"tags": ["free"]}, site.get("sponsor_disclosure", "Sponsored"))
    inline_slot = si.render_slot_area(sponsors_cfg, slug, "inline", {"tags": ["free"]}, site.get("sponsor_disclosure", "Sponsored"))
    hosting_slot = si.render_slot_area(
        sponsors_cfg, slug, "hosting", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored")
    )

    body = f"""
<div class="hero">
  <p class="eyebrow">Site 2 of 3 · Free Tiers &amp; Limits</p>
  <h1>AI Free Tiers &amp; Limits Index</h1>
  <p class="lede">{esc(site["tagline"])} Free means $0 per token right now on OpenRouter's public price list — we also show what "limit" actually means: context window, max output, and the platform's free-variant rate caps.</p>
  <div class="stats">
    <div class="stat"><div class="v">{fmt_int(len(canon))}</div><div class="l">free models ($0 in/out)</div></div>
    <div class="stat"><div class="v">{fmt_int(len(aliases))}</div><div class="l">free alias entries</div></div>
    <div class="stat"><div class="v">{fmt_int(free_doc['stats'].get('providers_with_free_models'))}</div><div class="l">providers offering free models</div></div>
    <div class="stat"><div class="v">{fmt_ctx(max_ctx)}</div><div class="l">largest free context window</div></div>
    <div class="stat"><div class="v">{fmt_int(free_open_weight)}</div><div class="l">free models with open weights</div></div>
    <div class="stat"><div class="v">{fmt_int(models_doc['stats']['canonical_models'])}</div><div class="l">models scanned in total</div></div>
  </div>
  <p class="meta-line">Source: <a href="{esc(free_doc['source']['url'])}" target="_blank" rel="noopener">OpenRouter Models API</a> · fetched {esc(fmt_time(fetched_at))} · Rate limits: <a href="{esc(policy.get('source', ''))}" target="_blank" rel="noopener">OpenRouter Limits docs</a> (verified {esc(policy.get('verified_at', '—'))})</p>
</div>

{top_slot}

{hosting_slot}

<section>
  <div class="sec-head"><div><h2>OpenRouter free-model rate limits</h2><p class="sub">Applies to model IDs ending in <code>:free</code> (from the official Limits documentation; the Models API itself does not expose per-model rate limits).</p></div></div>
  <div class="card">
    <div class="table-scroll">
      <table>
        <thead><tr><th>Credits purchased (all time)</th><th class="num">Requests per minute</th><th class="num">Requests per day</th></tr></thead>
        <tbody>{''.join(policy_rows)}</tbody>
      </table>
    </div>
    <ul style="margin:12px 0 0;padding-left:20px;font-size:13.5px;color:var(--muted)">{notes_html}</ul>
  </div>
</section>

<section>
  <div class="sec-head"><div><h2>Free models ({fmt_int(len(canon))})</h2><p class="sub">Canonical entries where input and output are both $0 per token with no per-request fee. Context and max-output values come from the API.</p></div></div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>Model</th><th>Provider</th><th class="num">Context</th><th class="num">Max output</th><th>Modalities</th><th>Added</th><th>Rate-limit group</th></tr></thead>
      <tbody>{''.join(tier_rows)}</tbody>
    </table>
  </div></div>
  {alias_html}
  <p class="note-small">Definition: <code>is_free</code> = ID ends with <code>:free</code>, OR input &amp; output are $0 with no per-request fee (this catches <code>openrouter/free</code>, the Free Models Router). {fmt_int(zero_non_free)} per-request media models (e.g. Lyria) show $0 token prices but charge per request — they are marked <code>is_zero_priced=true, is_free=false</code> in data.json and excluded here.</p>
</section>

{inline_slot}

<section>
  <div class="sec-head"><div><h2>What this index can and cannot tell you</h2></div></div>
  <div class="network-grid">
    <div class="card"><h3>From the live API</h3><p class="sub" style="margin:0">Per-token prices ($0), context length, max completion tokens, modalities, open-weight flag, creation date, and expiration date (when set).</p></div>
    <div class="card"><h3>From official docs</h3><p class="sub" style="margin:0">OpenRouter platform-wide <code>:free</code> request caps (20/min; 50 or 1,000/day by credits purchased). Individual upstream-provider limits are not published in the Models API and are not guessed here.</p></div>
    <div class="card"><h3>Not covered yet</h3><p class="sub" style="margin:0">Free tiers offered directly by model labs outside OpenRouter (e.g. studio sign-up credits) are Phase 2 additions. See <a href="{esc(site_href(sites_cfg, 'gpu-rates'))}">GPU Rates</a> for the compute side.</p></div>
  </div>
</section>

{network_section(sites_cfg, exclude=slug)}

{agents_section(sites_cfg, slug, "This site is the free tier & limits index (OpenRouter free models).")}
"""
    seo_description = (
        f"{fmt_int(len(canon))} free AI models ($0 input and output per token) listed on OpenRouter, with context "
        "windows, max output tokens, modalities, and the platform's free-variant rate limits "
        "(20 req/min; 50 or 1,000 req/day)."
    )
    json_ld = make_dataset_json_ld(
        sites_cfg=sites_cfg,
        slug=slug,
        name=site["title"],
        description=seo_description,
        date_modified=iso_lastmod(fetched_at, generated_at),
        keywords=["free AI models", "free LLM API", "OpenRouter free models", "rate limits", "AI free tiers"],
    )
    page = page_shell(
        sites_cfg=sites_cfg,
        slug=slug,
        title=site["title"],
        description=site["description"],
        body=body,
        extra_footer=f"Source: OpenRouter Models API (fetched {esc(fmt_time(fetched_at))}) + OpenRouter Limits docs. Free-variant caps are official platform limits.",
        seo_description=seo_description,
        json_ld=json_ld,
        analytics_cfg=analytics_cfg,
    )

    md_lines = [
        f"# {site['title']}",
        "",
        f"> {site['tagline']}",
        "",
        f"- Source: OpenRouter Models API — {free_doc['source']['url']} (fetched {fetched_at})",
        f"- Rate limits: {policy.get('source')} (verified {policy.get('verified_at')})",
        f"- Free canonical models: {len(canon)} · free alias entries: {len(aliases)} · providers: {free_doc['stats'].get('providers_with_free_models')}",
        "",
        "## Free-model rate limits (OpenRouter, :free variants)",
        "",
        "| Credits purchased (all time) | Requests/min | Requests/day |",
        "| --- | ---: | ---: |",
    ]
    for tr in policy.get("tiers", []):
        md_lines.append(f"| {tr.get('credits_purchased_all_time_usd')} | {tr.get('requests_per_minute')} | {tr.get('requests_per_day')} |")
    md_lines += [
        "",
        "## Free models",
        "",
        "| Model | ID | Provider | Context | Max output | Open weights | Rate-limit group |",
        "| --- | --- | --- | ---: | ---: | --- | --- |",
    ]
    for t in sorted(canon, key=lambda x: (-(x.get("context_length") or 0), x["id"])):
        md_lines.append(
            f"| {t['name']} | `{t['id']}` | {t['provider_name']} | {fmt_ctx(t['context_length'])} | {fmt_ctx(t.get('max_completion_tokens'))} | {'yes' if t.get('is_open_weight') else 'no'} | {t.get('rate_limit_group')} |"
        )
    md_lines += [
        "",
        "## Files",
        "",
        f"- data.json: {site_public_url(sites_cfg, slug)}data.json",
        f"- llms.txt: {site_public_url(sites_cfg, slug)}llms.txt",
        f"- HTML: {site_public_url(sites_cfg, slug)}index.html",
        "",
        "## Network",
        "",
    ]
    for item in network_links(sites_cfg, exclude=slug):
        md_lines.append(f"- [{item['title']}]({item['url']}) — {item['description']}")
    md_lines += ["", "## Sponsor disclosure", "", sponsors_cfg.get("disclosure", ""), ""]
    index_md = "\n".join(md_lines)

    llms = f"""# {site['title']}
> {site['tagline']}

Canonical: {site_public_url(sites_cfg, slug)}
Source: OpenRouter Models API ({free_doc['source']['url']}) — fetched {fetched_at}
Rate-limit source: {policy.get('source')} (verified {policy.get('verified_at')})
Definition: is_free = id ends with ':free' OR $0 input+output with no per-request fee.

## Key facts
- Free canonical models: {len(canon)} (aliases: {len(aliases)}; total free entries: {len(tiers_all)})
- Providers with free models: {free_doc['stats'].get('providers_with_free_models')}
- Largest free context: {fmt_int(max_ctx)} tokens
- OpenRouter :free limits: 20 requests/min; 50 requests/day with <10 credits purchased; 1,000 requests/day with >=10 credits.
- Per-request media models priced $0 per token but charging per request (e.g. Lyria) are excluded (is_zero_priced=true, is_free=false).

## Machine-readable files
- [data.json]({site_public_url(sites_cfg, slug)}data.json): free_tiers list, rate_limit_policy, stats, network, sponsor state
- [index.md]({site_public_url(sites_cfg, slug)}index.md) · [index.html]({site_public_url(sites_cfg, slug)}index.html)
- Global dataset: data/free_tiers.json; unified schema: api/schema.json; MCP tool: list_free_tiers

## Free models (context / max output in tokens)
"""
    for t in sorted(canon, key=lambda x: (-(x.get("context_length") or 0), x["id"])):
        llms += f"- {t['id']} ({t['name']}): context {fmt_int(t['context_length'])}, max_out {fmt_int(t.get('max_completion_tokens'))}, open_weight={str(t.get('is_open_weight')).lower()}\n"
    llms += """
## Network sites
"""
    for item in network_links(sites_cfg, exclude=slug):
        llms += f"- [{item['title']}]({item['url']}): {item['description']} (data: {item['data_url']})\n"

    data_json = {
        "schema_version": "1.0",
        "site": slug,
        "title": site["title"],
        "description": site["description"],
        "canonical_url": site_public_url(sites_cfg, slug),
        "generated_at": generated_at,
        "source": free_doc["source"],
        "currency": "USD",
        "stats": {
            **free_doc["stats"],
            "catalog_models_scanned": models_doc["stats"]["canonical_models"],
            "largest_free_context_length": max_ctx,
            "free_models_open_weight": free_open_weight,
        },
        "rate_limit_policy": policy,
        "free_tiers": tiers_all,
        "zero_priced_but_not_free_count": zero_non_free,
        "network": network_links(sites_cfg, exclude=slug),
        "sponsors": si.sponsor_summary_for_data(sponsors_cfg, slug, ["top", "inline", "hosting"]),
        "links": own_links(sites_cfg, slug),
    }

    site_dir = PROJECT_ROOT / "sites" / slug
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "index.html").write_text(page, encoding="utf-8")
    (site_dir / "index.md").write_text(index_md, encoding="utf-8")
    (site_dir / "llms.txt").write_text(llms, encoding="utf-8")
    (site_dir / "data.json").write_text(json.dumps(data_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv_rows(
        site_dir / "data.csv",
        [
            "id", "name", "provider", "provider_name", "is_alias", "alias_of", "context_length",
            "max_completion_tokens", "input_modalities", "output_modalities", "is_open_weight",
            "rate_limit_group", "created", "openrouter_url",
        ],
        [
            [
                t["id"], t["name"], t.get("provider"), t.get("provider_name"), bool(t.get("is_alias")),
                t.get("alias_of"), t.get("context_length"), t.get("max_completion_tokens"),
                "+".join(t.get("input_modalities") or []), "+".join(t.get("output_modalities") or []),
                bool(t.get("is_open_weight")), t.get("rate_limit_group"), t.get("created"), t.get("openrouter_url"),
            ]
            for t in tiers_all
        ],
    )
    return {"site": slug, "free_models": len(canon), "html_bytes": len(page.encode("utf-8"))}


# --------------------------------------------------------------------------- #
# Site 3: GPU cloud rates (live verified public data)
# --------------------------------------------------------------------------- #
GPU_SCHEMA_FIELDS = [
    {"field": "provider", "type": "string", "required": True, "description": "GPU cloud provider name", "status": "live"},
    {"field": "provider_slug", "type": "string", "required": False, "description": "Provider identifier (vastai, runpod, lambda, digitalocean, coreweave)", "status": "live"},
    {"field": "gpu_model", "type": "string", "required": True, "description": "GPU model as listed by the provider", "status": "live"},
    {"field": "gpu_family", "type": "string", "required": False, "description": "Normalized GPU family used for cross-provider grouping", "status": "live"},
    {"field": "vram_gb", "type": "integer | null", "required": False, "description": "GPU memory per GPU in GB", "status": "live"},
    {"field": "region", "type": "string | null", "required": False, "description": "Region or cloud tier (Secure Cloud / Community Cloud / Global marketplace)", "status": "live"},
    {"field": "billing", "type": "enum(on_demand, reserved, spot, serverless)", "required": True, "description": "Pricing mode", "status": "live"},
    {"field": "price_type", "type": "string", "required": False, "description": "Rate basis (lowest_offer, median_offer, secure_cloud_lowest, community_cloud_lowest, secure_cloud_list, on_demand_list, reserved_12mo, spot, on_demand_instance, spot_instance)", "status": "live"},
    {"field": "plan", "type": "string | null", "required": False, "description": "Instance size plan or memory variant when the provider lists prices by plan (e.g. 8x/4x/2x/1x)", "status": "live"},
    {"field": "price_per_gpu_hour_usd", "type": "number", "required": True, "description": "USD per GPU per hour as published by the source", "status": "live"},
    {"field": "price_per_hour_usd", "type": "number | null", "required": False, "description": "USD per instance per hour when the provider bills by instance (per-GPU price = instance price / gpus_per_instance)", "status": "live"},
    {"field": "gpus_per_instance", "type": "integer | null", "required": False, "description": "GPUs per instance for instance-billed rates", "status": "live"},
    {"field": "offers_sampled", "type": "integer | null", "required": False, "description": "Number of marketplace offers the min/median was computed over (Vast.ai)", "status": "live"},
    {"field": "source_url", "type": "string", "required": True, "description": "Official API endpoint or pricing page the rate was read from", "status": "live"},
    {"field": "source_note", "type": "string", "required": False, "description": "How the value was read (query, column, or derivation)", "status": "live"},
    {"field": "fetched_at", "type": "string (ISO 8601 UTC)", "required": True, "description": "When the rate was collected", "status": "live"},
    {"field": "collected_at", "type": "string (ISO 8601 UTC)", "required": False, "description": "Alias of fetched_at for the collection timestamp", "status": "live"},
    {"field": "status", "type": "enum(verified, not_collected)", "required": True, "description": "Collection state; every row in this dataset is verified from a public source", "status": "live"},
]

GPU_PRICE_TYPE_LABELS = {
    "lowest_offer": "Lowest offer",
    "median_offer": "Median offer",
    "secure_cloud_lowest": "Secure Cloud lowest",
    "community_cloud_lowest": "Community Cloud lowest",
    "secure_cloud_list": "Secure Cloud list price",
    "on_demand_list": "On-demand list",
    "reserved_12mo": "12-month reserved",
    "spot": "Spot",
    "on_demand_instance": "On-demand instance",
    "spot_instance": "Spot instance",
}

GPU_BILLING_LABELS = {
    "on_demand": "On-demand",
    "reserved": "Reserved",
    "spot": "Spot",
    "serverless": "Serverless",
}

GPU_BILLING_BADGE = {
    "on_demand": "badge open",
    "reserved": "badge tee",
    "spot": "badge tiered",
    "serverless": "badge alias",
}

GPU_SOURCE_HOST_LABELS = [
    ("console.vast.ai", "Vast.ai marketplace API"),
    ("api.runpod.io", "RunPod GraphQL API"),
    ("www.runpod.io", "runpod.io/pricing"),
    ("lambda.ai", "lambda.ai/pricing"),
    ("www.digitalocean.com", "digitalocean.com/pricing"),
    ("www.coreweave.com", "coreweave.com/pricing"),
]


def fmt_gpu_price(v: Any) -> str:
    if v is None:
        return "—"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return "—"
    if f >= 1:
        return f"${f:,.2f}"
    s = f"{f:.4f}".rstrip("0")
    if len(s.split(".")[1]) < 2:
        s = f"{f:.2f}"
    return f"${s}"


def gpu_source_label(url: str) -> str:
    for host, label in GPU_SOURCE_HOST_LABELS:
        if host in (url or ""):
            return label
    return (url or "").split("://", 1)[-1].split("/", 1)[0] or "source"


def build_gpu_site(
    models_doc: dict[str, Any],
    gpu_doc: dict[str, Any],
    sites_cfg: dict[str, Any],
    sponsors_cfg: dict[str, Any],
    generated_at: str,
    analytics_cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    slug = "gpu-rates"
    site = sites_cfg["sites"][slug]
    rates = list(gpu_doc.get("rates") or [])
    status_doc = gpu_doc.get("status") or {}
    sources = list(gpu_doc.get("sources") or [])
    unavailable = list(gpu_doc.get("unavailable") or [])
    collected_at = gpu_doc.get("generated_at") or generated_at
    fetched_at = models_doc["generated_at"]

    rates.sort(key=lambda r: (r.get("price_per_gpu_hour_usd") if r.get("price_per_gpu_hour_usd") is not None else 1e9, r["provider"], r["gpu_model"]))
    providers_sorted = sorted({r["provider"] for r in rates})
    provider_slugs = sorted({r.get("provider_slug", "") for r in rates})
    families_sorted = sorted({r.get("gpu_family") or r["gpu_model"] for r in rates})
    prices = [float(r["price_per_gpu_hour_usd"]) for r in rates if r.get("price_per_gpu_hour_usd") is not None]
    min_price = min(prices) if prices else None
    verified_sources = [s for s in sources if s.get("status") == "verified"]
    unavailable_sources = [s for s in sources if s.get("status") != "verified"]

    # ---- main rate table rows -------------------------------------------------
    rate_rows = []
    for r in rates:
        family = r.get("gpu_family") or r["gpu_model"]
        price = r.get("price_per_gpu_hour_usd")
        inst_price = r.get("price_per_hour_usd")
        billing = r.get("billing") or "on_demand"
        label = GPU_PRICE_TYPE_LABELS.get(r.get("price_type") or "", r.get("price_type") or "")
        if r.get("plan"):
            label += f" · {r['plan']}"
        if r.get("offers_sampled"):
            label += f" (n={int(r['offers_sampled'])})"
        if r.get("gpus_per_instance"):
            label += f" · {int(r['gpus_per_instance'])}-GPU instance"
        src_url = r.get("source_url") or ""
        src_label = gpu_source_label(src_url)
        search = " ".join(
            str(x) for x in [
                r["gpu_model"], family, r["provider"], r.get("price_type"), r.get("plan") or "",
                r.get("region") or "", src_label, billing,
            ]
        ).lower()
        rate_rows.append(
            f"""<tr data-search="{esc(search)}" data-provider="{esc(r.get('provider_slug') or '')}" data-variant="{esc(billing)}" data-group="{esc(family)}">
<td><span class="model-name">{esc(r['gpu_model'])}</span><span class="model-id">{esc(family)}{(' · ' + esc(r['region'])) if r.get('region') else ''}</span></td>
<td class="num" data-v="{r.get('vram_gb') if r.get('vram_gb') is not None else -1}">{fmt_int(r.get('vram_gb')) if r.get('vram_gb') is not None else '—'}</td>
<td>{esc(r['provider'])}</td>
<td><span class="{GPU_BILLING_BADGE.get(billing, 'badge')}">{esc(GPU_BILLING_LABELS.get(billing, billing))}</span></td>
<td style="font-size:12.5px">{esc(label)}</td>
<td class="num" data-v="{price if price is not None else -1}"><strong>{fmt_gpu_price(price)}</strong></td>
<td class="num" data-v="{inst_price if inst_price is not None else -1}">{fmt_gpu_price(inst_price)}</td>
<td style="font-size:12.5px"><a href="{esc(src_url)}" target="_blank" rel="noopener" title="{esc(r.get('source_note') or src_url)}">{esc(src_label)} ↗</a></td>
<td style="font-size:12px;white-space:nowrap">{esc(fmt_time(r.get('fetched_at') or r.get('collected_at')))}</td>
</tr>"""
        )

    prov_opts = "".join(
        f'<option value="{esc(slug_)}">{esc(name)} ({sum(1 for r in rates if r.get("provider_slug") == slug_)})</option>'
        for slug_, name in sorted({(r.get("provider_slug") or "", r["provider"]) for r in rates})
    )
    group_opts = "".join(
        f'<option value="{esc(fam)}">{esc(fam)} ({sum(1 for r in rates if (r.get("gpu_family") or r["gpu_model"]) == fam)})</option>'
        for fam in families_sorted
    )

    # ---- Vast.ai marketplace snapshot ----------------------------------------
    vast_groups: dict[str, dict[str, Any]] = {}
    for r in rates:
        if r.get("provider_slug") != "vastai":
            continue
        g = vast_groups.setdefault(r["gpu_model"], {"vram_gb": r.get("vram_gb"), "n": r.get("offers_sampled")})
        if r.get("price_type") == "lowest_offer":
            g["lowest"] = r.get("price_per_gpu_hour_usd")
        elif r.get("price_type") == "median_offer":
            g["median"] = r.get("price_per_gpu_hour_usd")
    vast_rows_html = "".join(
        f"<tr><td><span class='model-name'>{esc(name)}</span></td>"
        f"<td class='num'>{fmt_int(v.get('vram_gb')) if v.get('vram_gb') is not None else '—'}</td>"
        f"<td class='num'>{fmt_int(v.get('n')) if v.get('n') is not None else '—'}</td>"
        f"<td class='num'>{fmt_gpu_price(v.get('lowest'))}</td>"
        f"<td class='num'>{fmt_gpu_price(v.get('median'))}</td></tr>"
        for name, v in sorted(vast_groups.items(), key=lambda kv: (kv[1].get("lowest") or 1e9))
    )

    # ---- Source / coverage table ---------------------------------------------
    source_rows_html = []
    for s in sources:
        ok = s.get("status") == "verified"
        errors = s.get("errors") or []
        note = s.get("method") or ""
        if s.get("error"):
            note += f" · error: {s['error']}"
        elif errors:
            note += " · partial errors: " + "; ".join(str(e) for e in errors[:2])
        badges = '<span class="badge live">verified</span>' if ok else '<span class="badge tiered">unavailable</span>'
        src_url = s.get("source_url") or ""
        api_url = s.get("api_url")
        link_html = f'<a href="{esc(src_url)}" target="_blank" rel="noopener">{esc(gpu_source_label(src_url))} ↗</a>'
        if api_url and api_url != src_url:
            link_html += f'<br><a href="{esc(api_url)}" target="_blank" rel="noopener">GraphQL API ↗</a>'
        source_rows_html.append(
            f"<tr><td><strong>{esc(s.get('provider') or s.get('id') or '')}</strong></td>"
            f"<td>{badges}</td>"
            f"<td class='num'>{fmt_int(s.get('records'))}</td>"
            f"<td style='font-size:12.5px'>{link_html}</td>"
            f"<td style='font-size:12.5px'>{esc(note)}</td>"
            f"<td style='font-size:12px;white-space:nowrap'>{esc(fmt_time(s.get('fetched_at')))}</td></tr>"
        )
    if unavailable:
        unavailable_html = (
            '<div class="callout warn" style="margin-top:12px"><strong>Unavailable sources (no data filled in):</strong> '
            + "; ".join(f"{esc(u.get('provider'))} — {esc(u.get('reason'))}" for u in unavailable)
            + "</div>"
        )
    else:
        unavailable_html = (
            '<div class="callout ok" style="margin-top:12px"><strong>Unavailable sources:</strong> none — '
            f'all {len(sources)} public sources responded and every row is verified.</div>'
        )

    # ---- source links for the live banner ------------------------------------
    banner_source_links = " · ".join(
        f'<a href="{esc(s.get("source_url") or "")}" target="_blank" rel="noopener">{esc(s.get("provider") or s.get("id"))}</a>'
        for s in sources
    )

    schema_rows = "".join(
        f"<tr><td><code>{esc(f['field'])}</code></td><td style='font-size:12.5px'>{esc(f['type'])}</td><td>{'yes' if f['required'] else 'no'}</td><td style='font-size:12.5px'>{esc(f['description'])}</td><td><span class='badge live'>{esc(f['status'])}</span></td></tr>"
        for f in GPU_SCHEMA_FIELDS
    )

    # Real inference pricing snapshot for cross-link value
    by_id = {m["id"]: m for m in models_doc["models"]}
    featured_ids = ["openai/gpt-6.3-astra", "anthropic/claude-fable-5.2", "google/gemini-4-neon", "deepseek/deepseek-v4.1-flash", "x-ai/grok-4.7"]
    mini_rows = []
    for mid in featured_ids:
        m = by_id.get(mid)
        if not m:
            continue
        pr = m["pricing"]
        mini_rows.append(
            f"<tr><td>{esc(m['name'])}<span class='model-id'>{esc(m['id'])}</span></td><td class='num'>{fmt_usd(pr['input_per_1m'])}</td><td class='num'>{fmt_usd(pr['output_per_1m'])}</td><td class='num'>{fmt_ctx(m['context_length'])}</td></tr>"
        )

    top_slot = si.render_slot_area(sponsors_cfg, slug, "top", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored"))
    inline_slot = si.render_slot_area(sponsors_cfg, slug, "inline", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored"))
    hosting_slot = si.render_slot_area(
        sponsors_cfg, slug, "hosting", {"providers": ["*"]}, site.get("sponsor_disclosure", "Sponsored")
    )
    llm_url = site_href(sites_cfg, "llm-pricing")
    free_url = site_href(sites_cfg, "free-tiers")

    body = f"""
<div class="hero">
  <p class="eyebrow">Site 3 of 3 · GPU Cloud Rates · LIVE DATA</p>
  <h1>GPU Cloud &amp; Inference Rate Comparison</h1>
  <p class="lede">{esc(site["tagline"])}</p>
  <div class="callout ok" id="live-data" style="margin:14px 0 6px">
    <strong><span class="badge live">LIVE DATA</span> Verified GPU cloud rates — collected {esc(fmt_time(collected_at))}</strong><br>
    Sources: {banner_source_links}. Every price row below is read from one of these public APIs or official pricing pages and carries its own <code>source_url</code> and collection timestamp. No price is estimated or synthesized; unavailable sources are never filled in with guesses.
  </div>
  <div class="stats">
    <div class="stat"><div class="v">{fmt_int(len(rates))}</div><div class="l">verified rate rows</div></div>
    <div class="stat"><div class="v">{fmt_int(len(providers_sorted))}</div><div class="l">GPU cloud providers</div></div>
    <div class="stat"><div class="v">{fmt_int(len(families_sorted))}</div><div class="l">GPU models covered</div></div>
    <div class="stat"><div class="v">{fmt_int(len(verified_sources))}/{fmt_int(len(sources))}</div><div class="l">sources verified</div></div>
    <div class="stat"><div class="v">{fmt_gpu_price(min_price)}</div><div class="l">lowest observed $/GPU-hr</div></div>
    <div class="stat"><div class="v">{fmt_int(len(unavailable))}</div><div class="l">unavailable sources</div></div>
  </div>
  <p class="meta-line">Collected {esc(fmt_time(collected_at))} · USD per GPU-hour (instance-billed rows also show $/instance-hr) · <a href="data.json">data.json</a> · <a href="llms.txt">llms.txt</a> · <a href="index.md">index.md</a></p>
</div>

{top_slot}

{hosting_slot}

<section id="rates">
  <div class="sec-head"><div><h2>GPU rate comparison ({fmt_int(len(rates))} verified rows)</h2><p class="sub">Filter by provider, billing type or GPU model, and click a column heading to sort. Sorted by $/GPU-hr ascending by default. Source links open the exact API endpoint or official pricing page.</p></div></div>
  <div class="table-card">
    <div class="toolbar">
      <input id="q" type="search" placeholder="Search GPU, provider, plan, region…" aria-label="Search GPU rates">
      <select id="provider" aria-label="Filter by provider"><option value="">All providers</option>{prov_opts}</select>
      <select id="variant" aria-label="Filter by billing type">
        <option value="">All billing types</option>
        <option value="on_demand">On-demand</option>
        <option value="reserved">Reserved</option>
        <option value="spot">Spot</option>
      </select>
      <select id="group" aria-label="Filter by GPU model"><option value="">All GPUs</option>{group_opts}</select>
      <span class="count" id="count">Showing {fmt_int(len(rates))} of {fmt_int(len(rates))}</span>
    </div>
    <div class="table-scroll">
      <table id="catalog">
        <thead><tr>
          <th class="sortbtn" data-col="0" data-type="str">GPU model</th>
          <th class="num sortbtn" data-col="1" data-type="num">VRAM GB</th>
          <th class="sortbtn" data-col="2" data-type="str">Provider</th>
          <th class="sortbtn" data-col="3" data-type="str">Billing</th>
          <th class="sortbtn" data-col="4" data-type="str">Rate type / plan</th>
          <th class="num sortbtn" data-col="5" data-type="num">$/GPU-hr</th>
          <th class="num sortbtn" data-col="6" data-type="num">$/instance-hr</th>
          <th>Source</th>
          <th>Collected (UTC)</th>
        </tr></thead>
        <tbody>{''.join(rate_rows)}</tbody>
      </table>
    </div>
  </div>
  <p class="note-small">Vast.ai rows are <strong>lowest</strong> and <strong>median</strong> per-GPU hourly rates over the on-demand offers returned by its public marketplace API (up to 64 offers per query; n = offers sampled), computed as <code>dph_total ÷ num_gpus</code>. RunPod rows are its public GraphQL <code>lowestPrice</code> on-demand rates for 1 GPU (Secure Cloud / Community Cloud), with the official pricing page JSON-LD list price used when GraphQL has no availability. Lambda rows are official self-serve list prices per GPU-hour by instance plan (8x/4x/2x/1x, excl. tax). DigitalOcean rows are official per-GPU-hour prices (on-demand, 12-month reserved, spot). CoreWeave rows divide the published instance $/hour by the GPU count per instance (per-GPU = instance ÷ GPUs). All rows: <code>status: "verified"</code>.</p>
</section>

{inline_slot}

<section id="vast-snapshot">
  <div class="sec-head"><div><h2>Vast.ai marketplace snapshot</h2><p class="sub">On-demand marketplace offers per GPU model at collection time (public API, verified + rentable + unrented offers). Lowest and median $/GPU-hour over the offers returned.</p></div></div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>GPU model</th><th class="num">VRAM GB</th><th class="num">Offers sampled</th><th class="num">Lowest $/GPU-hr</th><th class="num">Median $/GPU-hr</th></tr></thead>
      <tbody>{vast_rows_html}</tbody>
    </table>
  </div></div>
</section>

<section id="sources">
  <div class="sec-head"><div><h2>Sources &amp; collection status</h2><p class="sub">Public endpoints and official pricing pages called on {esc(fmt_time(collected_at))}. A source that cannot be fetched is listed as unavailable and its rows are omitted — never filled with guesses.</p></div></div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>Provider</th><th>Status</th><th class="num">Records</th><th>Source</th><th>Method / note</th><th>Collected</th></tr></thead>
      <tbody>{''.join(source_rows_html)}</tbody>
    </table>
  </div></div>
  {unavailable_html}
</section>

<section>
  <div class="sec-head"><div><h2>Methodology &amp; limitations</h2></div></div>
  <div class="card">
    <ul style="margin:0;padding-left:20px;font-size:14px;color:#334155">
      <li><strong>Vast.ai</strong> is a marketplace: its numbers are the lowest and median of live host offers (verified, rentable, unrented) returned by the public API, not a provider list price. Availability and prices fluctuate continuously.</li>
      <li><strong>RunPod</strong> values come from the public GraphQL <code>gpuTypes.lowestPrice</code> field for a 1-GPU on-demand pod in Secure Cloud or Community Cloud; the pricing page JSON-LD list price fills Secure Cloud GPUs that had no live availability at collection time.</li>
      <li><strong>Lambda</strong> prices are self-serve on-demand list prices per GPU-hour for the 8x / 4x / 2x / 1x instance plans shown on lambda.ai/pricing, excluding applicable tax.</li>
      <li><strong>DigitalOcean</strong> GPU Droplets prices are official per-GPU-hour prices for on-demand, 12-month reserved, and spot plans.</li>
      <li><strong>CoreWeave</strong> publishes instance prices; per-GPU rates are the published $/hour divided by the GPU count per instance (GB200/GB300 NVL72 list 4 GPUs per instance).</li>
      <li>Every row includes <code>source_url</code>, <code>source_note</code>, <code>fetched_at</code> / <code>collected_at</code> and <code>status: "verified"</code>. No price is estimated.</li>
    </ul>
  </div>
</section>

<section>
  <div class="sec-head"><div><h2>Rate record schema (data.json → rates[])</h2><p class="sub">Fields shipped in <code>sites/gpu-rates/data.json</code> and the unified schema <code>api/schema.json</code> ($defs.GpuRateRecord).</p></div></div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>Field</th><th>Type</th><th>Required</th><th>Description</th><th>Status</th></tr></thead>
      <tbody>{schema_rows}</tbody>
    </table>
  </div></div>
</section>

<section>
  <div class="sec-head"><div><h2>Token inference pricing (for comparison)</h2><p class="sub">Inference is often compared per token rather than per GPU-hour. These are live OpenRouter list prices fetched {esc(fmt_time(fetched_at))}.</p></div></div>
  <div class="table-card"><div class="table-scroll">
    <table>
      <thead><tr><th>Model</th><th class="num">Input $/1M</th><th class="num">Output $/1M</th><th class="num">Context</th></tr></thead>
      <tbody>{''.join(mini_rows)}</tbody>
    </table>
  </div></div>
  <p class="note-small"><a href="{esc(llm_url)}">See all {fmt_int(models_doc['stats']['canonical_models'])} models on LLM Pricing →</a> · <a href="{esc(free_url)}">Free tiers →</a></p>
</section>

{network_section(sites_cfg, exclude=slug)}

{agents_section(sites_cfg, slug, "This site is the GPU cloud rate comparison: verified per-GPU-hour prices with source_url and collection timestamps.")}
"""
    seo_description = (
        f"Verified GPU cloud hourly rates in USD per GPU-hour: {fmt_int(len(rates))} rate rows across "
        f"{fmt_int(len(providers_sorted))} providers ({', '.join(providers_sorted)}) and {fmt_int(len(families_sorted))} GPUs, "
        "each with a source URL and collection timestamp. No prices are estimated."
    )
    json_ld = make_dataset_json_ld(
        sites_cfg=sites_cfg,
        slug=slug,
        name=site["title"],
        description=seo_description,
        date_modified=iso_lastmod(collected_at or gpu_doc.get("generated_at"), generated_at),
        keywords=["GPU cloud pricing", "GPU hourly rates", "AI compute pricing"] + providers_sorted,
    )
    page = page_shell(
        sites_cfg=sites_cfg,
        slug=slug,
        title=site["title"],
        description=site["description"],
        body=body,
        extra_footer=f"GPU rates: LIVE DATA collected {esc(fmt_time(collected_at))} from official public APIs and pricing pages ({esc(', '.join(providers_sorted))}). Every row carries source_url + fetched_at; no estimates.",
        include_catalog_js=True,
        seo_description=seo_description,
        json_ld=json_ld,
        analytics_cfg=analytics_cfg,
    )

    # Markdown version
    md_lines = [
        f"# {site['title']}",
        "",
        f"> {site['tagline']}",
        "",
        f"**STATUS: LIVE DATA** — collected {collected_at} from {len(verified_sources)}/{len(sources)} verified public sources.",
        "",
        "## Summary",
        f"- Verified rate rows: {len(rates)}",
        f"- GPU cloud providers: {len(providers_sorted)} ({', '.join(providers_sorted)})",
        f"- GPU models covered: {len(families_sorted)}",
        f"- Sources verified: {len(verified_sources)} of {len(sources)}",
        f"- Unavailable sources: {len(unavailable)}",
        f"- Lowest observed $/GPU-hr: {fmt_gpu_price(min_price)}",
        f"- Unit: {gpu_doc.get('unit')}",
        "",
        "## Verified GPU rates (sorted by $/GPU-hr)",
        "",
        "| GPU model | VRAM GB | Provider | Billing | Rate type / plan | $/GPU-hr | $/instance-hr | Source | Collected |",
        "| --- | ---: | --- | --- | --- | ---: | ---: | --- | --- |",
    ]
    for r in rates:
        label = GPU_PRICE_TYPE_LABELS.get(r.get("price_type") or "", r.get("price_type") or "")
        if r.get("plan"):
            label += f" · {r['plan']}"
        if r.get("offers_sampled"):
            label += f" (n={int(r['offers_sampled'])})"
        if r.get("gpus_per_instance"):
            label += f" · {int(r['gpus_per_instance'])}-GPU instance"
        md_lines.append(
            f"| {r['gpu_model']} | {r.get('vram_gb') if r.get('vram_gb') is not None else '—'} | {r['provider']} | {GPU_BILLING_LABELS.get(r.get('billing'), r.get('billing'))} | {label} | {fmt_gpu_price(r.get('price_per_gpu_hour_usd'))} | {fmt_gpu_price(r.get('price_per_hour_usd'))} | {r.get('source_url')} | {r.get('fetched_at')} |"
        )
    md_lines += [
        "",
        "## Sources & collection status",
        "",
        "| Provider | Status | Records | Source | Method | Collected |",
        "| --- | --- | ---: | --- | --- | --- |",
    ]
    for s in sources:
        md_lines.append(
            f"| {s.get('provider')} | {s.get('status')} | {s.get('records', 0)} | {s.get('source_url')} | {s.get('method')} | {s.get('fetched_at')} |"
        )
    md_lines += ["", f"Unavailable sources: {', '.join(u['provider'] for u in unavailable) if unavailable else 'none'}", ""]
    md_lines += [
        "## Files",
        "",
        f"- data.json: {site_public_url(sites_cfg, slug)}data.json",
        f"- llms.txt: {site_public_url(sites_cfg, slug)}llms.txt",
        f"- HTML: {site_public_url(sites_cfg, slug)}index.html",
        "",
        "## Network",
        "",
    ]
    for item in network_links(sites_cfg, exclude=slug):
        md_lines.append(f"- [{item['title']}]({item['url']}) — {item['description']}")
    md_lines += ["", "## Sponsor disclosure", "", sponsors_cfg.get("disclosure", ""), ""]
    index_md = "\n".join(md_lines)

    # Cheapest row per GPU family for llms.txt
    cheapest_by_family: dict[str, dict[str, Any]] = {}
    for r in rates:
        fam = r.get("gpu_family") or r["gpu_model"]
        cur = cheapest_by_family.get(fam)
        if cur is None or (r.get("price_per_gpu_hour_usd") or 1e9) < (cur.get("price_per_gpu_hour_usd") or 1e9):
            cheapest_by_family[fam] = r

    llms = f"""# {site['title']}
> {site['tagline']}

STATUS: LIVE DATA — collected {collected_at} (UTC) from {len(verified_sources)}/{len(sources)} verified public sources.
Canonical: {site_public_url(sites_cfg, slug)}
Unit: USD per GPU per hour (price_per_gpu_hour_usd); price_per_hour_usd is the full-instance hourly price when instance-billed.
Every row has source_url, fetched_at/collected_at, and status="verified". No price is estimated.

## Key facts
- Verified rate rows: {len(rates)}
- Providers: {len(providers_sorted)} ({', '.join(providers_sorted)})
- GPU models covered: {len(families_sorted)}
- Sources verified: {len(verified_sources)} of {len(sources)} · unavailable: {len(unavailable)}
- Lowest observed $/GPU-hr: {fmt_gpu_price(min_price)}
- Collection timestamp: {collected_at}

## Sources
""" + "\n".join(
        f"- {s.get('provider')}: {s.get('status')} — {s.get('source_url')} ({s.get('records', 0)} rows) — {s.get('method')}"
        for s in sources
    ) + f"""
- Unavailable: {', '.join(u['provider'] for u in unavailable) if unavailable else 'none'}

## Cheapest verified rate per GPU model
""" + "\n".join(
        f"- {fam}: {fmt_gpu_price(r.get('price_per_gpu_hour_usd'))}/GPU-hr — {r['provider']} ({GPU_BILLING_LABELS.get(r.get('billing'), r.get('billing'))}, {GPU_PRICE_TYPE_LABELS.get(r.get('price_type') or '', r.get('price_type') or '')}) — {r.get('source_url')}"
        for fam, r in sorted(cheapest_by_family.items(), key=lambda kv: (kv[1].get("price_per_gpu_hour_usd") or 1e9))
    ) + f"""

## Machine-readable files
- [data.json]({site_public_url(sites_cfg, slug)}data.json): status, sources, providers, unavailable, rates[] (all columns), schema_fields, related token pricing, network, sponsor state
- [index.md]({site_public_url(sites_cfg, slug)}index.md) · [index.html]({site_public_url(sites_cfg, slug)}index.html)
- Global dataset: data/gpu_rates.json · unified schema: api/schema.json ($defs.GpuRateRecord)

## Network sites
"""
    for item in network_links(sites_cfg, exclude=slug):
        llms += f"- [{item['title']}]({item['url']}): {item['description']} (data: {item['data_url']})\n"

    data_json = {
        "schema_version": "1.0",
        "site": slug,
        "title": site["title"],
        "description": site["description"],
        "canonical_url": site_public_url(sites_cfg, slug),
        "generated_at": generated_at,
        "collected_at": collected_at,
        "currency": "USD",
        "unit": gpu_doc.get("unit"),
        "status": status_doc,
        "sources": sources,
        "providers": gpu_doc.get("providers") or [],
        "unavailable": unavailable,
        "gpu_families": families_sorted,
        "schema_version_gpu_record": "1.0",
        "schema_fields": GPU_SCHEMA_FIELDS,
        "rates": rates,
        "related": {
            "inference_token_pricing": site_href(sites_cfg, "llm-pricing"),
            "inference_token_pricing_data": site_public_url(sites_cfg, "llm-pricing") + "data.json",
            "inference_token_pricing_source_fetched_at": fetched_at,
        },
        "network": network_links(sites_cfg, exclude=slug),
        "sponsors": si.sponsor_summary_for_data(sponsors_cfg, slug, ["top", "inline", "hosting"]),
        "links": own_links(sites_cfg, slug),
    }

    site_dir = PROJECT_ROOT / "sites" / slug
    site_dir.mkdir(parents=True, exist_ok=True)
    (site_dir / "index.html").write_text(page, encoding="utf-8")
    (site_dir / "index.md").write_text(index_md, encoding="utf-8")
    (site_dir / "llms.txt").write_text(llms, encoding="utf-8")
    (site_dir / "data.json").write_text(json.dumps(data_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_csv_rows(
        site_dir / "data.csv",
        [
            "row_id", "provider", "provider_slug", "gpu_model", "gpu_family", "vram_gb", "region", "billing",
            "price_type", "plan", "price_per_gpu_hour_usd", "price_per_hour_usd", "gpus_per_instance",
            "offers_sampled", "source_url", "source_note", "fetched_at", "collected_at", "status",
        ],
        [
            [
                r.get("row_id"), r.get("provider"), r.get("provider_slug"), r.get("gpu_model"),
                r.get("gpu_family"), r.get("vram_gb"), r.get("region"), r.get("billing"), r.get("price_type"),
                r.get("plan"), r.get("price_per_gpu_hour_usd"), r.get("price_per_hour_usd"),
                r.get("gpus_per_instance"), r.get("offers_sampled"), r.get("source_url"), r.get("source_note"),
                r.get("fetched_at"), r.get("collected_at"), r.get("status"),
            ]
            for r in rates
        ],
    )
    return {"site": slug, "rates_collected": len(rates), "providers": len(providers_sorted), "html_bytes": len(page.encode("utf-8"))}


# --------------------------------------------------------------------------- #
# Redirect pages (/go/{provider}) + _redirects
# --------------------------------------------------------------------------- #
def write_redirects(sites_cfg: dict[str, Any], sponsors_cfg: dict[str, Any]) -> dict[str, Any]:
    redirects = sponsors_cfg.get("redirects", {})
    summary = {}
    for slug in SITE_ORDER:
        site = sites_cfg["sites"][slug]
        site_dir = PROJECT_ROOT / "sites" / slug
        go_dir = site_dir / "go"
        go_dir.mkdir(parents=True, exist_ok=True)
        state = {}
        lines = ["# Auto-generated by scripts/build_sites.py — sponsor redirect rules."]
        for provider, entry in redirects.items():
            pdir = go_dir / provider
            pdir.mkdir(parents=True, exist_ok=True)
            (pdir / "index.html").write_text(
                si.redirect_page_html(provider, entry, site["title"]), encoding="utf-8"
            )
            target = str(entry.get("target_url", ""))
            active = bool(entry.get("active")) and "REPLACE_WITH" not in target and "PLACEHOLDER" not in target.upper()
            state[provider] = {
                "label": entry.get("label", provider),
                "target_url": target,
                "affiliate_id": entry.get("affiliate_id"),
                "affiliate_id_status": "placeholder" if "REPLACE_WITH" in str(entry.get("affiliate_id", "")) else "configured",
                "active": bool(entry.get("active")),
                "will_redirect": active,
                "rel": "sponsored nofollow noopener",
            }
            if active:
                lines.append(f"/go/{provider} {target} 302")
                lines.append(f"/go/{provider}/ {target} 302")
            else:
                lines.append(f"# /go/{provider} <inactive: placeholder affiliate id — set active:true and replace ID>")
        (go_dir / "redirects.json").write_text(
            json.dumps(
                {
                    "site": slug,
                    "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "disclosure": sponsors_cfg.get("disclosure"),
                    "redirects": state,
                    "note": "Inactive providers serve a clearly-labeled 'SPONSOR LINK INACTIVE (PLACEHOLDER)' page at /go/{provider}/ and do not redirect.",
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        (site_dir / "_redirects").write_text("\n".join(lines) + "\n", encoding="utf-8")
        summary[slug] = {p: s["will_redirect"] for p, s in state.items()}
    return summary


# --------------------------------------------------------------------------- #
# api/network.json
# --------------------------------------------------------------------------- #
def write_network_index(
    models_doc: dict[str, Any],
    free_doc: dict[str, Any],
    gpu_doc: dict[str, Any],
    diff_log: dict[str, Any],
    endpoints_doc: dict[str, Any],
    sites_cfg: dict[str, Any],
    sponsors_cfg: dict[str, Any],
    generated_at: str,
) -> dict[str, Any]:
    api_dir = PROJECT_ROOT / "api"
    api_dir.mkdir(parents=True, exist_ok=True)
    sites = {}
    for slug in SITE_ORDER:
        site = sites_cfg["sites"][slug]
        base = site_public_url(sites_cfg, slug)
        entry = {
            "title": site["title"],
            "description": site["description"],
            "url": base + "index.html",
            "data_url": base + "data.json",
            "llms_txt_url": base + "llms.txt",
            "index_md_url": base + "index.md",
        }
        if slug == "llm-pricing":
            entry["stats"] = models_doc["stats"]
            entry["featured_model_ids"] = [m["id"] for m in models_doc["models"] if m["id"] in {fm["id"] for fm in load_json(PROJECT_ROOT / "config" / "featured.json", {}).get("featured_models", [])}]
        elif slug == "free-tiers":
            entry["stats"] = free_doc["stats"]
        elif slug == "gpu-rates":
            gpu_status = dict(gpu_doc.get("status") or {})
            gpu_status["collection_status"] = "live" if gpu_doc.get("rates") else gpu_status.get("collection_status", "unavailable")
            entry["stats"] = gpu_status
            entry["collected_at"] = gpu_doc.get("generated_at")
            entry["sources_verified"] = sum(1 for s in (gpu_doc.get("sources") or []) if s.get("status") == "verified")
            entry["providers"] = [p.get("name") for p in (gpu_doc.get("providers") or []) if p.get("status") == "verified"]
        sites[slug] = entry

    prefix = f"{site_base_url(sites_cfg)}/" if site_base_url(sites_cfg) else "/"
    index = {
        "schema_version": "1.0",
        "name": sites_cfg["network_name"],
        "tagline": sites_cfg["network_tagline"],
        "generated_at": generated_at,
        "source": models_doc["source"],
        "stats": models_doc["stats"],
        "free_tier_stats": free_doc["stats"],
        "endpoints_cached_models": len(endpoints_doc.get("models") or {}),
        "diff_log": {
            "created_at": diff_log.get("created_at"),
            "updated_at": diff_log.get("updated_at"),
            "entries": len(diff_log.get("entries", [])),
            "latest_type": (diff_log.get("entries") or [{}])[-1].get("type"),
        },
        "sites": sites,
        "api": {
            "json_schema": prefix + "api/schema.json",
            "mcp_tools": prefix + "mcp/tools.json",
            "mcp_server": prefix + "mcp/server.py",
            "mcp_examples": prefix + "mcp/example_responses.json",
            "mcp_tools_list": ["get_model_price", "list_free_tiers", "compare_providers"],
            "data_files": {
                "models": prefix + "data/models.json",
                "free_tiers": prefix + "data/free_tiers.json",
                "gpu_rates": prefix + "data/gpu_rates.json",
                "diff_log": prefix + "data/diff_log.json",
                "endpoints": prefix + "data/endpoints.json",
            },
        },
        "sponsors": {
            "policy": sponsors_cfg.get("disclosure"),
            "redirect_base": sponsors_cfg.get("redirect_base", "/go"),
            "active_slots": sum(1 for s in sponsors_cfg.get("slots", []) if s.get("active")),
            "active_providers": sorted({str(s.get("provider")) for s in sponsors_cfg.get("slots", []) if s.get("active")}),
            "configured_slots": len(sponsors_cfg.get("slots", [])),
            "default_active": sponsors_cfg.get("default_active", False),
        },
    }
    (api_dir / "network.json").write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return index


# --------------------------------------------------------------------------- #
# Root hub (GitHub Pages entry point): index.html + llms.txt + .nojekyll
# --------------------------------------------------------------------------- #
def build_hub(
    models_doc: dict[str, Any],
    free_doc: dict[str, Any],
    gpu_doc: dict[str, Any],
    diff_log: dict[str, Any],
    endpoints_doc: dict[str, Any],
    sites_cfg: dict[str, Any],
    sponsors_cfg: dict[str, Any],
    generated_at: str,
    analytics_cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    base = site_base_url(sites_cfg)
    hub_url = (base + "/") if base else "/"
    stats = models_doc["stats"]
    free_stats = free_doc.get("stats", {})
    fetched_at = models_doc.get("generated_at")
    updated_at = diff_log.get("updated_at")
    entries = diff_log.get("entries", [])
    endpoints_cached = len(endpoints_doc.get("models") or {})
    free_canonical = free_stats.get("free_canonical_models", 0)
    gpu_rates = gpu_doc.get("rates") or []
    gpu_status = gpu_doc.get("status") or {}
    gpu_collected_at = gpu_doc.get("generated_at")
    gpu_providers = len({r["provider"] for r in gpu_rates})
    gpu_models = len({r.get("gpu_family") or r["gpu_model"] for r in gpu_rates})
    site_links = {slug: site_public_url(sites_cfg, slug) for slug in SITE_ORDER}
    active_slots = [
        s for s in sponsors_cfg.get("slots", []) if s.get("active", sponsors_cfg.get("default_active", False))
    ]
    active_providers = sorted({str(s.get("provider")) for s in active_slots})
    active_summary = ", ".join(active_providers) if active_providers else "none"
    hub_disclosure = sites_cfg.get("sponsor_disclosure", "Sponsored")
    hub_slot = si.render_slot_area(
        sponsors_cfg, "hub", "hosting", {"providers": ["*"]}, hub_disclosure, link_prefix="sites/llm-pricing/go/"
    )

    cards = []
    for slug in SITE_ORDER:
        site = sites_cfg["sites"][slug]
        rel = f"sites/{slug}/"
        if slug == "gpu-rates":
            extra_badge = '<span class="badge live">LIVE DATA</span>'
            stat_line = f"{fmt_int(len(gpu_rates))} verified rates · {fmt_int(gpu_providers)} providers · {fmt_int(gpu_models)} GPUs · collected {fmt_time(gpu_collected_at)}"
        elif slug == "free-tiers":
            extra_badge = f'<span class="badge free">{fmt_int(stats["free_entries"])} free entries</span>'
            stat_line = f"{fmt_int(free_canonical)} canonical free models · {fmt_int(free_stats.get('providers_with_free_models', 0))} providers"
        else:
            extra_badge = '<span class="badge open">LIVE DATA</span>'
            stat_line = f"{fmt_int(stats['canonical_models'])} canonical models · {fmt_int(stats['providers'])} providers"
        cards.append(
            f"""<div class="net-card">
  <div class="site-short">Site {site.get('order', '')} · {esc(site.get('short', slug))}</div>
  <div class="t">{esc(site['title'])} {extra_badge}</div>
  <div class="d">{esc(site['description'])}</div>
  <div class="note-small" style="margin:0 0 4px">{esc(stat_line)}</div>
  <div class="links"><a href="{rel}index.html">Open site →</a><a href="{rel}data.json">data.json</a><a href="{rel}llms.txt">llms.txt</a><a href="{rel}index.md">index.md</a></div>
</div>"""
        )

    machine_files = [
        ("api/network.json", "Unified network index", "Site URLs, stats, API/MCP pointers, sponsor policy."),
        ("api/schema.json", "Unified JSON API schema", "JSON Schema 2020-12: ModelPrice, FreeTierEntry, GpuRateRecord, SponsorBlock, NetworkIndex…"),
        ("llms.txt", "Root llms.txt", "Concise agent guide to the whole network (llmstxt.org format)."),
        ("mcp/tools.json", "MCP tool schemas", "get_model_price · list_free_tiers · compare_providers."),
        ("mcp/server.py", "Public MCP server (stdio)", "Stdlib-only JSON-RPC 2.0 server over data/*.json."),
        ("mcp/example_responses.json", "MCP example responses", "Real tool outputs; the active-sponsor case is marked EXAMPLE."),
        ("data/models.json", "Global model dataset", "All normalized model prices (USD per 1M tokens)."),
        ("data/free_tiers.json", "Free-tier dataset", "Free entries + OpenRouter free-variant rate-limit policy."),
        ("data/gpu_rates.json", "GPU cloud rates dataset", "Verified GPU hourly rates with source_url + collected_at per row."),
        ("data/diff_log.json", "Price change log", "Baseline snapshot + per-run diffs (every 6 hours)."),
        ("data/endpoints.json", "Provider endpoints cache", "Real per-provider prices for featured models."),
    ]
    machine_cards = "".join(
        f'<div class="card"><h3><a href="{esc(path)}"><code>{esc(path)}</code></a></h3>'
        f'<p class="sub" style="margin:0 0 4px"><strong>{esc(title)}</strong></p>'
        f'<p class="sub" style="margin:0">{esc(desc)}</p></div>'
        for path, title, desc in machine_files
    )

    body = f"""
<div class="hero">
  <p class="eyebrow">AI Pricing Network · GitHub Pages</p>
  <h1>AI · LLM · GPU pricing data for humans and AI agents</h1>
  <p class="lede">{esc(sites_cfg['network_tagline'])} One shared dataset and pipeline feed three interlinked niche sites, structured JSON files, a unified schema, and a public MCP server. Every LLM price below is pulled live from the public OpenRouter Models API — no estimates, no synthesized numbers.</p>
  <div class="stats">
    <div class="stat"><div class="v">{fmt_int(stats['canonical_models'])}</div><div class="l">canonical LLM models (entries: {fmt_int(stats['api_entries_total'])})</div></div>
    <div class="stat"><div class="v">{fmt_int(stats['providers'])}</div><div class="l">providers</div></div>
    <div class="stat"><div class="v">{fmt_int(free_canonical)}</div><div class="l">free models ($0 in/out)</div></div>
    <div class="stat"><div class="v">{fmt_int(len(gpu_rates))}</div><div class="l">verified GPU cloud rates</div></div>
    <div class="stat"><div class="v">{fmt_int(endpoints_cached)}</div><div class="l">models with cached provider endpoints</div></div>
    <div class="stat"><div class="v">{fmt_int(len(entries))}</div><div class="l">diff-log runs recorded</div></div>
    <div class="stat"><div class="v">6h</div><div class="l">automatic refresh cadence (GitHub Actions)</div></div>
  </div>
  <p class="meta-line">Data fetched {esc(fmt_time(fetched_at))} · page generated {esc(fmt_time(generated_at))} · USD per 1M tokens · <a href="llms.txt">llms.txt</a> · <a href="api/network.json">api/network.json</a></p>
</div>

{hub_slot}

<section>
  <div class="sec-head"><div><h2>Three interlinked niche sites</h2><p class="sub">Pick a site, or jump straight to its machine-readable data files.</p></div></div>
  <div class="network-grid">{''.join(cards)}</div>
</section>

<section>
  <div class="sec-head"><div><h2>Machine-readable layer: API · data · MCP</h2><p class="sub">Everything the sites show is also published as plain JSON, llms.txt guides, a JSON Schema, and an MCP server.</p></div></div>
  <div class="network-grid">{machine_cards}</div>
</section>

<section>
  <div class="callout ok">
    <strong>Automatic 6-hour refresh:</strong> GitHub Actions runs <code>scripts/fetch_openrouter.py</code> on cron <code>0 */6 * * *</code> (UTC), diffs prices against the previous snapshot, rebuilds all three sites, commits changes, and redeploys this site. Last data fetch: {esc(fmt_time(fetched_at))} · last diff-log update: {esc(fmt_time(updated_at))}.
  </div>
  <p class="note-small">Machine layer guide: <a href="llms.txt">llms.txt</a> · reproducibility: <a href="README.md">README.md</a> · source: <a href="{esc(models_doc['source']['url'])}" target="_blank" rel="noopener">OpenRouter Models API</a>. Active affiliate slots: {esc(active_summary)} (labeled "Sponsored · Affiliate link", <code>rel="sponsored nofollow noopener"</code>); placeholder slots stay <code>active: false</code>. GPU cloud rates are <strong>live data</strong> ({fmt_int(len(gpu_rates))} verified rows from {fmt_int(gpu_providers)} providers, collected {esc(fmt_time(gpu_collected_at))}) with a source URL and collection timestamp on every row.</p>
</section>
"""

    nav_links = "".join(
        f'<a href="sites/{s}/index.html">{esc(sites_cfg["sites"][s]["short"])}</a>' for s in SITE_ORDER
    )
    foot_links = " · ".join(
        f'<a href="sites/{s}/index.html">{esc(sites_cfg["sites"][s]["short"])}</a>' for s in SITE_ORDER
    )
    hub_title = f"{sites_cfg['network_name']} — AI · LLM · GPU pricing data for humans and AI agents"
    hub_description = (
        f"Open, machine-readable AI pricing data for humans and AI agents: {fmt_int(stats['canonical_models'])} canonical LLM models, "
        f"{fmt_int(free_canonical)} free models, and {fmt_int(len(gpu_rates))} verified GPU cloud rates from {fmt_int(gpu_providers)} providers — "
        "JSON, CSV, llms.txt, a JSON Schema, and a stdio MCP server."
    )
    hub_json_ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": hub_url + "#website",
                "name": sites_cfg["network_name"],
                "url": hub_url,
                "description": hub_description,
                "inLanguage": "en",
                "publisher": {"@id": hub_url + "#organization"},
            },
            {
                "@type": "Organization",
                "@id": hub_url + "#organization",
                "name": ORGANIZATION_NAME,
                "url": hub_url,
                "sameAs": [REPO_URL],
            },
        ],
    }
    hub_head_seo = render_head_seo(
        sites_cfg=sites_cfg,
        canonical_url=hub_url,
        title=hub_title,
        description=hub_description,
        json_ld=hub_json_ld,
        analytics_cfg=analytics_cfg,
        og_type="website",
    )
    hub_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(hub_title)}</title>
{hub_head_seo}
<link rel="alternate" type="text/plain" href="llms.txt">
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <div class="wrap bar">
    <a class="brand" href="index.html"><span class="mark">AI</span>{esc(sites_cfg['network_name'])}</a>
    <nav class="sites" aria-label="Network sites">{nav_links}</nav>
    <a class="agent-pill" href="llms.txt">llms.txt · For AI agents →</a>
  </div>
</header>
<main class="wrap">
{body}
</main>
<footer>
  <div class="wrap foot">
    <div><strong>{esc(sites_cfg['network_name'])}</strong> — static GitHub Pages hub · refreshed every 6 hours by GitHub Actions<br>Source: OpenRouter Models API (fetched {esc(fmt_time(fetched_at))}). Sponsored placements are labeled and never affect prices or rankings.</div>
    <div>Network: {foot_links}<br><a href="llms.txt">llms.txt</a> · <a href="api/network.json">api/network.json</a> · <a href="README.md">README.md</a></div>
  </div>
</footer>
</body>
</html>
"""

    llms_lines = [
        f"# {sites_cfg['network_name']}",
        f"> {sites_cfg['network_tagline']}",
        "",
        f"Canonical: {hub_url}",
        f"Data source: OpenRouter Models API ({models_doc['source']['url']}) — fetched {fetched_at}",
        "Refresh: automatic every 6 hours via GitHub Actions (cron '0 */6 * * *' UTC): fetch → diff → rebuild → deploy.",
        "Unit: USD per 1,000,000 tokens unless a field name says per_request.",
        "No prices are estimated; all LLM price values come from the live API response.",
        "",
        "## Sites",
    ]
    for slug in SITE_ORDER:
        site = sites_cfg["sites"][slug]
        site_url = site_links[slug]
        llms_lines.append(
            f"- [{site['title']}]({site_url}index.html): {site['description']} — data: {site_url}data.json · guide: {site_url}llms.txt · markdown: {site_url}index.md"
        )
    llms_lines += [
        "",
        "## Machine-readable files",
        f"- [api/network.json]({hub_url}api/network.json): unified network index (site URLs, stats, API/MCP pointers, sponsor policy)",
        f"- [api/schema.json]({hub_url}api/schema.json): unified JSON API schema (JSON Schema 2020-12)",
        f"- [data/models.json]({hub_url}data/models.json): normalized LLM catalog (USD per 1M tokens)",
        f"- [data/free_tiers.json]({hub_url}data/free_tiers.json): free entries + rate-limit policy",
        f"- [data/gpu_rates.json]({hub_url}data/gpu_rates.json): verified GPU cloud hourly rates (source_url + collected_at per row)",
        f"- [data/diff_log.json]({hub_url}data/diff_log.json): baseline snapshot + price-change diffs",
        f"- [data/endpoints.json]({hub_url}data/endpoints.json): per-provider endpoint pricing for featured models",
        f"- [mcp/tools.json]({hub_url}mcp/tools.json): MCP tool schemas (get_model_price, list_free_tiers, compare_providers)",
        f"- [mcp/server.py]({hub_url}mcp/server.py): public stdio MCP server (stdlib only)",
        "",
        "## Key facts",
        f"- Canonical LLM models: {stats['canonical_models']} (API entries: {stats['api_entries_total']}; {stats['alias_entries']} aliases)",
        f"- Providers: {stats['providers']}",
        f"- Free entries: {stats['free_entries']} ({stats['free_canonical_models']} canonical)",
        f"- Models with tiered/time price overrides: {stats['models_with_price_overrides']}",
        f"- Provider endpoints cached for {endpoints_cached} featured models",
        f"- GPU cloud rates: LIVE DATA — {len(gpu_rates)} verified rows from {gpu_providers} providers ({gpu_models} GPU models), collected {gpu_collected_at} (status: {gpu_status.get('collection_status', 'live')})",
        f"- Diff log runs recorded: {len(entries)} (latest: {entries[-1].get('type') if entries else 'none'})",
        "",
        "## Usage notes",
        "- Start with a site's llms.txt or data.json; the LLM Pricing site is the main catalog.",
        "- is_free = id ends with ':free' OR $0 input+output with no per-request fee.",
        f"- Active sponsored slots: {active_summary} (labeled 'Sponsored · Affiliate link'; rel='sponsored nofollow noopener')",
        '- Sponsored links (/go/{provider}) are labeled and use rel="sponsored nofollow"; placeholder slots stay inactive and are not rendered.',
        "- GPU cloud rates: use sites/gpu-rates/data.json rates[] — every row has source_url, fetched_at/collected_at and status=verified; Vast.ai rows are marketplace lowest/median offers, not list prices.",
        "",
    ]
    llms_txt = "\n".join(llms_lines)
    (PROJECT_ROOT / "index.html").write_text(hub_html, encoding="utf-8")
    (PROJECT_ROOT / "llms.txt").write_text(llms_txt, encoding="utf-8")
    (PROJECT_ROOT / ".nojekyll").write_text("", encoding="utf-8")
    return {
        "hub_html_bytes": len(hub_html.encode("utf-8")),
        "llms_txt_bytes": len(llms_txt.encode("utf-8")),
    }


# --------------------------------------------------------------------------- #
# robots.txt + sitemap.xml (generated on every build)
# --------------------------------------------------------------------------- #
def build_robots_txt(sites_cfg: dict[str, Any]) -> str:
    base = site_base_url(sites_cfg)
    lines = [
        "# robots.txt — AI Pricing Network",
        "# Public, machine-readable AI pricing data. All crawlers are welcome, including AI crawlers and assistants.",
        "",
        "User-agent: *",
        "Allow: /",
        "",
        "# AI search, assistant, and training crawlers — explicitly allowed",
    ]
    for ua in AI_CRAWLERS:
        lines += [f"User-agent: {ua}", "Allow: /", ""]
    lines += [f"Sitemap: {base}/sitemap.xml", ""]
    return "\n".join(lines)


def build_sitemap_xml(
    sites_cfg: dict[str, Any],
    models_doc: dict[str, Any],
    free_doc: dict[str, Any],
    gpu_doc: dict[str, Any],
    generated_at: str,
) -> str:
    base = site_base_url(sites_cfg)
    hub_url = (base + "/") if base else "/"
    hub_lastmod = iso_lastmod(
        max_iso(
            (models_doc.get("source") or {}).get("fetched_at") or models_doc.get("generated_at"),
            free_doc.get("generated_at"),
            gpu_doc.get("generated_at"),
        ),
        generated_at,
    )
    site_lastmods = {
        "llm-pricing": iso_lastmod(models_doc.get("generated_at"), generated_at),
        "free-tiers": iso_lastmod(free_doc.get("generated_at"), generated_at),
        "gpu-rates": iso_lastmod(gpu_doc.get("generated_at"), generated_at),
    }
    entries: list[tuple[str, str]] = [
        (hub_url, hub_lastmod),
        (f"{base}/llms.txt", hub_lastmod),
        (f"{base}/api/network.json", hub_lastmod),
        (f"{base}/api/schema.json", hub_lastmod),
    ]
    for slug in SITE_ORDER:
        site_base = site_public_url(sites_cfg, slug)
        lm = site_lastmods[slug]
        entries += [
            (site_base, lm),
            (site_base + "index.html", lm),
            (site_base + "index.md", lm),
            (site_base + "llms.txt", lm),
            (site_base + "data.json", lm),
            (site_base + "data.csv", lm),
        ]
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod in entries:
        lines += [
            "  <url>",
            f"    <loc>{esc(loc)}</loc>",
            f"    <lastmod>{esc(lastmod)}</lastmod>",
            "  </url>",
        ]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def generate_crawler_files(project_root: Path | str | None = None, generated_at: str | None = None) -> dict[str, str]:
    """Return {'robots.txt': ..., 'sitemap.xml': ...} built from the given project's data/config."""
    root = Path(project_root or PROJECT_ROOT)
    sites_cfg = load_json(root / "config" / "sites.json")
    if not sites_cfg:
        raise SystemExit(f"config/sites.json missing under {root}")
    models_doc = load_json(root / "data" / "models.json", {}) or {}
    free_doc = load_json(root / "data" / "free_tiers.json", {}) or {}
    gpu_doc = load_json(root / "data" / "gpu_rates.json", {}) or {}
    gen_at = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {
        "robots.txt": build_robots_txt(sites_cfg),
        "sitemap.xml": build_sitemap_xml(sites_cfg, models_doc, free_doc, gpu_doc, gen_at),
    }


def write_crawler_files(project_root: Path | str | None = None, generated_at: str | None = None) -> dict[str, int]:
    root = Path(project_root or PROJECT_ROOT)
    files = generate_crawler_files(root, generated_at)
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    return {name: len(text.encode("utf-8")) for name, text in files.items()}


# --------------------------------------------------------------------------- #
# Entry point
# --------------------------------------------------------------------------- #
def build_all(project_root: Path | None = None) -> dict[str, Any]:
    global PROJECT_ROOT
    root = Path(project_root or PROJECT_ROOT).resolve()
    PROJECT_ROOT = root
    data_dir = root / "data"
    models_doc = load_json(data_dir / "models.json")
    free_doc = load_json(data_dir / "free_tiers.json")
    gpu_doc = load_json(data_dir / "gpu_rates.json")
    diff_log = load_json(data_dir / "diff_log.json", {"entries": []})
    endpoints_doc = load_json(data_dir / "endpoints.json", {"models": {}})
    sites_cfg = load_json(root / "config" / "sites.json")
    sponsors_cfg = load_json(root / "config" / "sponsors.json")
    featured_cfg = load_json(root / "config" / "featured.json", {})
    analytics_cfg = load_json(root / "config" / "analytics.json", {}) or {}
    if not models_doc or not free_doc:
        raise SystemExit("data/models.json or data/free_tiers.json missing — run scripts/fetch_openrouter.py first.")
    if not gpu_doc or not gpu_doc.get("rates"):
        raise SystemExit("data/gpu_rates.json missing or has no verified rates — run scripts/fetch_gpu_rates.py first.")

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    # Refresh generated_at in docs to build time without altering source fetched_at
    results = []
    results.append(build_llm_site(models_doc, diff_log, sites_cfg, sponsors_cfg, featured_cfg, generated_at, analytics_cfg))
    results.append(build_free_site(free_doc, models_doc, sites_cfg, sponsors_cfg, generated_at, analytics_cfg))
    results.append(build_gpu_site(models_doc, gpu_doc, sites_cfg, sponsors_cfg, generated_at, analytics_cfg))
    redirect_summary = write_redirects(sites_cfg, sponsors_cfg)
    network_index = write_network_index(models_doc, free_doc, gpu_doc, diff_log, endpoints_doc, sites_cfg, sponsors_cfg, generated_at)
    hub_result = build_hub(models_doc, free_doc, gpu_doc, diff_log, endpoints_doc, sites_cfg, sponsors_cfg, generated_at, analytics_cfg)
    crawler_files = write_crawler_files(root, generated_at)
    return {
        "generated_at": generated_at,
        "sites": results,
        "redirect_will_redirect": redirect_summary,
        "network_index_sites": list(network_index["sites"].keys()),
        "hub": hub_result,
        "crawler_files": crawler_files,
    }


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="Rebuild static sites from local data files.")
    ap.add_argument("--project-root", default=str(PROJECT_ROOT))
    a = ap.parse_args()
    out = build_all(Path(a.project_root))
    print(json.dumps(out, ensure_ascii=False, indent=2))
