# Pricing Matrix Snapshot

## Use rules

- Treat every number here as a dated snapshot, not a permanent truth.
- When the user asks for the latest pricing, verify official sources first and restate the exact date in the output.
- Keep `official price`, `route cost`, and `customer quote` separate whenever possible.

## Suggested columns

| Model | Vendor | Route | Modality | Billing unit | Input price | Cached input price | Output price | Other charges | Snapshot date | Source note |
|---|---|---|---|---|---|---|---|---|---|---|

## Example snapshot rows

These rows are examples to anchor reasoning and template shape. Update them before any production pricing decision.

| Model | Vendor | Route | Modality | Billing unit | Input price | Cached input price | Output price | Other charges | Snapshot date | Source note |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-5.4 | OpenAI | Direct API | text | USD / 1M tokens | $2.50 | $0.25 | $15.00 | Batch API 50% discount | 2026-05-20 | OpenAI API pricing page |
| GPT-5.4 mini | OpenAI | Direct API | text | USD / 1M tokens | $0.75 | $0.075 | $4.50 | Batch API 50% discount | 2026-05-20 | OpenAI API pricing page |
| Claude Sonnet 4 | Anthropic | Direct API | text | USD / 1M tokens | $3.00 | cache writes vary | $15.00 | Batch API 50% discount; long-context premium may apply | 2026-05-20 | Anthropic pricing docs |
| Gemini 2.5 Pro | Google | Vertex AI | multimodal input, text output | USD / 1M tokens | $1.25 up to 200K input | route-specific | $10.00 up to 200K input | long-context tier, batch discount, grounding charges | 2026-05-20 | Vertex AI pricing page |
| DeepSeek V4 family | DeepSeek | Official API | text / reasoning | USD / 1M tokens | verify current tier | often discounted heavily on cache hit | verify current tier | promo windows can materially change economics | 2026-05-20 | DeepSeek pricing docs |
| Qwen family | Alibaba Cloud | Model Studio / DashScope | text / multimodal | CNY / token or task | varies by model | varies | varies | region and model family dependent | 2026-05-20 | Alibaba Cloud model pricing docs |
| Seedance / Kling / Jimeng video models | Domestic vendors | official or partner route | video generation | task / duration / resolution / package | not token-first | N/A | not token-first | storage, callback, or package limits may apply | 2026-05-20 | verify current console quote |

## Interpretation rules

- `Input price` is not enough for model comparisons.
- Always inspect:
  - cached input
  - output verbosity
  - long-context surcharge
  - batch discount
  - grounding or search surcharge
  - image / video generation unit
  - result storage or callback side effects if relevant

## Product decisions this matrix supports

- price center
- model quote center
- customer rate card design
- source channel profitability
- gross margin analysis
- settlement and reconciliation design
- route recommendation or fallback strategy
