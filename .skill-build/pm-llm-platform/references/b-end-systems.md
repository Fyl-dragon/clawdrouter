# B-End Systems: CRM, RPM, Channel, Supplier, Settlement

## CRM lens

Use CRM context when the core object is a customer relationship rather than a model call.

Common objects:

- lead
- account
- contact
- opportunity
- contract
- renewal
- customer tier
- support or success status

Useful PRD questions:

- Is this tenant also the commercial account?
- Who owns the relationship: direct sales, channel partner, or customer success?
- Is pricing standard, negotiated, or route-specific?

## RPM lens

Use RPM context when the product needs to govern revenue, pricing, packaging, and margin.

Common objects:

- package or rate plan
- quote
- special price approval
- markup rule
- customer discount
- partner rebate
- gross margin view
- finance settlement rule

Typical product capabilities:

- price table management
- channel-specific pricing
- customer segment pricing
- route-cost-to-customer-price mapping
- discount approval workflows

## Channel and supplier lens

Use this when the platform has upstream and downstream commercial actors.

Upstream examples:

- official model vendor
- cloud route provider
- domestic platform route
- broker or partner supplier

Downstream examples:

- direct enterprise customer
- reseller
- distributor
- agent
- service partner

Common objects:

- supplier profile
- source contract
- route SLA
- channel partner profile
- rebate plan
- settlement cycle
- commission ledger

## Typical relationships

- one tenant may map to one direct customer but many end-user applications
- one model family may map to many source channels
- one source channel may support many customer offers
- one customer price may be derived from several upstream cost routes

## Feature areas that often appear together

- partner onboarding
- supplier onboarding
- contract and pricing terms
- route approval and enablement
- monthly reconciliation
- invoice and statement export
- risk control for credit or unpaid balances

## Operational metrics worth including

- contract amount
- customer MRR or annualized usage
- gross margin by route
- rebate owed
- outstanding settlement amount
- route-level cost drift
- overdue invoice exposure

## UX patterns

- Separate master data from transaction data.
- Do not overload routing screens with CRM concepts.
- Do not hide commercial rules inside low-level resource configuration.
- Surface both business owner and technical owner where the workflow crosses teams.
