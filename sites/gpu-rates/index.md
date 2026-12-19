# GPU Cloud & Inference Rate Comparison

> Schema and layout for GPU cloud pricing comparison. Phase 1: GPU rates are NOT collected yet — every rate field is a labeled placeholder.

**STATUS: PLACEHOLDER — NO GPU RATES COLLECTED.** Every GPU price field is `null` / `not_collected`. This page shows layout and schema only. Do not treat anything here as a quote.

## Collection status
- GPU rates collected: 0
- GPU providers collected: 0
- Collection status: `not_collected`
- Schema fields defined: 10

## Schema preview (data.json → rates[])
| Field | Type | Required | Status |
| --- | --- | --- | --- |
| `provider` | string | yes | schema_only |
| `gpu_model` | string | yes | schema_only |
| `region` | string | null | no | schema_only |
| `billing` | enum(on_demand, reserved, spot, serverless) | yes | schema_only |
| `price_per_gpu_hour_usd` | number | null | yes | not_collected |
| `price_per_hour_usd` | number | null | no | not_collected |
| `gpus_per_instance` | integer | null | no | not_collected |
| `source_url` | string | null | yes | schema_only |
| `fetched_at` | string | null (ISO 8601 UTC) | yes | not_collected |
| `status` | enum(not_collected, verified) | yes | not_collected |

## Real data available today
- LLM token pricing (live): https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/index.html — 451 canonical models, fetched 2026-12-19T19:22:20Z
- Free tiers: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/index.html

## Files
- data.json: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/data.json
- llms.txt: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/llms.txt
- HTML: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/index.html

## Sponsor disclosure
Sponsored placements are clearly labeled "Sponsored · Affiliate link" and use rel="sponsored nofollow noopener". Outbound clicks go through first-party /go/{provider} redirect pages. Affiliate links: we may earn a commission if you sign up through them, at no extra cost to you. No sponsor can influence prices, rankings, or diff results.
