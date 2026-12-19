# AI Pricing Network — Phase 1 MVP

An English-first, **AI · LLM · GPU pricing data network** for both human visitors and AI agents.
One dataset pipeline feeds three interlinked niche sites, structured JSON files, a unified JSON API schema, and a public stdio MCP server — with a context-aware sponsor slot layer that ships **inactive by default**.

> **Real data only.** Every LLM price in this repository comes from a live call to the public OpenRouter Models API (`https://openrouter.ai/api/v1/models`) and the OpenRouter Model Endpoints API. GPU cloud rates come from public provider APIs and official pricing pages (`scripts/fetch_gpu_rates.py` → `data/gpu_rates.json`), and every GPU row carries `source_url`, `fetched_at`/`collected_at` and `status: "verified"`. No prices are estimated or synthesized; sources that cannot be fetched are listed as `unavailable` and never filled with guesses.

Latest build: `fetched_at = 2026-12-19T12:47:18Z` · `generated_at = 2026-12-19T12:47:30Z` (UTC)

| Metric | Value |
| --- | ---: |
| API entries returned | 479 |
| Canonical models (aliases excluded) | 451 |
| Alias entries (`~…`) | 28 |
| Providers | 58 |
| Free entries (`is_free`) | 15 (13 canonical + 2 aliases) |
| Standard / batch / TEE / free variants (canonical) | 335 / 91 / 13 / 12 |
| Zero-priced per-token but per-request billed (Lyria — **not** free) | 3 |
| Route-dependent ("variable") priced routers (`-1` sentinel) | 8 canonical (+1 alias) |
| Models with conditional price overrides | 81 |
| Open-weight canonical models | 193 |
| Featured models with cached provider endpoints | 10 |
| GPU rates collected | 134 verified rows · 5 providers · 42 GPU models (LIVE DATA, collected 2026-12-19T23:36:20Z) |

---

## 1. Folder structure

```
ai-pricing-network/
├── README.md
├── config/
│   ├── sponsors.json        # Sponsor slots, affiliate ID placeholders, /go redirects (all active:false)
│   ├── sites.json           # Site titles, descriptions, public URL/base path settings
│   ├── featured.json        # Headline models + models to fetch provider endpoints for
│   └── free_tier_policy.json# OpenRouter free-variant rate limits (curated from official docs)
├── scripts/
│   ├── fetch_openrouter.py  # Live fetch → normalized data → free tiers → diff log → endpoints → build
│   ├── fetch_gpu_rates.py   # Live fetch of verified GPU cloud rates → data/gpu_rates.json → build
│   ├── build_sites.py       # Renders sites/, data.json, llms.txt, index.md, go pages, api/network.json
│   └── sponsor_inject.py    # Context matching, HTML slot rendering, JSON sponsor blocks, /go pages
├── data/                    # Global datasets (generated)
│   ├── models.json          # Normalized catalog: USD per 1M tokens, context, variants, overrides
│   ├── free_tiers.json      # Free entries + rate-limit policy
│   ├── gpu_rates.json       # Verified GPU cloud hourly rates (source_url + collected_at per row)
│   ├── diff_log.json        # Baseline snapshot + price/added/removed/context diffs per run
│   ├── endpoints.json       # Real per-provider endpoint data for featured models
│   ├── snapshots/latest.json# Normalized state used for the next diff
│   └── raw/openrouter_models.json  # Last raw /api/v1/models response (audit trail)
├── sites/                   # Static sites (each self-contained: inline CSS/JS)
│   ├── llm-pricing/         # index.html · data.json · llms.txt · index.md · go/… · _redirects
│   ├── free-tiers/          # index.html · data.json · llms.txt · index.md · go/… · _redirects
│   └── gpu-rates/           # index.html · data.json · llms.txt · index.md · go/… · _redirects
├── api/
│   ├── schema.json          # Unified JSON API schema (JSON Schema 2020-12)
│   └── network.json         # Network index: site links, stats, API/MCP pointers, sponsor policy
├── mcp/
│   ├── server.py            # Public MCP server (stdio JSON-RPC 2.0, stdlib only)
│   ├── tools.json           # get_model_price · list_free_tiers · compare_providers tool schemas
│   └── example_responses.json # Real response examples + illustrative active-sponsor example
├── tests/
│   └── test_mvp.py          # stdlib unittest suite (36 checks: data, diff, sponsors, sites, GPU collector, MCP)
└── screenshots/             # Rendered verification screenshots (headless Chromium, 1366×900)
```

### The three niche sites (interlinked)

| # | Site | Role | Machine files |
| - | --- | --- | --- |
| 1 | `sites/llm-pricing/` | **LLM Token Pricing Index & Change Log** — 451 canonical model entries, headline table, searchable/filterable/sortable full catalog, baseline diff log | `data.json`, `llms.txt`, `index.md` |
| 2 | `sites/free-tiers/` | **AI Free Tiers & Limits Index** — 13 free models, context/max-output limits, modalities, OpenRouter free-variant rate-limit table | `data.json`, `llms.txt`, `index.md` |
| 3 | `sites/gpu-rates/` | **GPU Cloud & Inference Rate Comparison** — 134 verified GPU cloud hourly rates from Vast.ai, RunPod, Lambda, DigitalOcean and CoreWeave; searchable/filterable/sortable table with source URL and collection time per row | `data.json`, `llms.txt`, `index.md` |

Each site contains top navigation links to the other two, a "Network sites" card section, network links inside its `data.json`, and cross-links inside `llms.txt` / `index.md`.

---

## 2. Data source and definitions

- **Source (live):** `GET https://openrouter.ai/api/v1/models` → `data/raw/openrouter_models.json` → `data/models.json`.
- **Source (per-provider endpoints):** `GET https://openrouter.ai/api/v1/models/{model_id}/endpoints` for the 10 models in `config/featured.json` → `data/endpoints.json`.
- **Rate limits (docs):** `https://openrouter.ai/docs/api_reference/limits` (verified 2026-12-19) → `config/free_tier_policy.json` → `data/free_tiers.json`.
- **Conversion:** OpenRouter prices are USD per token; the pipeline multiplies by 1,000,000 and rounds to 6 decimals. `pricing.raw_per_token` keeps the original API strings so every number can be verified.
- **`is_free`:** model ID ends with `:free`, **or** input and output are $0 with no per-request fee (this catches `openrouter/free`, the Free Models Router). Per-request media models like Lyria (`prompt=0`, `completion=0`, `request=$0.04–$0.10`) are flagged `is_zero_priced=true, is_free=false` and excluded from the free-tiers list.
- **Variable pricing sentinel:** OpenRouter returns `-1` for route-dependent models (OpenRouter auto routers, Pareto, Switchyard, etc.). Those are **not** prices: per-1M fields are `null`, `raw_per_token` keeps `"-1"`, `is_variable_priced=true`, and the site shows a "Variable" badge.
- **Variants:** `:batch` (batch), `:tee` (TEE), `:free` (free). Aliases start with `~` (e.g. `~openai/gpt-astra-latest`) and are flagged `is_alias=true` with `alias_of`. Stats and diffs count canonical models; all 479 entries remain in `data/models.json`.
- **Conditional prices:** `pricing.overrides` lists thresholds from the API such as `min_prompt_tokens` (long-context pricing) or UTC day/time schedules.
- **Provider:** slug from the model ID prefix plus display name derived from the API `name` field (e.g. `openai` → OpenAI, `anthropic` → Anthropic, `google` → Google, `deepseek` → DeepSeek, `x-ai` → SpaceXSI per API model names).
- **Free-variant limits (official docs):** 20 requests/min; 50 requests/day with <10 credits purchased; 1,000 requests/day with ≥10 credits (higher daily ceiling starts at 9 credits per docs). Applies to `:free` IDs; the Models API itself does not expose per-model rate limits.

Headline sample (USD per 1M tokens, as fetched):

| Model ID | Provider | Input | Output | Cached in | Context |
| --- | --- | ---: | ---: | ---: | ---: |
| `openai/gpt-6.3-astra` | OpenAI | $8.00 | $40.00 | $0.40 | 1,050,000 (long ctx >272K: $16 / $60) |
| `openai/gpt-6.2-sol` | OpenAI | $2.00 | $10.00 | $0.10 | 1,050,000 (long ctx >272K: $4 / $15) |
| `openai/gpt-6-luna` | OpenAI | $0.10 | $0.50 | $0.01 | 1,050,000 |
| `anthropic/claude-fable-5.2` | Anthropic | $8.00 | $40.00 | $0.20 | 1,000,000 |
| `anthropic/claude-sonnet-5.5` | Anthropic | $2.00 | $10.00 | $0.10 | 1,000,000 |
| `anthropic/claude-haiku-5.5` | Anthropic | $0.10 | $0.50 | $0.01 | 1,000,000 (>100K: $0.50 / $2.50) |
| `google/gemini-4-neon` | Google | $3.00 | $15.00 | $0.15 | 1,048,576 |
| `google/gemini-3.8-flash` | Google | $0.825 | $4.125 | $0.0825 | 1,048,576 |
| `google/gemini-3.5-flash-lite` | Google | $0.30 | $2.50 | $0.03 | 1,048,576 |
| `deepseek/deepseek-v4.1-flash` | DeepSeek | $0.05 | $0.48 | $0.018 | 1,048,576 |
| `deepseek/deepseek-v4-pro` | DeepSeek | $0.881228 | $1.5082 | $0.20 | 1,048,576 |
| `x-ai/grok-4.7` | SpaceXSI | $2.00 | $6.00 | $0.50 | 500,000 |
| `qwen/qwen3-coder` | Qwen | $0.30 | $1.00 | $0.10 | 262,144 |
| `z-ai/glm-5.3` | Z.ai | $0.0697 | $1.40 | $0.0689 | 1,048,576 |
| `mistralai/mistral-5-flash` | Mistral | $0.084 | $0.24 | $0.01 | 1,048,576 |
| `moonshotai/kimi-k3.1-pro` | MoonshotAI | $0.207 | $8.10 | $0.155 | 1,048,576 |

---

## 3. Local build / refresh

Requirements: Python 3.10+ (tested on 3.12), no third-party Python packages for the pipeline or MCP server.

```bash
cd /workspace/projects/ai-pricing-network

# Full live refresh: fetch /models + featured /endpoints, write data/*, rebuild sites/ and api/
python3 scripts/fetch_openrouter.py

# Rebuild sites and api/network.json only (from existing data/*.json)
python3 scripts/build_sites.py

# Offline rebuild from the saved raw API response (no network)
python3 scripts/fetch_openrouter.py --raw-file data/raw/openrouter_models.json --skip-endpoints

# Options: --skip-endpoints, --no-build, --timeout 30
```

What `fetch_openrouter.py` does on each run:

1. `GET /api/v1/models` (4 retries with backoff). On failure it exits non-zero and leaves existing data files untouched.
2. Normalizes prices/context/modalities/variants/overrides → `data/models.json`.
3. Extracts free entries + docs policy → `data/free_tiers.json`.
4. Fetches per-provider endpoints for `config/featured.json → endpoint_models` (polite 1.2 s spacing) → `data/endpoints.json`.
5. Compares canonical state with `data/snapshots/latest.json`, appends an `initial_snapshot` / `price_diff` / `no_change` entry to `data/diff_log.json`, writes the new snapshot.
6. Runs `build_sites.build_all()` → all `sites/**` files, `/go` redirect pages, `api/network.json`.

### Preview locally

`config/sites.json` points at the live GitHub Pages base (`https://champzzang77.github.io/ai-pricing-network`), so generated absolute cross-site links go to the deployed site. Relative files (`data.json`, `llms.txt`, `go/…`, and the root hub's links to `sites/…`, `api/…`, `mcp/…`) still resolve when the project root is served locally:

```bash
cd /workspace/projects/ai-pricing-network
python3 -m http.server 8000
# open http://localhost:8000/index.html
#      http://localhost:8000/sites/llm-pricing/index.html
#      http://localhost:8000/sites/free-tiers/index.html
#      http://localhost:8000/sites/gpu-rates/index.html
```

To preview with relative-only cross-site links, temporarily clear `site_base_url`/`public_url` in `config/sites.json` and rebuild with `python3 scripts/build_sites.py` (then restore before deploying).

Search, provider filter, variant filter and column sorting on the LLM catalog are vanilla inline JS. All three pages were rendered in headless Chromium with **zero console errors** and verified filter counts (451 rows total; search "claude fable" → 6; variant batch → 91; provider deepseek → 21).

### Tests

```bash
python3 tests/test_mvp.py      # 30 tests: data integrity, diff logic, sponsor gating, site build, hub/deploy config, MCP tools
```

---

## 4. Sponsor slots and `/go/{provider}` redirects

`config/sponsors.json` defines:

- **9 contextual slots** with `site`, `placement` (`top`, `inline`, `mcp:get_model_price`, `mcp:list_free_tiers`, `mcp:compare_providers`), a `context` rule (`providers` or `tags`), copy, CTA, `affiliate_id`, `target_url`, and `active`.
- **5 redirect slugs** (`openrouter`, `together`, `fireworks`, `lambda`, `modal`) under `redirects`.

**Every slot and redirect ships with `active: false` and `REPLACE_WITH_<PROVIDER>_AFFILIATE_ID` placeholders.**

Injection behavior (`scripts/sponsor_inject.py`, used by both the site builder and the MCP server):

- **HTML pages**: active + context-matched slots render as an `<aside class="sponsor-card" data-slot-id="…">` with a visible "Sponsored" label, `rel="sponsored nofollow noopener"`, and a first-party link `go/{provider}/`. Inactive slots render **nothing** to visitors — only an HTML comment marks the injection point, e.g. `<!-- sponsor-slot: llm-pricing-top (configured, inactive placeholder - not rendered) -->`.
- **JSON data (`sites/*/data.json`)**: `sponsors.active_slots` is `[]`; `sponsors.configured_slots` lists every configured slot with `active: false`, `affiliate_id_status: "placeholder"` for transparency.
- **MCP responses**: `sponsors = {disclosure, slots: []}`. Active slots would appear as `{slot_id, provider, sponsor_name, headline, body, cta, url: "/go/{provider}", active: true, affiliate_id_status, rel}`.
- **`/go/{provider}` pages**: `sites/<site>/go/<provider>/index.html` exists for every slug. Inactive ones show a "SPONSOR LINK INACTIVE (PLACEHOLDER)" page with `noindex,nofollow` and **no redirect**. Each site also has `go/redirects.json` (state) and `_redirects` (Cloudflare Pages / Netlify syntax; only active rules are uncommented).
- **`mcp/example_responses.json`** includes `2_get_model_price_with_active_placeholder_sponsor_EXAMPLE`, clearly labeled illustrative only, to show the response shape when a slot is enabled.

To activate a slot:

1. Replace `REPLACE_WITH_…` in `affiliate_id` and the `?ref=` value of `target_url` (top-level slot) and/or the `redirects.<provider>` entry.
2. Set `"active": true` on the slot and/or redirect.
3. Rebuild: `python3 scripts/build_sites.py`. The inline slot, MCP block, redirect page, and `_redirects` rule enable together.

Disclosure: *"Sponsored placements are clearly labeled 'Sponsored' and use rel='sponsored nofollow noopener'. Outbound clicks go through first-party /go/{provider} redirect pages. No sponsor can influence prices, rankings, or diff results."*

---

## 5. Machine-readable layer: `data.json`, `llms.txt`, `api/`, MCP

### Per-site files

- `index.html` — human page (responsive, inline CSS, table tools).
- `data.json` — full structured dataset for that site (models or free tiers or GPU schema, stats, source metadata, diff log excerpt, network links, sponsor state, file links).
- `llms.txt` — llmstxt.org-style concise guide with key facts, machine file links, headline tables.
- `index.md` — Markdown mirror of the page.

### Global API schema (`api/schema.json`)

JSON Schema Draft 2020-12 with `$defs` for: `ModelPrice`, `PricingPerMillion`, `PriceOverride`, `FreeTierEntry`, `FreeTierPolicy`, `GpuRateRecord`, `SponsorSlot`, `SponsorBlock`, `SponsorSummary`, `DiffEntry`, `DiffLogFile`, `ModelsFile`, `FreeTiersFile`, `LlmPricingSiteData`, `FreeTiersSiteData`, `GpuRatesSiteData`, `EndpointsFile`, `NetworkIndex`, `ErrorResponse`, `McpToolResult`. `api/network.json` is the unified index (site URLs, stats, data/MCP pointers, sponsor policy).

### MCP server (`mcp/server.py`)

Stdio MCP server, newline-delimited JSON-RPC 2.0, stdlib only. Works with the standard `initialize` → `tools/list` → `tools/call` handshake (protocol `2025-06-18`, also accepts `2025-03-26` / `2024-11-05`). Each `tools/call` returns `content` (JSON text), `structuredContent`, and `isError`.

| Tool | Arguments | Returns |
| --- | --- | --- |
| `get_model_price` | `model` (exact ID or search phrase), `include_variants?` | Per-1M input/output/cache prices, raw per-token values, overrides, context/max output, modality, flags, OpenRouter URL; cached endpoint summary if available; `matches` for fuzzy searches; `sponsors` block. |
| `list_free_tiers` | `provider?`, `min_context?`, `include_aliases?`, `limit?` | Free models sorted by context, rate-limit policy (20 RPM; 50/1,000 RPD), notes, source, `sponsors` block. |
| `compare_providers` | `model`, `sort_by?` (`input_price`\|`output_price`\|`uptime_30m`) | Every serving provider endpoint for the model with per-1M prices, service tier, quantization, uptime, latency/throughput, summary (min/max/median, cheapest), notes, `sponsors` block. Uses `data/endpoints.json` cache; falls back to a live OpenRouter `/endpoints` lookup for uncached models; explicit error + hint when unavailable. |

```bash
# Tool schemas
cat mcp/tools.json

# One-shot call (prints the structured payload)
python3 mcp/server.py --call get_model_price '{"model":"openai/gpt-6.3-astra"}'
python3 mcp/server.py --call list_free_tiers '{"limit":3}'
python3 mcp/server.py --call compare_providers '{"model":"deepseek/deepseek-v4.1-flash"}'

# Run as an MCP stdio server
python3 mcp/server.py

# Example stdio session
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"demo","version":"1.0"}}}' \
  '{"jsonrpc":"2.0","method":"notifications/initialized"}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_model_price","arguments":{"model":"claude sonnet"}}}' \
  | python3 mcp/server.py
```

`data/endpoints.json` currently caches 10 featured models (real endpoint data, e.g. `deepseek/deepseek-v4.1-flash`: 31 endpoints across 19 providers, input $0.02–$0.58, median $0.21; `z-ai/glm-5.3`: 53 endpoints across 33 providers; `openai/gpt-6.3-astra`: 5 endpoints; `google/gemini-4-neon`: 5 endpoints).

---

## 6. GPU rates site — live verified data

`sites/gpu-rates/` is built from `data/gpu_rates.json`, produced by `scripts/fetch_gpu_rates.py` (public, unauthenticated sources only):

- **Vast.ai** — public marketplace search API (`POST https://console.vast.ai/api/v0/bundles`): lowest and median $/GPU-hour over the returned on-demand offers (`dph_total ÷ num_gpus`, n = offers sampled).
- **RunPod** — public GraphQL `gpuTypes.lowestPrice` (Secure Cloud / Community Cloud, 1 GPU) + official `https://www.runpod.io/pricing` JSON-LD list price where GraphQL has no live availability.
- **Lambda** — official `https://lambda.ai/pricing` self-serve tables (8x/4x/2x/1x plans, PRICE/GPU/HR, excl. tax).
- **DigitalOcean** — official `https://www.digitalocean.com/pricing/gpu-droplets` (on-demand, 12-month reserved, spot).
- **CoreWeave** — official `https://www.coreweave.com/pricing` (on-demand & spot instance $/hour ÷ GPUs per instance).

Every row has `provider`, `provider_slug`, `gpu_model`, `gpu_family`, `vram_gb`, `region`, `billing`, `price_type`, `plan`, `price_per_gpu_hour_usd`, optional `price_per_hour_usd` + `gpus_per_instance`, `offers_sampled` (Vast.ai), `source_url`, `source_note`, `fetched_at`, `collected_at` and `status: "verified"`. Sources that fail are recorded in `unavailable` with a reason and their rows are omitted; if no source yields rates, the collector exits non-zero and leaves the previous file untouched. `scripts/fetch_openrouter.py` never overwrites `data/gpu_rates.json`, and `scripts/build_pages_bundle.py` refuses to bundle a placeholder/empty GPU dataset.

---

## 7. Verification artefacts (screenshots)

Rendered with headless Chromium (Playwright, 1366×900) against the generated files; console errors: 0 on all three sites.

- `screenshots/llm-pricing-top.png` — hero, stats, headline models table
- `screenshots/llm-pricing-catalog.png` — full catalog with active search filter
- `screenshots/llm-pricing-changelog.png` — baseline change log section
- `screenshots/llm-pricing-network-section.png` — inter-site network cards
- `screenshots/llm-pricing-agents.png` — "For AI agents" links block
- `screenshots/llm-pricing-full.png` — full-page capture (large, 4.2 MB)
- `screenshots/free-tiers-top.png`, `free-tiers-models.png`, `free-tiers-full.png`
- `screenshots/gpu-rates-top.png`, `gpu-rates-real-token-prices.png`, `gpu-rates-full.png` (Phase 1 placeholder captures, kept for history)

---

## 8. Deployment & next steps (Phase 2+)

### Live deployment (GitHub Pages) — active

- Repo: `https://github.com/champzzang77/ai-pricing-network` (public), Pages built with GitHub Actions (`build_type: workflow`).
- Live hub: `https://champzzang77.github.io/ai-pricing-network/` (root `index.html` + root `llms.txt`)
- Sites: `/sites/llm-pricing/` · `/sites/free-tiers/` · `/sites/gpu-rates/` (each also has `data.json`, `llms.txt`, `index.md`)
- `config/sites.json` sets `site_base_url`, `root_url`, and each site's `public_url` to this base; rebuild with `python3 scripts/build_sites.py`.
- `.github/workflows/update-and-deploy.yml` runs on `cron: '0 */6 * * *'` (UTC), `workflow_dispatch`, and `push` to `main`:
  - `update` job: Python 3.11 → `scripts/fetch_openrouter.py` → tests → commit/push `data/`, `sites/`, `api/`, root hub as `github-actions[bot]`. If the OpenRouter fetch fails, existing data/sites are kept and the job reports the failure without committing.
  - `deploy` job: checks out latest `main`, runs `scripts/build_pages_bundle.py` to assemble `_site/` (root hub, `llms.txt`, `sites/`, `api/`, `data/`, `mcp/`, `.nojekyll`), then `actions/upload-pages-artifact` + `actions/deploy-pages`.
- GitHub Pages ignores `_redirects` — on Pages the generated `go/<provider>/index.html` pages (meta refresh + JS) handle sponsor redirects.

### Alternative hosts / Phase 2

1. **Cloudflare Pages** (supports `_redirects` and `_headers`): build command `python3 scripts/build_sites.py`, publish `_site/`, wire custom domains. `_redirects` files contain commented `/go/{provider}` placeholders; activating a sponsor uncomments the rule automatically.
2. **Custom domains**: set `site_base_url`, `root_url`, each `public_url`, and `$id` in `api/schema.json` to the new base, then rebuild.
3. Optional: add per-site `robots.txt` + `sitemap.xml` when domains are final.

### Automated diff log

- `data/diff_log.json` records `initial_snapshot`, `price_diff` (per-field old/new values, added/removed models, context/free-flag changes) and `no_change` entries; `data/snapshots/latest.json` is the comparison baseline. Each 6-hour run appends an entry.
- Alerting idea: parse the newest `price_diff` entry and post changed rows to Slack/email.
- Keep `data/raw/openrouter_models.json` in the commit for audit; add an alarm if `entries_total` drops unexpectedly or HTTP != 200.

### Affiliate link connection

1. Sign up for each provider's partner program (OpenRouter, Together AI, Fireworks, Lambda, Modal—or add your own to `config/sponsors.json`).
2. Put the real tracking IDs in `slot.affiliate_id` / `slot.target_url` and in `redirects.<provider>`; set `active: true`.
3. Rebuild; verify `/go/{provider}/` redirects (302 from `_redirects` on Cloudflare/Netlify, meta refresh elsewhere), `rel="sponsored nofollow noopener"` is present, and the visible "Sponsored" label appears only where intended.
4. Keep the disclosure untouched and never let sponsor placement affect ordering, prices, or diff output.

### Phase 2 data expansion

- GPU cloud rates collector: official public pricing pages/APIs per provider → rows with `source_url`, `fetched_at`, `status: "verified"`; reuse the diff-log pipeline for rate changes; add region/billing columns to the table.
- Direct-from-lab free tiers (outside OpenRouter) and per-provider rate limits where officially published.
- Additional endpoint cache refreshes / on-demand MCP `compare_providers` (already supports live fallback).
- Unified API hosting: serve `api/network.json` + per-site `data.json` under one versioned base URL; publish schedule for diffs; add CORS headers if browser agents fetch directly.

---

## 9. Honesty notes / known limits

- All LLM price values are traceable to the API response saved at `data/raw/openrouter_models.json`; conversions are computed, not typed.
- Provider display names are derived from the API's own `name` field (e.g. xAI models appear as `SpaceXSI` in the live API response).
- Free-tier rate limits are a *platform policy* from OpenRouter's official docs, not from the Models API; `verified_at` is recorded in `data/free_tiers.json`.
- `data/models.json` description strings are truncated to ~360 characters for compact payloads; the raw response holds full text.
- GPU cloud rates are verified live data from public provider APIs/pricing pages (Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave): each row carries `source_url`, `fetched_at`/`collected_at` and `status: "verified"`. Vast.ai rows are marketplace lowest/median offers, not list prices.
