#!/usr/bin/env python3
"""Create a feature-centric product document pack from bundled templates."""

from __future__ import annotations

import argparse
from pathlib import Path


def load_template(name: str) -> str:
    template_path = Path(__file__).resolve().parent.parent / "assets" / "templates" / name
    return template_path.read_text(encoding="utf-8")


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("feature_slug", help="Feature slug, e.g. model-price-center")
    parser.add_argument(
        "--root",
        default="docs/features",
        help="Feature root directory, defaults to docs/features",
    )
    parser.add_argument("--with-architecture", action="store_true", help="Create architecture.md")
    parser.add_argument("--with-pricing", action="store_true", help="Create pricing-notes.md")
    args = parser.parse_args()

    feature_dir = Path(args.root).expanduser().resolve() / args.feature_slug
    feature_dir.mkdir(parents=True, exist_ok=True)
    (feature_dir / "versions").mkdir(exist_ok=True)

    replacements = {
        "__FEATURE_SLUG__": args.feature_slug,
        "__FEATURE_TITLE__": args.feature_slug.replace("-", " ").title(),
    }

    def render(name: str) -> str:
        text = load_template(name)
        for key, value in replacements.items():
            text = text.replace(key, value)
        return text

    write_file(feature_dir / "prd.md", render("prd.md"))
    write_file(feature_dir / "prototype.html", render("console-prototype.html"))
    if args.with_architecture:
        architecture = (
            f"# {replacements['__FEATURE_TITLE__']} Architecture Notes\n\n"
            "## Integrations\n\n- TBD\n\n## Data Flow\n\n- TBD\n"
        )
        write_file(feature_dir / "architecture.md", architecture)
    if args.with_pricing:
        write_file(feature_dir / "pricing-notes.md", render("pricing-matrix.md"))

    print(f"Created feature pack: {feature_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
