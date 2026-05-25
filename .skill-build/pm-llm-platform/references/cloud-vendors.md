# Cloud Vendors And Hosting Routes

## How to use this file

Read this file when the request touches vendor access, cloud-specific onboarding, account identifiers, route differences, regional deployment, or pricing interpretation.

## Overseas routes

### Azure OpenAI / Azure AI Foundry

- Typical role:
  - enterprise route for OpenAI-family models
  - region-aware and policy-heavy enterprise procurement path
- Common identifiers:
  - Azure subscription
  - resource group
  - Azure OpenAI or AI Foundry resource
  - deployment name
- Product implications:
  - platform often stores subscription or resource metadata in addition to API credentials
  - deployment name becomes part of the runtime contract
  - quota and throughput may vary by region and deployment type
- Pricing pattern:
  - pay-as-you-go token pricing plus provisioned or reserved capacity options
  - route pricing may differ from direct vendor pricing
- Design notes:
  - good fit when customers care about enterprise governance, region choice, and Azure ecosystem integration

### AWS / Amazon Bedrock

- Typical role:
  - managed route for Claude, Llama, Mistral, Nova, and other partner models
- Common identifiers:
  - AWS account
  - IAM principal or role
  - region
  - model ID
- Product implications:
  - route selection often needs region and account dimensions
  - permissioning may be mediated through IAM and account-level service access
  - provisioned throughput can become a separate commercial object
- Pricing pattern:
  - on-demand token pricing
  - batch discount options
  - provisioned throughput or reserved capacity for stable workloads
- Design notes:
  - strong choice for multi-account enterprise setups and Claude-family access

### GCP / Vertex AI

- Typical role:
  - managed route for Gemini-family models and broader GCP-based AI integrations
- Common identifiers:
  - Google Cloud project
  - location or region
  - service account
  - model endpoint or publisher model
- Product implications:
  - project and region are first-class product fields
  - grounding, search, maps, and data connectors may affect both UX and pricing
  - long-context and multimodal billing should be called out explicitly
- Pricing pattern:
  - token pricing, often split by input, output, cached input, batch usage, and long-context tiers
- Design notes:
  - especially important when requests include Gemini, grounding, maps, or enterprise search

### Google AI Studio

- Typical role:
  - lighter-weight access path for Google models and experimentation
- Common identifiers:
  - project-like app setup and API key
- Product implications:
  - easier onboarding but usually less enterprise-governed than Vertex AI
  - often appears as a lower-friction or lower-cost channel in resource pools

## Domestic routes and platforms

### Alibaba Cloud Model Studio / DashScope / Qwen ecosystem

- Typical role:
  - direct route for Qwen-family models and a platform route for selected third-party models
- Common identifiers:
  - region
  - API key
  - application or workspace context
- Product implications:
  - model availability and billing may differ by region
  - same platform may expose both self-owned and third-party models
- Pricing pattern:
  - token-based for many text models
  - image, audio, and video models may use mixed units or package logic

### Volcano Engine / Doubao / Ark / Seedance / Jimeng-adjacent ecosystem

- Typical role:
  - route for Doubao-family models and associated image or video generation models
- Common identifiers:
  - app or project
  - access key / secret
  - region or service endpoint
- Product implications:
  - async generation is common for video
  - result callback and task lifecycle design matter more than plain token logs
- Pricing pattern:
  - text models may be token-based
  - image and video models often price by generation task, duration, resolution, or package

### Tencent Cloud / Hunyuan-adjacent routes

- Typical role:
  - enterprise cloud route, sometimes used for domestic compliance or local procurement needs
- Product implications:
  - pay attention to account, region, and enterprise procurement workflow

### Baidu AI Cloud / ERNIE-adjacent routes

- Typical role:
  - enterprise route for domestic AI procurement and vertical solutions
- Product implications:
  - often paired with B-end solution packaging, not just raw model calls

## Cross-vendor product rules

- Do not collapse `vendor`, `cloud route`, and `customer-visible product` into one field.
- Keep these fields separate in schemas and prototypes:
  - model vendor
  - access route
  - billing account identifier
  - region or location
  - runtime credential set
  - customer price plan
- When modeling costs, support at least these levels:
  - direct official price
  - route cost
  - platform markup or discount
  - customer-facing quote

## Pricing safety

- Cloud route prices change frequently.
- Region, provisioned throughput, and enterprise agreements can materially change real cost.
- Treat the pricing matrix as a dated snapshot and verify official sources when the user asks for the latest numbers.
