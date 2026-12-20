# GPU Cloud & Inference Rate Comparison

> Verified GPU cloud hourly rates (USD per GPU-hour) collected from public provider APIs and official pricing pages — every row carries a source URL and collection timestamp.

**STATUS: LIVE DATA** — collected 2026-12-20T07:22:31Z from 5/5 verified public sources.

## Summary
- Verified rate rows: 127
- GPU cloud providers: 5 (CoreWeave, DigitalOcean, Lambda, RunPod, Vast.ai)
- GPU models covered: 43
- Sources verified: 5 of 5
- Unavailable sources: 0
- Lowest observed $/GPU-hr: $0.13
- Unit: USD per GPU per hour (price_per_gpu_hour_usd); price_per_hour_usd is the full-instance hourly price when instance-billed

## Verified GPU rates (sorted by $/GPU-hr)

| GPU model | VRAM GB | Provider | Billing | Rate type / plan | $/GPU-hr | $/instance-hr | Source | Collected |
| --- | ---: | --- | --- | --- | ---: | ---: | --- | --- |
| NVIDIA GeForce RTX 3070 | 8 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.13 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3090 | 24 | Vast.ai | On-demand | Lowest offer (n=64) | $0.1515 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3080 | 10 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.17 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX A4000 | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.17 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX A4500 | 20 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.19 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3090 | 24 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.22 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX 2000 Ada | 16 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.24 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3090 | 24 | Vast.ai | On-demand | Median offer (n=64) | $0.2406 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA RTX A4000 | 16 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.25 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3090 Ti | 24 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.27 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX A5000 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.27 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 4080 SUPER | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.28 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX 4000 Ada | 20 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.28 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 4090 | 24 | Vast.ai | On-demand | Lowest offer (n=33) | $0.2856 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 5080 | 16 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.39 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 4090 | 24 | Vast.ai | On-demand | Median offer (n=33) | $0.4326 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 5090 | 32 | Vast.ai | On-demand | Lowest offer (n=64) | $0.4674 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA L40 | 48 | Vast.ai | On-demand | Lowest offer (n=2) | $0.4704 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA L40 | 48 | Vast.ai | On-demand | Median offer (n=2) | $0.4893 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA RTX 5000 Ada | 32 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.49 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 3090 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.50 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 4000 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.57 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA A40 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.59 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | Vast.ai | On-demand | Lowest offer (n=18) | $0.6015 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 5090 | 32 | Vast.ai | On-demand | Median offer (n=64) | $0.668 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA Quadro RTX 6000 | 24 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $0.69 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA L4 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX A6000 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| PRO 6000 MIG 24GB | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.69 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 4500 | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.72 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 4500 SE | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.72 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | Vast.ai | On-demand | Median offer (n=18) | $0.7337 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA A100 80GB SXM4 | 80 | Vast.ai | On-demand | Lowest offer (n=34) | $0.7389 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA RTX 6000 Ada | 48 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $0.74 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX 4000 Ada Generation | 20 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $0.76 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA Tesla V100 | 16 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $0.79 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA L40 | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.82 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA A100 80GB PCIe | 80 | Vast.ai | On-demand | Lowest offer (n=31) | $0.842 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 4090 | 24 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $0.89 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA A100 80GB PCIe | 80 | Vast.ai | On-demand | Median offer (n=31) | $0.9367 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA L40 | 48 | CoreWeave | Spot | Spot instance · 8-GPU instance | $0.94 | $7.52 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A6000 | 48 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.09 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.09 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX 6000 Ada | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.09 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | CoreWeave | Spot | Spot instance · 8-GPU instance | $1.13 | $9.04 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 80GB SXM4 | 80 | Vast.ai | On-demand | Median offer (n=34) | $1.16 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA A10 | 24 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.29 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 | 80 | CoreWeave | Spot | Spot instance · 8-GPU instance | $1.38 | $11.04 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 SXM | 80 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA GeForce RTX 5090 | 32 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| PRO 6000 MIG 48GB | 48 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $1.39 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (Standard Memory) | 96 | CoreWeave | Spot | Spot instance · Standard Memory · 8-GPU instance | $1.55 | $12.40 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $1.57 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA RTX 6000 Ada Generation | 48 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $1.57 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | Vast.ai | On-demand | Lowest offer (n=14) | $1.73 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (High Memory) | 96 | CoreWeave | Spot | Spot instance · High Memory · 8-GPU instance | $1.75 | $14.00 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| AMD Instinct MI300X | 192 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $1.91 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 PCIe | 40 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 SXM | 40 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX A100 | 40 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $1.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA A100 PCIe | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.09 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA A100 SXM | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.19 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA H100 PCIe | 80 | Vast.ai | On-demand | Lowest offer (n=8) | $2.54 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA H100 NVL | 94 | Vast.ai | On-demand | Lowest offer (n=4) | $2.54 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| AMD Instinct MI300X | 192 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $2.59 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA GH200 | 96 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $2.59 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 NVL | 94 | RunPod | On-demand | Community Cloud lowest · 1-GPU instance | $2.59 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA L40 | 48 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $2.65 | $21.20 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 PCIe | 80 | Vast.ai | On-demand | Median offer (n=8) | $2.67 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 | 96 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.69 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA HGX H100 | 80 | CoreWeave | Spot | Spot instance · 8-GPU instance | $2.78 | $22.24 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 WK | 96 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $2.79 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| AMD Instinct MI325X | 256 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $2.88 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H100 PCIe | 80 | RunPod | On-demand | Secure Cloud list price · 1-GPU instance | $2.89 | — | https://www.runpod.io/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX H200 | 141 | CoreWeave | Spot | Spot instance · 8-GPU instance | $2.96 | $23.68 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| AMD Instinct MI350X | 256 | DigitalOcean | Spot | Spot · 1-GPU instance | $3.00 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | Vast.ai | On-demand | Median offer (n=14) | $3.04 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA HGX A100 | 80 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $3.19 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 NVL | 94 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $3.19 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA HGX H100 | 80 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $3.26 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H200 SXM | 141 | Vast.ai | On-demand | Lowest offer (n=24) | $3.29 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA L40S | 48 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $3.30 | $26.40 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX H200 | 141 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $3.40 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H100 NVL | 94 | Vast.ai | On-demand | Median offer (n=4) | $3.42 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA H100 PCIe | 80 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $3.79 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| AMD Instinct MI325X | 256 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $3.80 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA GH200 | 96 | CoreWeave | Spot | Spot instance · 1-GPU instance | $4.10 | $4.10 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H200 SXM | 141 | Vast.ai | On-demand | Median offer (n=24) | $4.15 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA A100 | 80 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $4.24 | $33.92 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $4.39 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA HGX H100 | 80 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $4.41 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA HGX H200 | 141 | DigitalOcean | On-demand | On-demand list · 1-GPU instance | $4.47 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| AMD Instinct MI355X | 256 | DigitalOcean | Spot | Spot · 1-GPU instance | $4.50 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA HGX H100 | 80 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $4.59 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $4.69 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| AMD Instinct MI350X | 256 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $4.76 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $4.79 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H100 SXM | 80 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $4.89 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (Standard Memory) | 96 | CoreWeave | On-demand | On-demand instance · Standard Memory · 8-GPU instance | $4.90 | $39.20 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B200 | 180 | CoreWeave | Spot | Spot instance · 8-GPU instance | $5.01 | $40.08 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA H200 SXM | 141 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $5.29 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA HGX B300 | 270 | CoreWeave | Spot | Spot instance · 8-GPU instance | $5.40 | $43.20 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA RTX PRO 6000 Blackwell Server Edition (High Memory) | 96 | CoreWeave | On-demand | On-demand instance · High Memory · 8-GPU instance | $5.42 | $43.36 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA GB200 NVL72 | 186 | CoreWeave | Spot | Spot instance · 4-GPU instance | $5.85 | $23.40 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B300 | 288 | DigitalOcean | Spot | Spot · 1-GPU instance | $6.17 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA GH200 | 96 | CoreWeave | On-demand | On-demand instance · 1-GPU instance | $6.50 | $6.50 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA B200 | 180 | Vast.ai | On-demand | Lowest offer (n=22) | $6.79 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA GB300 NVL72 | 279 | CoreWeave | Spot | Spot instance · 4-GPU instance | $7.69 | $30.76 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B200 | 180 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $7.69 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 4x · 4-GPU instance | $7.79 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA B200 | 180 | Vast.ai | On-demand | Median offer (n=22) | $7.81 | — | https://console.vast.ai/api/v0/bundles | 2026-12-20T07:22:31Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 2x · 2-GPU instance | $7.89 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B300 | 288 | DigitalOcean | Reserved | 12-month reserved · 1-GPU instance | $7.94 | — | https://www.digitalocean.com/pricing/gpu-droplets | 2026-12-20T07:22:31Z |
| NVIDIA B200 SXM6 | 180 | Lambda | On-demand | On-demand list · 1x · 1-GPU instance | $7.99 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX H100 | 80 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $8.07 | $64.56 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX H200 | 141 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $8.14 | $65.12 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA B200 | 180 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $8.99 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA B300 | 288 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $9.29 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA B300 PC | 288 | RunPod | On-demand | Secure Cloud lowest · 1-GPU instance | $9.29 | — | https://api.runpod.io/graphql | 2026-12-20T07:22:31Z |
| NVIDIA B300 SXM6 | 288 | Lambda | On-demand | On-demand list · 8x · 8-GPU instance | $9.50 | — | https://lambda.ai/pricing | 2026-12-20T07:22:31Z |
| NVIDIA GB200 NVL72 | 186 | CoreWeave | On-demand | On-demand instance · 4-GPU instance | $13.77 | $55.08 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B200 | 180 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $14.38 | $115.04 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |
| NVIDIA HGX B300 | 270 | CoreWeave | On-demand | On-demand instance · 8-GPU instance | $18.80 | $150.40 | https://www.coreweave.com/pricing | 2026-12-20T07:22:31Z |

## Sources & collection status

| Provider | Status | Records | Source | Method | Collected |
| --- | --- | ---: | --- | --- | --- |
| Vast.ai | verified | 24 | https://console.vast.ai/api/v0/bundles | Public marketplace search API: POST https://console.vast.ai/api/v0/bundles (no auth) — on-demand, verified, rentable offers per GPU model; lowest and median $/GPU-hour (dph_total / num_gpus). | 2026-12-20T07:22:31Z |
| RunPod | verified | 41 | https://www.runpod.io/pricing | Public GraphQL gpuTypes.lowestPrice (gpuCount=1, secureCloud true/false) + official pricing page JSON-LD (Secure Cloud list prices). | 2026-12-20T07:22:31Z |
| Lambda | verified | 23 | https://lambda.ai/pricing | Official pricing page HTML — self-serve on-demand instances, PRICE/GPU/HR for 8x/4x/2x/1x plans. | 2026-12-20T07:22:31Z |
| DigitalOcean | verified | 16 | https://www.digitalocean.com/pricing/gpu-droplets | Official GPU Droplets pricing page — 12-month reserved, spot, and on-demand $/GPU/hour. | 2026-12-20T07:22:31Z |
| CoreWeave | verified | 23 | https://www.coreweave.com/pricing | Official pricing page HTML — on-demand and spot instance $/hour divided by GPU count per instance. | 2026-12-20T07:22:31Z |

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
