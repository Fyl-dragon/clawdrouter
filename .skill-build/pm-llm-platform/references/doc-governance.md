# Document Governance

## Default target structure

Use feature-centric organization by default:

`docs/features/<feature-slug>/`

Recommended files:

- `prd.md`
- `prototype.html`
- `architecture.md` when the feature needs system or integration detail
- `pricing-notes.md` when commercial logic is central
- `versions/` for older drafts and variants

## Classification rules

- `prd`: Markdown or narrative HTML focused on goals, users, scope, flow, and requirements
- `prototype`: HTML focused on interface and layout
- `architecture`: diagrams, schema-heavy drafts, message flows, technical boundaries
- `composite`: one file mixes PRD and prototype or product narrative and UI
- `versioned variant`: same feature with explicit version suffix such as `-v2`, `-v3`

## Primary file rules

- Prefer the most explicit and latest-maintained PRD as the canonical `prd.md`
- Prefer the most usable interface artifact as the canonical `prototype.html`
- Move alternate or older files into `versions/`
- Keep composite files only when splitting them would lose value or consume disproportionate effort

## Migration rules

- Produce a migration map before moving files
- Do not delete old files by default
- Preserve original names inside `versions/` when history matters
- Call out ambiguous clusters instead of forcing a wrong mapping

## Heuristics for clustering

- Group by shared base concept after stripping:
  - `prototype-`
  - `-prd`
  - `-architecture`
  - `-strategy`
  - version suffixes like `-v2`, `-v3`
- Cross-check title tags and H1 text when filenames are weak

## Common cleanup outputs

- feature inventory table
- per-feature canonical path
- unresolved duplicates
- mixed-format or composite draft warnings
