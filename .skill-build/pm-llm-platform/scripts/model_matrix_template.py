#!/usr/bin/env python3
"""Generate a starter model and pricing matrix file."""

from __future__ import annotations

import argparse
from pathlib import Path


TEMPLATE = """# Model And Pricing Matrix

> Snapshot date: __SNAPSHOT_DATE__
> Notes: Replace placeholder values with verified official or contractual data.

## Core fields

| Model | Vendor | Route | Region | Modality | Sync / Async | Billing unit | Input price | Cached input | Output price | Other charges | Source note |
|---|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  |  |  |  |  |

## Overseas priority models

- OpenAI GPT family
- Claude family
- Gemini family

## Domestic priority models

- DeepSeek family
- Qwen family
- Seedance
- Wan 2.0
- Kling
- Jimeng
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date",
        default="YYYY-MM-DD",
        help="Snapshot date string to stamp into the template",
    )
    parser.add_argument("--output", help="Optional output file path")
    args = parser.parse_args()

    content = TEMPLATE.replace("__SNAPSHOT_DATE__", args.date)
    if args.output:
        path = Path(args.output).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote template to {path}")
    else:
        print(content)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
