# GPU Cloud & Inference Rate Comparison

> Verified GPU cloud hourly rates (USD per GPU-hour) collected from public provider APIs and official pricing pages — every row carries a source URL and collection timestamp.

**STATUS: LIVE DATA** — collected 2026-12-19T23:36:20Z from 5/5 verified public sources.

## Summary
- Verified rate rows: 134
- GPU cloud providers: 5 (CoreWeave, DigitalOcean, Lambda, RunPod, Vast.ai)
- GPU models covered: 42
- Sources verified: 5 of 5
- Unavailable sources: 0
- Lowest observed $/GPU-hr: $0.13
- Unit: USD per GPU per hour (price_per_gpu_hour_usd); price_per_hour_usd is the full-instance hourly price when instance-billed

## Verified GPU rates (sorted by $/GPU-hr)

| GPU model | VRAM GB | Provider | Billing | Rate type / plan | $/GPU-hr | $/instance-hr | Source | Collected |
| --- | ---: | --- | --- | --- | ---: | ---: | --- | --- |
| NVIDIA GeForce RTX 3070 | 8 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.13 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 3090 | 24 | Vast.ai | On-demand | Lowest offer (n=64) | $0.1563 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX A4000 | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.17 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 3080 Ti | 12 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.18 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX A4500 | 20 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.19 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX 4000 Ada | 20 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.20 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 3090 | 24 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.22 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA V100 SXM2 | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.23 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 3090 | 24 | Vast.ai | On-demand | Median offer (n=64) | $0.2338 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX 2000 Ada | 16 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.24 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX A4000 | 16 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.25 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX A5000 | 24 | RunPod | On-demand | Secure Cloud list price · 1-GPU instance | $0.27 | — | https://www.runpod.io/pricing | 2026-12-19T23:36:20Z |
| NVIDIA RTX 4000 Ada | 20 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.28 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 4090 | 24 | Vast.ai | On-demand | Lowest offer (n=38) | $0.3121 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 4090 | 24 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.34 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 5080 | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.39 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 4090 | 24 | Vast.ai | On-demand | Median offer (n=38) | $0.4311 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 5090 | 32 | Vast.ai | On-demand | Lowest offer (n=64) | $0.4581 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX 5000 Ada | 32 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.49 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 3090 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.50 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | Vast.ai | On-demand | Lowest offer (n=3) | $0.5081 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 4000 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.57 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA A40 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.59 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | Vast.ai | On-demand | Lowest offer (n=17) | $0.6007 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 5090 | 32 | Vast.ai | On-demand | Median offer (n=64) | $0.6212 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA A100 80GB PCIe | 80 | Vast.ai | On-demand | Lowest offer (n=23) | $0.657 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA Quadro RTX 6000 | 24 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $0.69 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 5090 | 32 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L4 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX A6000 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| PRO 6000 MIG 24GB | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 4500 | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.72 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 4500 SE | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.72 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | Vast.ai | On-demand | Median offer (n=17) | $0.7341 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX 6000 Ada | 48 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.74 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX 4000 Ada Generation | 20 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $0.76 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA Tesla V100 | 16 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $0.79 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.79 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.82 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 5000 | 48 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.82 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | Vast.ai | On-demand | Median offer (n=3) | $0.8285 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 4090 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.89 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA A100 80GB SXM4 | 80 | Vast.ai | On-demand | Lowest offer (n=36) | $0.9324 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA A100 80GB PCIe | 80 | Vast.ai | On-demand | Median offer (n=23) | $0.9339 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | CoreWeave | Spot | Spot instance · 8-GPU instance | $0.94 | $7.52 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.09 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX 6000 Ada | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.09 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | CoreWeave | Spot | Spot instance · 8-GPU instance | $1.13 | $9.04 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 80GB SXM4 | 80 | Vast.ai | On-demand | Median offer (n=36) | $1.22 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA A10 | 24 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.29 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 | 80 | CoreWeave | Spot | Spot instance · 8-GPU instance | $1.38 | $11.04 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 SXM | 80 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GeForce RTX 5090 | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| PRO 6000 MIG 48GB | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (Standard Memory) | 96 | CoreWeave | Spot | Spot instance · Standard Memory · 8-GPU instance | $1.55 | $12.40 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $1.57 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA RTX 6000 Ada Generation | 48 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $1.57 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 | 96 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $1.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | Vast.ai | On-demand | Lowest offer (n=7) | $1.73 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (High Memory) | 96 | CoreWeave | Spot | Spot instance · High Memory · 8-GPU instance | $1.75 | $14.00 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| AMD Instinct MI300X | 192 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $1.91 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 SXM | 40 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX A100 | 40 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 PCIe | 80 | Vast.ai | On-demand | Lowest offer (n=10) | $2.00 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA A100 PCIe | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.09 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA A100 SXM | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.19 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| AMD Instinct MI300X | 192 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $2.59 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA GH200 | 96 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $2.59 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 NVL | 94 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $2.59 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA H100 PCIe | 80 | Vast.ai | On-demand | Median offer (n=10) | $2.63 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA L40 | 48 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $2.65 | $21.20 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 | 96 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.69 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA HGX H100 | 80 | CoreWeave | Spot | Spot instance · 8-GPU instance | $2.78 | $22.24 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 WK | 96 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.79 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| AMD Instinct MI325X | 256 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $2.88 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA H100 PCIe | 80 | RunPod | On-demand | Secure Cloud list price · 1-GPU instance | $2.89 | — | https://www.runpod.io/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX H200 | 141 | CoreWeave | Spot | Spot instance · 8-GPU instance | $2.96 | $23.68 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| AMD Instinct MI350X | 256 | DigitalOcean | Spot | Spot · 1-GPU instance | $3.00 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA H100 NVL | 94 | Vast.ai | On-demand | Lowest offer (n=8) | $3.07 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA HGX A100 | 80 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $3.19 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 NVL | 94 | RunPod | On-demand | Secure Cloud list price · 1-GPU instance | $3.19 | — | https://www.runpod.io/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 NVL | 94 | Vast.ai | On-demand | Median offer (n=8) | $3.22 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA HGX H100 | 80 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $3.26 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA L40S | 48 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $3.30 | $26.40 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX H200 | 141 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $3.40 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | Vast.ai | On-demand | Median offer (n=7) | $3.40 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA H200 SXM | 141 | Vast.ai | On-demand | Lowest offer (n=18) | $3.42 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA H100 PCIe | 80 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $3.79 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| AMD Instinct MI325X | 256 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $3.80 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA GH200 | 96 | CoreWeave | Spot | Spot instance · 1-GPU instance | $4.10 | $4.10 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA A100 | 80 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $4.24 | $33.92 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $4.39 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA HGX H100 | 80 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $4.41 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA HGX H200 | 141 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $4.47 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| AMD Instinct MI355X | 256 | DigitalOcean | Spot | Spot · 1-GPU instance | $4.50 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA HGX H100 | 80 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $4.59 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H200 SXM | 141 | Vast.ai | On-demand | Median offer (n=18) | $4.61 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $4.69 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| AMD Instinct MI350X | 294 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $4.76 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $4.79 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $4.89 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (Standard Memory) | 96 | CoreWeave | On-demand | On-demand instance · Standard Memory · 8-GPU instance | $4.90 | $39.20 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B200 | 180 | CoreWeave | Spot | Spot instance · 8-GPU instance | $5.01 | $40.08 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA H200 SXM | 141 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $5.29 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA HGX B300 | 270 | CoreWeave | Spot | Spot instance · 8-GPU instance | $5.40 | $43.20 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (High Memory) | 96 | CoreWeave | On-demand | On-demand instance · High Memory · 8-GPU instance | $5.42 | $43.36 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| MI350X | 294 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $5.49 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA GB200 NVL72 | 186 | CoreWeave | Spot | Spot instance · 4-GPU instance | $5.85 | $23.40 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B300 | 288 | DigitalOcean | Spot | Spot · 1-GPU instance | $6.17 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA GH200 | 96 | CoreWeave | On-demand | On-demand instance · 1-GPU instance | $6.50 | $6.50 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA B200 | 180 | Vast.ai | On-demand | Lowest offer (n=25) | $7.36 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA B200 | 180 | Vast.ai | On-demand | Median offer (n=25) | $7.62 | — | https://console.vast.ai/api/v0/bundles | 2026-12-19T23:36:20Z |
| NVIDIA GB300 NVL72 | 279 | CoreWeave | Spot | Spot instance · 4-GPU instance | $7.69 | $30.76 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B200 | 180 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $7.69 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $7.79 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $7.89 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B300 | 288 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $7.94 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-19T23:36:20Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $7.99 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX H100 | 80 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $8.07 | $64.56 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX H200 | 141 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $8.14 | $65.12 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA B200 | 180 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $8.99 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA B300 | 288 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $9.29 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA B300 PC | 288 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $9.29 | — | https://api.runpod.io/graphql | 2026-12-19T23:36:20Z |
| NVIDIA B300 SXM6 | 288 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $9.50 | — | https://lambda.ai/pricing | 2026-12-19T23:36:20Z |
| NVIDIA GB200 NVL72 | 186 | CoreWeave | On-demand | On-demand instance · 4-GPU instance | $13.77 | $55.08 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B200 | 180 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $14.38 | $115.04 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |
| NVIDIA HGX B300 | 270 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $18.80 | $150.40 | https://www.coreweave.com/pricing | 2026-12-19T23:36:20Z |

## Sources & collection status

| Provider | Status | Records | Source | Method | Collected |
| --- | --- | ---: | --- | --- | --- |
| Vast.ai | verified | 24 | https://console.vast.ai/api/v0/bundles | Public marketplace search API: POST https://console.vast.ai/api/v0/bundles (no auth) — on-demand, verified, rentable offers per GPU model; lowest and median $/GPU-hour (dph_total / num_gpus). | 2026-12-19T23:36:20Z |
| RunPod | verified | 48 | https://www.runpod.io/pricing | Public GraphQL gpuTypes.lowestPrice (gpuCount=1, secureCloud true/false) + official pricing page JSON-LD (Secure Cloud list prices). | 2026-12-19T23:36:20Z |
| Lambda | verified | 23 | https://lambda.ai/pricing | Official pricing page HTML — self-serve on-demand instances, PRICE/GPU/HR for 8x/4x/2x/1x plans. | 2026-12-19T23:36:20Z |
| DigitalOcean | verified | 16 | https://www.digitalocean.com/pricing/gpu-droplets | Official GPU Droplets pricing page — 12-month reserved, spot, and on-demand $/GPU/hour. | 2026-12-19T23:36:20Z |
| CoreWeave | verified | 23 | https://www.coreweave.com/pricing | Official pricing page HTML — on-demand and spot instance $/hour divided by GPU count per instance. | 2026-12-19T23:36:20Z |

Unavailable sources: none

## Files

- data.json: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/data.json
- llms.txt: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/llms.txt
- HTML: https://champzzang77.github.io/ai-pricing-network/sites/gpu-rates/index.html

## Network

- [LLM Token Pricing Index & Change Log](https://champzzang77.github.io/ai-pricing-network/sites/llm-pricing/index.html) — Machine-readable index of LLM API token prices (USD per 1M tokens), context windows, variants, and price-change log. Data is refreshed from the public OpenRouter Models API.
- [AI Free Tiers & Limits Index](https://champzzang77.github.io/ai-pricing-network/sites/free-tiers/index.html) — Index of AI models that are free to call ($0 input and output per token) with context window, max output tokens, modality, and OpenRouter free-variant rate limits.

## Sponsor disclosure

Sponsored placements are clearly labeled "Sponsored · Affiliate link" and use rel="sponsored nofollow noopener". Outbound clicks go through first-party /go/{provider} redirect pages. Affiliate links: we may earn a commission if you sign up through them, at no extra cost to you. No sponsor can influence prices, rankings, or diff results.
