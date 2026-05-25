# LLM Aggregation Platform Domain

## Core entity map

An LLM aggregation platform usually sits between model demand and model supply.

- Demand side:
  - tenant
  - workspace or project
  - developer or operator
  - API application
  - end user or downstream customer
- Supply side:
  - model vendor
  - cloud route or hosting route
  - source channel
  - resource pool
  - quota, stock, or concurrency budget

## Core platform objects

### Tenant

- Commercial owner of usage and billing
- Usually the top-level permission and settlement boundary
- Often associated with package, credit line, contract, and rate card

### API key or credential

- Access object for requests
- Needs lifecycle, quota, rotation, status, and audit design
- Often belongs to tenant, app, or environment

### Model catalog

- Public-facing list of models the customer can call
- Usually contains vendor-facing names, platform aliases, abilities, billing unit, and access state

### Source channel

- Concrete route that supplies a model
- Examples: direct vendor API, Azure OpenAI, Amazon Bedrock, Vertex AI, domestic cloud marketplace, third-party partner
- Usually carries its own region, credential, latency, price, and health profile

### Resource pool

- Aggregated abstraction over one or more source channels for a logical model offer
- Main job: routing, failover, cost control, and stock utilization

### Async task

- Needed for long-running image, audio, video, fine-tuning, or batch jobs
- Needs status model, result retention, callback, download, and expiration design

## Common product modules

- dashboard and overview
- tenant and account management
- API key and application management
- model marketplace or model catalog
- model routing and resource pools
- source onboarding and channel configuration
- logs and observability
- async task center
- billing, recharge, invoices, reconciliation
- message center and webhooks
- permissions and audit
- partner, supplier, or channel operations

## Product boundaries worth stating explicitly

- Request logs answer: "What happened during the call?"
- Task center answers: "What happened after the call?"
- Billing center answers: "What was consumed and how was it charged?"
- Resource pool answers: "Which route fulfilled the demand and why?"
- CRM / RPM answers: "Who is the customer, supplier, or partner and under what commercial terms?"

## Typical B-end questions to answer in a PRD

- Who owns this object: tenant, operator, supplier, or partner?
- What is the permission boundary?
- What is the billing unit?
- Is the workflow sync or async?
- Is the core object a request, task, file, model, contract, or settlement record?
- Which fields come from the platform and which come from the vendor?
- What is the lifecycle: create, activate, throttle, expire, archive, settle?
- What are the operational risks: stockout, vendor outage, price drift, callback failure, quota abuse?

## Useful distinctions

- Vendor price vs route price vs customer price
- Official model name vs platform alias
- Tenant-visible model vs operator-only route
- Prompt traffic vs generated asset traffic
- Internal cost center vs external invoice object
