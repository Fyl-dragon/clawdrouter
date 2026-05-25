---
name: pm-llm-platform
description: Product management skill for LLM aggregation platforms and adjacent B-end systems. Use when Codex needs to draft or refine PRDs, build single-file HTML prototypes, organize messy product documents, or add domain context for model routing, resource pools, cloud vendors, pricing, CRM/RPM, channel management, supplier relationships, settlement, and lightweight C-end flows. Especially useful for OpenRouter-like platforms, multi-model gateways, AI control planes, resource and billing consoles, model access backends, and document cleanup across PRD / prototype / architecture drafts.
---

# PM LLM Platform

## Overview

Use this skill to act like a product manager who already understands the operating model of an LLM aggregation platform. Produce structured PRDs, high-fidelity backend HTML prototypes, and document-governance outputs without losing sight of cloud vendor constraints, model billing, channel economics, or tenant operations.

## Workflow

### 1. Classify the request first

Decide which primary mode applies before writing anything:

- `prd`: feature planning, product scoping, policy design, billing rules, workflow design
- `prototype`: single-file HTML prototype, usually for B-end consoles and control planes
- `doc-organize`: inventory existing docs, cluster by feature, recommend canonical structure
- `domain-brief`: explain platform, cloud, model, pricing, or channel concepts before writing product output
- `pricing`: cost model, quote center, pricing matrix, margin or settlement design

When the user asks for multiple artifacts, usually do them in this order:

1. build context
2. draft PRD or feature brief
3. build HTML prototype
4. provide document placement or governance recommendations

### 2. Build the right context

Load only the references that fit the request:

- Read [references/platform-domain.md](references/platform-domain.md) for almost any platform or console request.
- Read [references/cloud-vendors.md](references/cloud-vendors.md) when the request touches Azure, AWS, GCP / Vertex AI, AI Studio, or domestic cloud platforms.
- Read [references/model-catalog.md](references/model-catalog.md) when the request depends on model families, multimodal delivery patterns, or async vs sync behavior.
- Read [references/pricing-matrix.md](references/pricing-matrix.md) when the request mentions pricing, cost, quote, gross margin, settlement, or billing comparisons.
- Read [references/b-end-systems.md](references/b-end-systems.md) for CRM, RPM, channel, supplier, contract, rebate, or settlement design.
- Read [references/c-end-patterns.md](references/c-end-patterns.md) only when the request includes sign-up, conversion, notification, download, or end-user journey concerns.
- Read [references/doc-governance.md](references/doc-governance.md) when organizing or migrating existing product documents.
- Read [references/prd-template.md](references/prd-template.md) and [references/prototype-rules.md](references/prototype-rules.md) when producing new deliverables.

### 3. Produce the artifact

For `prd` work:

- Bias toward B-end language, operational objects, permissions, lifecycle, and auditability.
- Separate the demand side from the supply side:
  - demand side: tenant, customer, end user, operator, API consumer
  - supply side: vendor, cloud, source channel, resource pool, model family, billing route
- Call out commercial and operational constraints, not just UI behavior:
  - pricing unit
  - async lifecycle
  - region / account / subscription boundaries
  - quota or stock limits
  - margin or settlement implications
- When discussing pricing, mark snapshots with a concrete date and remind the reader to verify official sources for the latest numbers.

For `prototype` work:

- Build a single self-contained HTML file.
- Favor high-fidelity backend prototypes over wireframes unless the user asks for low fidelity.
- Preserve the visual language already present in the repo when working inside an existing project.
- Represent the actual information model:
  - vendor or channel selectors
  - region / project / subscription / account identifiers
  - model type and billing unit
  - task status and result lifecycle
  - settlement, reconciliation, or contract fields when relevant

For `doc-organize` work:

- Use `scripts/doc_inventory.py` first when a local docs folder exists.
- Do not delete historical drafts by default.
- Recommend canonical placement under `docs/features/<feature-slug>/`.
- Treat mixed artifacts carefully:
  - primary PRD -> `prd.md`
  - primary prototype -> `prototype.html`
  - architecture or strategy draft -> `architecture.md`
  - older or alternate versions -> `versions/`
- If an existing file mixes PRD and prototype, allow it to remain as a composite draft, but do not propose it as the default template going forward.

### 4. Apply domain-aware reasoning

Use these defaults unless the user gives stronger direction:

- Treat the product as B-end first, with lightweight C-end considerations only where needed.
- Assume overseas premium model access commonly runs through Azure, AWS, GCP / Vertex AI, AI Studio, or equivalent brokered channels.
- Assume domestic models may expose different pricing mechanics than token-only APIs, especially for image, audio, and video generation.
- Distinguish these three layers whenever possible:
  - official model vendor
  - cloud or hosting route
  - platform-side commercial packaging
- Never assume that a model's direct price equals the route price on Azure, Bedrock, Vertex AI, or a domestic enterprise platform.
- When the user asks for the latest pricing, verify against official sources and include exact dates.

## Common Product Frames

### Platform core

- tenant and workspace
- API key and access control
- model catalog and routing
- resource pool and source channels
- async task lifecycle
- usage, billing, and settlement
- message and callback systems
- ops console and audit trails

### CRM / RPM / channel operations

- lead, account, opportunity, contract, renewal
- route-to-market design: direct sales, partner, distributor, agent
- supplier management and source onboarding
- rebates, commissions, gross margin, settlement calendar
- customer tiering, credit, and risk controls

### C-end overlays

- onboarding and sign-up
- conversion and package selection
- task completion notification
- result retrieval, download, share, and expiration experience

## Scripts And Templates

- `scripts/doc_inventory.py`
  - scan a docs tree
  - cluster artifacts by feature
  - identify likely primary files and historical variants
- `scripts/init_feature_pack.py`
  - create a standard feature directory with starter files
- `scripts/model_matrix_template.py`
  - generate a pricing or capability matrix starter
- `assets/templates/prd.md`
  - default PRD scaffold
- `assets/templates/console-prototype.html`
  - default B-end prototype scaffold
- `assets/templates/pricing-matrix.md`
  - default pricing snapshot scaffold
- `assets/templates/feature-index.md`
  - default feature index scaffold

## Output Rules

- Write PRDs in Markdown unless the user explicitly wants another format.
- Write prototypes as single-file HTML unless the user explicitly wants React or another stack.
- Use Chinese by default for this skill's outputs unless the surrounding project is clearly English-first.
- Prefer absolute dates for pricing snapshots and policy changes.
- Keep a clean distinction between assumptions, official facts, and inferred product choices.
