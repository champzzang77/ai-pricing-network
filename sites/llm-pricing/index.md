# LLM Token Pricing Index & Change Log

> Input, output, and cache token prices per 1M tokens for every model listed on OpenRouter — with a baseline snapshot for future price-change diffs.

- Source: OpenRouter Models API — https://openrouter.ai/api/v1/models
- Fetched: 2026-12-22T01:22:35Z
- Canonical models: 458 (API entries: 488, aliases: 30)
- Providers: 59 · Free entries: 15 · Batch variants: 91
- Unit: USD per 1M tokens

## Headline models

| Model | ID | Provider | Input $/1M | Output $/1M | Cached in $/1M | Context | Label |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| OpenAI: GPT-6.3 Astra | `openai/gpt-6.3-astra` | OpenAI | $8.00 | $40.00 | $0.40 | 1.05M | OpenAI flagship |
| OpenAI: GPT-6.2 Sol | `openai/gpt-6.2-sol` | OpenAI | $2.00 | $10.00 | $0.10 | 1.05M | OpenAI mid-tier |
| OpenAI: GPT-6 Luna | `openai/gpt-6-luna` | OpenAI | $0.10 | $0.50 | $0.01 | 1.05M | OpenAI low-cost |
| Anthropic: Claude Fable 5.2 | `anthropic/claude-fable-5.2` | Anthropic | $8.00 | $40.00 | $0.20 | 1.00M | Anthropic frontier |
| Anthropic: Claude Sonnet 5.5 | `anthropic/claude-sonnet-5.5` | Anthropic | $2.00 | $10.00 | $0.10 | 1.00M | Anthropic balanced |
| Anthropic: Claude Haiku 5.5 | `anthropic/claude-haiku-5.5` | Anthropic | $0.10 | $0.50 | $0.01 | 1.00M | Anthropic small |
| Google: Gemini 4 Neon | `google/gemini-4-neon` | Google | $3.00 | $15.00 | $0.15 | 1.05M | Google flagship |
| Google: Gemini 3.8 Flash | `google/gemini-3.8-flash` | Google | $0.825 | $4.12 | $0.0825 | 1.05M | Google flash |
| Google: Gemini 3.5 Flash Lite | `google/gemini-3.5-flash-lite` | Google | $0.30 | $2.50 | $0.03 | 1.05M | Google lite |
| DeepSeek: DeepSeek V4.1 Flash | `deepseek/deepseek-v4.1-flash` | DeepSeek | $0.13 | $0.59 | $0.002 | 1.05M | DeepSeek value |
| DeepSeek: DeepSeek V4 Pro 0423 | `deepseek/deepseek-v4-pro` | DeepSeek | $0.888188 | $1.51 | $0.20 | 1.05M | DeepSeek pro |
| SpaceXSI: Grok 4.7 | `x-ai/grok-4.7` | SpaceXSI | $2.00 | $6.00 | $0.50 | 500K | xAI |
| Qwen: Qwen3 Coder 480B A35B | `qwen/qwen3-coder` | Qwen | $0.30 | $1.00 | $0.10 | 262K | Qwen open-weight |
| Z.ai: GLM 5.3 | `z-ai/glm-5.3` | Z.ai | $0.0774 | $1.55 | $0.0765 | 1.05M | Z.ai open-weight |
| Mistral: Mistral 5 Flash | `mistralai/mistral-5-flash` | Mistral | $0.084 | $0.24 | $0.01 | 1.05M | Mistral |
| MoonshotAI: Kimi K3.1 Pro | `moonshotai/kimi-k3.1-pro` | MoonshotAI | $0.2298 | $8.99 | $0.17205 | 1.05M | Moonshot |

## Change log

- 2026-12-22T01:22:35Z — price_diff — models compared: 458, price changes: 26
- 2026-12-21T19:22:22Z — price_diff — models compared: 455, price changes: 15
- 2026-12-21T13:22:28Z — price_diff — models compared: 453, price changes: 15
- 2026-12-21T07:22:17Z — price_diff — models compared: 452, price changes: 11
- 2026-12-21T01:22:27Z — price_diff — models compared: 451, price changes: 30

## Files

- data.json: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/data.json
- llms.txt: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/llms.txt
- HTML: https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/index.html

## Network

- [AI Free Tiers & Limits Index](https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/index.html) — Index of AI models that are free to call ($0 input and output per token) with context window, max output tokens, modality, and OpenRouter free-variant rate limits.
- [GPU Cloud & Inference Rate Comparison](https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/index.html) — Machine-readable index of GPU cloud hourly rates (USD per GPU-hour) from Vast.ai, RunPod, Lambda, DigitalOcean and CoreWeave, with VRAM, billing type, plan, source URL and collection time. No prices are estimated.

## Sponsor disclosure

Sponsored placements are clearly labeled "Sponsored · Affiliate link" and use rel="sponsored nofollow noopener". Outbound clicks go through first-party /go/{provider} redirect pages. Affiliate links: we may earn a commission if you sign up through them, at no extra cost to you. No sponsor can influence prices, rankings, or diff results.
