#!/usr/bin/env python3
"""Inventory product docs and recommend a feature-centric structure."""

from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path


VERSION_RE = re.compile(r"-(v\d+)$", re.IGNORECASE)


@dataclass
class DocFile:
    path: str
    name: str
    ext: str
    kind: str
    variant: str | None = None


@dataclass
class Cluster:
    slug: str
    files: list[DocFile] = field(default_factory=list)

    def primary(self, kind: str) -> DocFile | None:
        candidates = [f for f in self.files if f.kind == kind and f.variant is None]
        if candidates:
            return sorted(candidates, key=lambda item: (item.ext != ".md", item.name))[0]
        candidates = [f for f in self.files if f.kind == kind]
        if candidates:
            return sorted(candidates, key=lambda item: item.name)[0]
        return None

    def versions(self) -> list[DocFile]:
        return [f for f in self.files if f.variant is not None]


def detect_kind(path: Path) -> str:
    name = path.name.lower()
    if name.startswith("prototype-"):
        return "prototype"
    if any(token in name for token in ["architecture", "strategy"]):
        return "architecture"
    if "prd" in name:
        return "prd"
    if path.suffix.lower() == ".html":
        return "composite"
    return "misc"


def normalize_slug(path: Path) -> tuple[str, str | None]:
    base = path.stem.lower()
    if base.startswith("prototype-"):
        base = base[len("prototype-") :]
    version = None
    match = VERSION_RE.search(base)
    if match:
        version = match.group(1)
        base = base[: match.start()]
    for suffix in ("-prd", "-architecture", "-strategy"):
        if base.endswith(suffix):
            base = base[: -len(suffix)]
    slug = re.sub(r"[^a-z0-9]+", "-", base).strip("-")
    return slug or "unclassified", version


def build_clusters(root: Path) -> list[Cluster]:
    grouped: dict[str, Cluster] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.name.startswith("."):
            continue
        slug, version = normalize_slug(path)
        cluster = grouped.setdefault(slug, Cluster(slug=slug))
        cluster.files.append(
            DocFile(
                path=str(path),
                name=path.name,
                ext=path.suffix.lower(),
                kind=detect_kind(path),
                variant=version,
            )
        )
    return sorted(grouped.values(), key=lambda item: item.slug)


def to_markdown(clusters: list[Cluster], root: Path) -> str:
    lines = [
        f"# Document Inventory",
        "",
        f"- Root: `{root}`",
        f"- Feature clusters: `{len(clusters)}`",
        "",
    ]
    for cluster in clusters:
        lines.append(f"## {cluster.slug}")
        lines.append("")
        lines.append(f"- Recommended path: `docs/features/{cluster.slug}/`")
        prd = cluster.primary("prd")
        prototype = cluster.primary("prototype")
        architecture = cluster.primary("architecture")
        lines.append(f"- Primary PRD: `{prd.name}`" if prd else "- Primary PRD: none")
        lines.append(
            f"- Primary prototype: `{prototype.name}`" if prototype else "- Primary prototype: none"
        )
        lines.append(
            f"- Primary architecture: `{architecture.name}`"
            if architecture
            else "- Primary architecture: none"
        )
        versions = cluster.versions()
        lines.append(
            "- Versioned variants: " + ", ".join(f"`{item.name}`" for item in versions)
            if versions
            else "- Versioned variants: none"
        )
        lines.append("- Files:")
        for item in cluster.files:
            suffix = f" ({item.kind}" + (f", {item.variant}" if item.variant else "") + ")"
            lines.append(f"  - `{item.name}`{suffix})")
        lines.append("")
    return "\n".join(lines).replace("))", ")")


def to_json(clusters: list[Cluster]) -> str:
    payload = []
    for cluster in clusters:
        payload.append(
            {
                "slug": cluster.slug,
                "recommended_path": f"docs/features/{cluster.slug}/",
                "primary_prd": cluster.primary("prd").name if cluster.primary("prd") else None,
                "primary_prototype": cluster.primary("prototype").name
                if cluster.primary("prototype")
                else None,
                "primary_architecture": cluster.primary("architecture").name
                if cluster.primary("architecture")
                else None,
                "files": [asdict(item) for item in cluster.files],
            }
        )
    return json.dumps(payload, ensure_ascii=False, indent=2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default="docs", help="Docs root to scan")
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format",
    )
    args = parser.parse_args()

    root = Path(args.root).expanduser().resolve()
    clusters = build_clusters(root)
    output = to_markdown(clusters, root) if args.format == "markdown" else to_json(clusters)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
