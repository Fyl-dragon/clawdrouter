# Model Catalog

## How to use this file

Read this file when the task depends on model family differences, multimodal capabilities, delivery form, billing unit, or async behavior.

## Overseas model families

| Family | Common routes | Primary modalities | Typical billing unit | Delivery pattern | Notes |
|---|---|---|---|---|---|
| OpenAI GPT | Direct API, Azure OpenAI | text, image, audio, realtime | per-token, per-call, per-minute, tool call | sync, streaming, some async batch | Strong breadth; route price may differ from direct price |
| Anthropic Claude | Direct API, Amazon Bedrock | text, vision, reasoning | per-token | sync, streaming, batch | Common enterprise route is AWS |
| Google Gemini | Vertex AI, AI Studio | text, image, audio, video input; image output on some models | per-token, grounded prompt, tool add-ons | sync, streaming, batch | Long-context and grounding pricing matter |
| Meta Llama | Direct or hosted clouds | text, sometimes multimodal depending on version | token or infra based | sync or hosted | Often appears in cost-sensitive or private deployments |
| Mistral | Direct or hosted clouds | text, code | per-token | sync, batch | Common in multi-vendor gateways |

## Domestic and China-market model families

| Family | Common routes | Primary modalities | Typical billing unit | Delivery pattern | Notes |
|---|---|---|---|---|---|
| DeepSeek | Official API, cloud marketplaces, partner routes | text, reasoning | per-token with cache tiers | sync, streaming | Very price-sensitive family; caching changes economics |
| Qwen / Tongyi Qianwen | Alibaba Cloud Model Studio / DashScope | text, code, vision, audio, some video-adjacent tooling | per-token, sometimes mixed units | sync, streaming, async for some tasks | Large catalog breadth across tiers |
| Doubao | Volcano Engine Ark and related products | text, multimodal | per-token or task based | sync, streaming, async | Often paired with enterprise content workflows |
| Seedance | Volcano Engine / Doubao ecosystem | video generation | task, duration, resolution, package | async | Treat as task-centered product, not simple token log |
| Wan 2.0 | Alibaba ecosystem or partner packaging | image or video generation | task based or package based | async | Verify exact route and product packaging |
| Kling / Keling | Kling or partner routes | video generation | task, duration, resolution, package | async | Result retention and callback design matter |
| Jimeng | ByteDance ecosystem | image and video creation | package, task, or credit based | async or interactive | Often aimed at creator workflows as well as API routes |

## Model notes by family

### OpenAI

- Distinguish text-only, multimodal, realtime, and image models.
- Billing can be token-based, minute-based, or tool-call based depending on the product.
- For platform design, separate the model alias shown to customers from the vendor's release name.

### Claude

- Common decision axis: intelligence tier vs cost.
- Long-context and batch options may materially change the economics.
- In platform PRDs, Claude often appears in premium routes or enterprise-grade fallback channels.

### Gemini

- Watch for grounding-related charges and long-context tiers.
- Vertex AI and AI Studio are not interchangeable from a product operations standpoint.

### DeepSeek

- Usually attractive in pricing-sensitive designs.
- Cache-hit pricing matters more than with many other vendors.
- When comparing cost, include uncached input, cached input, and output separately.

### Qwen

- Product line spans general chat, coder, math, audio, vision, and other specialized variants.
- Many product decisions hinge on region, model variant, and whether the route is direct or through a managed platform.

### Seedance / Kling / Jimeng / Wan 2.0

- Treat these as generation products with production workflows, not just chat models.
- Key product fields:
  - prompt or input asset
  - template or style control
  - duration
  - resolution
  - aspect ratio
  - queue state
  - output retention window
  - download or callback behavior

## Modeling guidance

When documenting a model in a PRD or internal matrix, include at least:

- vendor
- model family
- customer-facing model name
- access route
- modalities
- sync vs async
- billing unit
- core scenarios
- known lifecycle constraints
