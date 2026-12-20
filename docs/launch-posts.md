# Launch post drafts — AI Pricing Network

> **DRAFTS ONLY. NOTHING HAS BEEN POSTED.** These are English drafts to review, edit, and publish yourself. No submission has been made to Hacker News, Reddit, or Dev.to.

## Figures used in these drafts (verified against the committed data snapshot)

Re-check `data/` and the live site before posting — the GitHub Actions pipeline refreshes the data every 6 hours and the numbers can move.

| Figure | Value | Source |
| --- | ---: | --- |
| LLM data fetch | 2026-12-19T19:22:20Z | `data/models.json` → `generated_at` |
| Canonical LLM models | 451 (479 API entries incl. 28 aliases) | `data/models.json` → `stats` |
| Providers (LLM) | 58 | `data/models.json` → `stats.providers` |
| Free models | 13 canonical free models ($0 in/out); 15 free entries incl. 2 aliases; 8 providers | `data/free_tiers.json` → `stats` |
| Free-variant rate limits | 20 req/min; 50 req/day with <10 credits purchased; 1,000 req/day with ≥10 credits | `data/free_tiers.json` → `rate_limit_policy` (OpenRouter Limits docs, verified 2026-12-19) |
| GPU cloud rates | 134 verified rows | `data/gpu_rates.json` → `rates` |
| GPU providers | 5 — Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave | `data/gpu_rates.json` → `providers` |
| GPU models covered | 42 | `data/gpu_rates.json` → `status.gpus_covered` |
| GPU collection time | 2026-12-19T23:36:20Z | `data/gpu_rates.json` → `generated_at` |
| Refresh cadence | every 6 hours (`cron: '0 */6 * * *'` UTC) | `.github/workflows/update-and-deploy.yml` |
| MCP server | public stdio MCP server, stdlib-only Python, JSON-RPC 2.0; tools: `get_model_price`, `list_free_tiers`, `compare_providers` | `mcp/server.py`, `mcp/tools.json` |

**Live URLs**

- Hub: https://champzzang77.github.io/ai-pricing-network/
- LLM Token Pricing Index & Change Log: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/
- AI Free Tiers & Limits Index: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/
- GPU Cloud & Inference Rate Comparison: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/
- Repository: https://github.com/champzzang77/ai-pricing-network
- Root `llms.txt`: https://champzzang77.github.io/ai-pricing-network/llms.txt
- Network index JSON: https://champzzang77.github.io/ai-pricing-network/api/network.json
- JSON Schema: https://champzzang77.github.io/ai-pricing-network/api/schema.json
- MCP server: https://champzzang77.github.io/ai-pricing-network/mcp/server.py

## Affiliate disclosure (FTC + community rules)

The site includes **clearly labeled** affiliate/sponsor placements for three providers: Railway (`u9sSx4`), Novita AI (`zji5mmm`), and RunPod (`xjm69t9q`). Each rendered placement carries a visible "Sponsored · Affiliate link" label, an "Affiliate link — we may earn a commission if you sign up through this link, at no extra cost to you" note, and `rel="sponsored nofollow noopener"`; outbound clicks go through first-party `/go/{provider}/` pages. Sponsors never influence prices, rankings, or diff results — the datasets are generated from public APIs and official pricing pages only.

Use this disclosure block (or your own equivalent) **at the top of each post**, before any link to the site:

> **Disclosure:** I built this site and it includes clearly labeled affiliate links (Railway, Novita AI, RunPod) — I may earn a commission if you sign up through them, at no extra cost to you. Sponsorship does not change any prices or rankings, and the underlying data is published openly in the repo.

On Hacker News and Reddit, link to the hub/repo (not directly to `/go/...` affiliate URLs), and follow each community's self-promotion rules.

---

## 1. Show HN

**Target:** Hacker News (Show HN).
**Title (≤80 chars):** `Show HN: Open AI pricing data for LLMs, free tiers, and GPU clouds`

**URL:** https://champzzang77.github.io/ai-pricing-network/

**First comment (body):**

```
I built AI Pricing Network — a small static data project that tracks AI pricing from public sources, refreshed every 6 hours by GitHub Actions. It is three interlinked sites plus machine-readable files, and the raw data is in the repo.

Current snapshot (2026-12-19 UTC):
- 451 canonical LLM models (479 API entries including 28 aliases) from 58 providers, with input/output/cached input prices in USD per 1M tokens, context windows, batch/TEE/free variants, and a price-change log. Source: OpenRouter's public Models API — every price is converted directly from the API response; nothing is estimated.
- 13 canonical free models ($0 input and output per token) with context windows, max output tokens, modalities, and OpenRouter's published free-variant rate limits (20 requests/min; 50 or 1,000 requests/day depending on credits purchased).
- 134 verified GPU cloud rates across 5 providers (Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave) and 42 GPU models, each row carrying its source URL and collection timestamp. Vast.ai rows are marketplace lowest/median offers, not list prices.

What might be interesting to the HN crowd:
- Everything a human sees is also published as JSON and CSV per site, llms.txt files, a JSON Schema (api/schema.json), and a stdlib-only stdio MCP server with three tools: get_model_price, list_free_tiers, compare_providers.
- robots.txt and sitemap.xml are generated at build time, and each data site ships schema.org Dataset JSON-LD.
- No accounts, no cookies, no analytics scripts enabled (there is a config slot for Cloudflare Web Analytics / GoatCounter, currently off).

Links:
- Hub: https://champzzang77.github.io/ai-pricing-network/
- Repo: https://github.com/champzzang77/ai-pricing-network
- llms.txt: https://champzzang77.github.io/ai-pricing-network/llms.txt

Disclosure: I built this and the site includes clearly labeled affiliate links (Railway, Novita AI, RunPod); I may earn a commission if you sign up through them, at no extra cost to you. Sponsors don't affect prices or rankings.

Limitations worth knowing: LLM prices are the OpenRouter Models API list prices (not direct contracts from every lab); provider display names come from the API response; GPU rates are a point-in-time snapshot (collected 2026-12-19T23:36:20Z) and Vast.ai rows are live marketplace offers that move continuously. If a GPU source fails, its rows are omitted rather than guessed.

Feedback welcome — especially on the data definitions and the MCP server.
```

---

## 2. Reddit — r/LocalLLaMA

**Why this sub:** the core audience for LLM token pricing, free model tiers, and open-weight model coverage.
**Pre-post check:** read the subreddit's current self-promotion / resource-sharing rules and choose the right flair before posting. Post as text (not a link post) if the rules require it, and do not post affiliate URLs.

**Title:** `I built an auto-updated index of LLM token prices, free models, and GPU cloud rates (open JSON/CSV + MCP server)`

**Body:**

```
Hi r/LocalLLaMA,

I've been tracking LLM pricing and got tired of checking provider pages one by one, so I built AI Pricing Network: three small static sites plus open data files, refreshed every 6 hours by GitHub Actions from public sources.

What's in it right now (snapshot from 2026-12-19 UTC):
- LLM Token Pricing Index — 451 canonical models (479 API entries including 28 aliases) from 58 providers, with input/output/cached input prices in USD per 1M tokens, context windows, standard/batch/TEE/free variants, conditional price overrides, and a price-change log. Source: OpenRouter's public Models API.
- Free Tiers & Limits Index — 13 canonical free models ($0 input and output per token) with context windows, max output, modalities, and OpenRouter's published :free rate limits (20 req/min; 50/day under 10 credits purchased, 1,000/day at 10+ credits).
- GPU Cloud Rate Comparison — 134 verified rates from 5 providers (Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave) across 42 GPU models; every row has its source URL and collection timestamp. Vast.ai rows are marketplace lowest/median offers, not list prices.

For agents/tooling: every page also has data.json + data.csv, an llms.txt guide, a JSON Schema, and a stdlib-only stdio MCP server with get_model_price, list_free_tiers, and compare_providers.

Links:
- Hub: https://champzzang77.github.io/ai-pricing-network/
- LLM pricing: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/
- Free tiers: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/
- GPU rates: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/
- GitHub: https://github.com/champzzang77/ai-pricing-network

Disclosure: I built this site and it includes clearly labeled affiliate links (Railway, Novita AI, RunPod) — I may earn a commission if you sign up through them, at no extra cost to you. Sponsors don't affect prices or rankings, and the data is open in the repo.

Caveats: LLM prices are OpenRouter list prices, not direct lab contracts; GPU rates are a snapshot (collected 2026-12-19T23:36:20Z) and marketplace offers fluctuate; per-request media models like Lyria show $0 token prices but are marked not-free and excluded from the free list.

Happy to hear what's missing — direct-from-lab free tiers and more GPU sources are on the Phase 2 list.
```

---

## 3. Reddit — r/selfhosted

**Why this sub:** the project is a static site + build pipeline + stdlib-only MCP server that anyone can clone and self-host; no accounts, no cookies, no analytics scripts.
**Pre-post check:** confirm the subreddit's rules on self-promotion and affiliate links; keep the post text-first and disclose affiliation up front.

**Title:** `AI Pricing Network: static pricing pages + JSON/CSV/llms.txt + a stdio MCP server (no accounts, analytics off)`

**Body:**

```
Hi r/selfhosted,

I built AI Pricing Network as a static, self-hostable data project: a Python pipeline pulls public pricing data, renders three interlinked static sites, and publishes structured files for machines.

What it publishes (snapshot 2026-12-19 UTC):
- 451 canonical LLM models from 58 providers — USD per 1M token prices, context windows, variants, price-change log (source: OpenRouter public Models API).
- 13 canonical free models ($0 in/out) plus OpenRouter's published free-variant rate limits.
- 134 verified GPU cloud rates from 5 providers (Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave) across 42 GPU models, each row with source_url + fetched_at.
- Per-site data.json and data.csv, llms.txt guides, api/network.json, api/schema.json, and a stdlib-only Python stdio MCP server (JSON-RPC 2.0; tools: get_model_price, list_free_tiers, compare_providers).

Self-hosting / privacy notes:
- The whole site is static files (GitHub Pages in the live deployment). To rebuild locally: python3 scripts/build_sites.py after data/*.json exist.
- No accounts, no cookies, no third-party scripts. config/analytics.json has a Cloudflare Web Analytics / GoatCounter slot, but it is disabled (enabled: false) so zero external analytics requests are made.
- robots.txt and sitemap.xml are generated on every build.

Links:
- Hub: https://champzzang77.github.io/ai-pricing-network/
- Repo: https://github.com/champzzang77/ai-pricing-network
- GPU rates: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/

Disclosure: I built this site and it includes clearly labeled affiliate links (Railway, Novita AI, RunPod) — I may earn a commission if you sign up through them, at no extra cost to you. Sponsors don't affect prices or rankings; the datasets are open in the repo.

Limitations: GPU rates are a point-in-time snapshot (collected 2026-12-19T23:36:20Z) and Vast.ai rows are marketplace offers; LLM prices come from OpenRouter's Models API. Feedback welcome.
```

---

## 4. Dev.to

**Target:** Dev.to article (publish from your own account; set `published: false` if you want to review in the editor first).
**Suggested tags:** `ai`, `llm`, `opensource`, `mcp`
**Suggested cover image:** none required.

**Title:** `An open, machine-readable AI pricing layer: JSON, CSV, llms.txt, and a stdio MCP server`

**Body:**

```markdown
---
title: "An open, machine-readable AI pricing layer: JSON, CSV, llms.txt, and a stdio MCP server"
published: false
description: "How AI Pricing Network turns public LLM and GPU pricing sources into static sites, JSON/CSV datasets, llms.txt, and an MCP server — and why the analytics slot ships off."
tags: ai, llm, opensource, mcp
---

AI pricing changes constantly, and most of it is published as human-facing tables. I built **AI Pricing Network** to publish the same information for both humans and AI agents: three static sites, structured JSON/CSV, `llms.txt` guides, a JSON Schema, and a small stdio MCP server.

## What is in the data

At the time of writing (snapshot 2026-12-19 UTC):

- **451 canonical LLM models** (479 API entries including 28 aliases) from **58 providers** — input/output/cached input prices in USD per 1M tokens, context windows, standard/batch/TEE/free variants, conditional price overrides, and a price-change log. Source: [OpenRouter's public Models API](https://openrouter.ai/api/v1/models).
- **13 canonical free models** ($0 input and output per token) with context windows, max output tokens, modalities, and OpenRouter's published `:free` rate limits (20 req/min; 50 req/day under 10 credits purchased, 1,000 req/day at 10+).
- **134 verified GPU cloud rates** across **5 providers** (Vast.ai, RunPod, Lambda, DigitalOcean, CoreWeave) and **42 GPU models**, each row carrying `source_url` and a collection timestamp. Vast.ai rows are marketplace lowest/median offers; no price is estimated.

Live sites:
- Hub: https://champzzang77.github.io/ai-pricing-network/
- LLM pricing: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/
- Free tiers: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/
- GPU rates: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/

## How it is built

The pipeline is stdlib-only Python:

1. `scripts/fetch_openrouter.py` fetches the public Models API, normalizes prices, and appends a diff entry to the price-change log.
2. `scripts/fetch_gpu_rates.py` collects verified rates from public provider APIs and official pricing pages; unavailable sources are listed as unavailable, never filled with guesses.
3. `scripts/build_sites.py` renders the three sites, per-site `data.json` / `data.csv` / `llms.txt` / `index.md`, `/go/{provider}` pages, `api/network.json`, plus root `robots.txt` and `sitemap.xml`.
4. A GitHub Actions workflow runs every 6 hours (`0 */6 * * *` UTC), rebuilds and redeploys to GitHub Pages.

Each data page ships canonical metadata, Open Graph/Twitter tags, and schema.org `Dataset` JSON-LD with JSON and CSV `distribution` URLs; the hub ships `WebSite` + `Organization` JSON-LD.

## For agents: llms.txt, JSON Schema, and MCP

- Per-site `data.json` and `data.csv` (for example https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/data.csv)
- Root guide: https://champzzang77.github.io/ai-pricing-network/llms.txt
- Unified schema: https://champzzang77.github.io/ai-pricing-network/api/schema.json
- MCP server: `mcp/server.py` — a stdlib-only stdio JSON-RPC 2.0 server exposing `get_model_price`, `list_free_tiers`, and `compare_providers`.

```bash
python3 mcp/server.py --call get_model_price '{"model":"openai/gpt-6.3-astra"}'
python3 mcp/server.py --call list_free_tiers '{"limit":3}'
```

## Sponsorship and analytics, in the open

The site has clearly labeled affiliate placements (Railway, Novita AI, RunPod): each rendered card says "Sponsored · Affiliate link" with a commission note, `rel="sponsored nofollow noopener"`, and outbound clicks go through first-party `/go/{provider}/` pages. Sponsors do not affect prices, rankings, or diffs.

Analytics is **off** by design. `config/analytics.json` defines a Cloudflare Web Analytics (`beacon_token`) and GoatCounter (`site_code`) slot, but `enabled` is `false`, so no analytics `<script>` is injected and pages make zero third-party requests. The build only injects a script when analytics is explicitly enabled with a real credential.

## Links and limitations

- Repo: https://github.com/champzzang77/ai-pricing-network
- LLM prices are OpenRouter Models API list prices (not direct lab contracts); provider names come from the API.
- GPU rates are a point-in-time snapshot collected 2026-12-19T23:36:20Z; Vast.ai rows are live marketplace offers that move continuously.
- Per-request media models (for example Lyria) show $0 token prices but are excluded from the free list and marked not-free.

---

*Disclosure: I built this site and it includes clearly labeled affiliate links (Railway, Novita AI, RunPod) — I may earn a commission if you sign up through them, at no extra cost to you. Sponsors do not influence prices or rankings.*
```

---

## Before-posting checklist

- [ ] Re-check the figures above against the live site (data refreshes every 6 hours).
- [ ] Read the target community's current rules (self-promotion, flair, link policy) right before posting.
- [ ] Keep the affiliate disclosure at the top of every post; link to the hub/repo, not to `/go/...` URLs.
- [ ] Post only from your own account and stay around to answer comments.
- [ ] Do not cross-post to several subreddits on the same day without checking each subreddit's rules.
