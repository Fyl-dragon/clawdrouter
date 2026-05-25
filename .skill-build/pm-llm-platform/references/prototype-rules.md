# HTML Prototype Rules

## Default expectations

- Build a single self-contained HTML file.
- Use realistic B-end data and labels.
- Favor desktop-first backend layouts unless the user requests mobile-first behavior.
- Keep interaction affordances visually explicit even when the file is static.

## Required fidelity for platform work

- show actual object relationships, not generic cards
- include filters, tables, states, and side panels where appropriate
- represent billing, routing, or lifecycle fields directly in the UI
- reflect the system's real language: tenant, route, source, callback, settlement, quota

## Typical sections for console prototypes

- page header and action bar
- KPI or summary strip
- filters and search
- main table or list
- detail drawer, side panel, or form card
- explanatory callouts for operational edge cases

## Style guidance

- preserve the repo's existing B-end visual language when extending an existing project
- prefer clarity and operational realism over decorative flair
- include enough status variation to communicate lifecycle complexity
