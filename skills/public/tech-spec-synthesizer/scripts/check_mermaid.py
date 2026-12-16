#!/usr/bin/env python3
"""Validate Mermaid diagram blocks embedded in Markdown files."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

MERMAID_BLOCK_RE = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
SUPPORTED_HEADERS = (
    "flowchart",
    "graph",
    "sequenceDiagram",
    "stateDiagram",
    "stateDiagram-v2",
    "classDiagram",
    "erDiagram",
    "xychart-beta",
)


def validate_mermaid_markdown(markdown_text: str) -> list[dict[str, str]]:
    """Validate all ```mermaid blocks in markdown_text and return any syntax issues."""
    issues: list[dict[str, str]] = []
    blocks = MERMAID_BLOCK_RE.findall(markdown_text)
    if not blocks:
        return [{"block": "0", "message": "No ```mermaid code blocks found"}]

    for idx, block in enumerate(blocks, start=1):
        lines = [line.strip() for line in block.splitlines() if line.strip() and not line.strip().startswith("%%")]
        if not lines:
            issues.append({"block": str(idx), "message": "Empty Mermaid diagram block"})
            continue

        header = lines[0].split()[0]
        if header not in SUPPORTED_HEADERS:
            issues.append(
                {
                    "block": str(idx),
                    "message": f"Unsupported Mermaid diagram type `{header}`",
                }
            )

        if len(lines) < 2:
            issues.append({"block": str(idx), "message": "Diagram block contains header only with no edges/nodes"})

        for open_ch, close_ch in (("[", "]"), ("(", ")"), ("{", "}")):
            if block.count(open_ch) != block.count(close_ch):
                issues.append(
                    {
                        "block": str(idx),
                        "message": f"Unbalanced `{open_ch}{close_ch}` delimiters in Mermaid block",
                    }
                )

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Mermaid diagram blocks in a Markdown file.")
    parser.add_argument("markdown_file", type=Path, help="Markdown file to inspect")
    args = parser.parse_args()

    text = args.markdown_file.read_text(encoding="utf-8")
    issues = validate_mermaid_markdown(text)
    print(json.dumps({"valid": len(issues) == 0, "issues": issues}, indent=2))
    return 0 if not issues else 1


if __name__ == "__main__":
    raise SystemExit(main())
