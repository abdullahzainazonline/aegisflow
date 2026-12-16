#!/usr/bin/env python3
"""Format repo-security-auditor findings as Markdown or JSON remediation reports."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


def render_markdown(report: dict[str, Any]) -> str:
    """Render a severity-ranked Markdown security remediation report."""
    findings = report.get("findings", [])
    counts = Counter(item.get("severity", "LOW") for item in findings)
    lines = [
        "# AegisFlow Security Audit Report",
        "",
        f"- **Target:** `{report.get('target', 'unknown')}`",
        f"- **Total Findings:** {report.get('total_findings', len(findings))}",
        (
            f"- **Severity Breakdown:** CRITICAL={counts.get('CRITICAL', 0)}, "
            f"HIGH={counts.get('HIGH', 0)}, MEDIUM={counts.get('MEDIUM', 0)}, LOW={counts.get('LOW', 0)}"
        ),
        "",
    ]

    if not findings:
        lines.append("No security findings detected.")
        return "\n".join(lines) + "\n"

    lines.extend(
        [
            "| Severity | Category | Location | Finding | Remediation |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for item in findings:
        loc = f"`{item.get('file', '?')}:{item.get('line', 1)}`"
        msg = str(item.get("message", "")).replace("|", "\\|")
        rem = str(item.get("remediation", "")).replace("|", "\\|")
        lines.append(f"| **{item.get('severity', 'LOW')}** | {item.get('category', '')} | {loc} | {msg} | {rem} |")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Format security audit JSON into Markdown or JSON.")
    parser.add_argument("input_json", type=Path, help="Path to audit_repo.py JSON output")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()

    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    if args.format == "json":
        print(json.dumps(data, indent=2))
    else:
        print(render_markdown(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
