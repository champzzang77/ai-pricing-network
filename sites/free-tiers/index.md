# AI Free Tiers & Limits Index

> Models available at $0 per token on OpenRouter, with context limits, output limits, modalities, and the platform's free-variant rate limits.

- Source: OpenRouter Models API — https://openrouter.ai/api/v1/models (fetched 2026-12-22T13:22:37Z)
- Rate limits: https://openrouter.ai/docs/api_reference/limits (verified 2026-12-19)
- Free canonical models: 14 · free alias entries: 2 · providers: 9

## Free-model rate limits (OpenRouter, :free variants)

| Credits purchased (all time) | Requests/min | Requests/day |
| --- | ---: | ---: |
| less than 10 | 20 | 50 |
| at least 10 | 20 | 1000 |

## Free models

| Model | ID | Provider | Context | Max output | Open weights | Rate-limit group |
| --- | --- | --- | ---: | ---: | --- | --- |
| Particle AI: Particle-1 (free) | `particle-ai/particle-1:free` | Particle AI | 1.05M | 944K | no | openrouter_free_variant |
| Prime Intellect: INTELLECT-4 (free) | `prime-intellect/intellect-4:free` | Prime Intellect | 1.05M | 131K | yes | openrouter_free_variant |
| Z.ai: GLM 5.3 (free) | `z-ai/glm-5.3:free` | Z.ai | 1.05M | 944K | yes | openrouter_free_variant |
| NVIDIA: Nemotron 3 Ultra (free) | `nvidia/nemotron-3-ultra-550b-a55b:free` | NVIDIA | 1.00M | 66K | yes | openrouter_free_variant |
| NVIDIA: Nemotron 3.5 Lightning (free) | `nvidia/nemotron-3.5-lightning:free` | NVIDIA | 1.00M | 66K | yes | openrouter_free_variant |
| NVIDIA: Nemotron 3.5 Super VL (free) | `nvidia/nemotron-3.5-super-vl:free` | NVIDIA | 1.00M | 131K | yes | openrouter_free_variant |
| ScaleDown: Toolcall (free) | `scaledown/toolcall:free` | ScaleDown | 1.00M | 900K | no | openrouter_free_variant |
| Google: Gemma 4 26B A4B  (free) | `google/gemma-4-26b-a4b-it:free` | Google | 262K | 33K | yes | openrouter_free_variant |
| Google: Gemma 4 31B (free) | `google/gemma-4-31b-it:free` | Google | 262K | 33K | yes | openrouter_free_variant |
| LiquidAI: LFM3-1.7B (free) | `liquid/lfm-3-1.7b:free` | LiquidAI | 262K | 8K | yes | openrouter_free_variant |
| Recursive: Flint 1.1 (free) | `recursive/flint-v1.1:free` | Recursive | 262K | 236K | yes | openrouter_free_variant |
| NVIDIA: Nemotron 3 Nano Omni (free) | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | NVIDIA | 256K | 66K | yes | openrouter_free_variant |
| Free Models Router | `openrouter/free` | OpenRouter | 200K | — | no | openrouter_free_router |
| ScaleDown: Toolcall Fast (free) | `scaledown/toolcall-fast:free` | ScaleDown | 100K | 90K | no | openrouter_free_variant |

## Files

- data.json: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/data.json
- llms.txt: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/llms.txt
- HTML: https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/index.html

## Network

- [LLM Token Pricing Index & Change Log](https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/index.html) — Machine-readable index of LLM API token prices (USD per 1M tokens), context windows, variants, and price-change log. Data is refreshed from the public OpenRouter Models API.
- [GPU Cloud & Inference Rate Comparison](https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/index.html) — Machine-readable index of GPU cloud hourly rates (USD per GPU-hour) from Vast.ai, RunPod, Lambda, DigitalOcean and CoreWeave, with VRAM, billing type, plan, source URL and collection time. No prices are estimated.

## Sponsor disclosure

Sponsored placements are clearly labeled "Sponsored · Affiliate link" and use rel="sponsored nofollow noopener". Outbound clicks go through first-party /go/{provider} redirect pages. Affiliate links: we may earn a commission if you sign up through them, at no extra cost to you. No sponsor can influence prices, rankings, or diff results.
