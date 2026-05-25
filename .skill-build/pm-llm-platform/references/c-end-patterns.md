# Lightweight C-End Patterns

Use this file only when the B-end platform exposes a customer or end-user journey.

## High-value C-end moments for AI platforms

- sign-up and first key creation
- package or credit purchase
- first successful call
- async task completion
- result retrieval, download, or share
- low balance or quota exhaustion reminder

## Product principles

- Keep the B-end system model in the background; keep the user action model in the foreground.
- Use plain language for billing and expiration.
- For async tasks, prioritize:
  - current status
  - estimated wait
  - result availability
  - expiration time
  - retry or re-run options

## Notification design

- completion reminders
- failure explanations
- low balance alerts
- upcoming expiration notices

## Conversion and retention cues

- reduce first-call friction
- explain pricing units clearly
- show trust cues around data and spend controls
- make successful output retrieval obvious
