"""Markdown and JSON benchmark report generator for AegisFlow evals."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


def render_markdown_report(results: dict[str, Any]) -> str:
    """Render a domain-grouped Markdown benchmark report."""
    records = results.get("records", [])
    by_domain: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        by_domain[str(rec.get("domain", "unknown"))].append(rec)

    lines = [
        "# AegisFlow Benchmark Report",
        "",
        f"- **Mode:** `{results.get('mode', 'dry-run')}`",
        f"- **Overall Pass Rate:** {results.get('passed_tasks', 0)}/{results.get('total_tasks', 0)} ({results.get('pass_rate', 0.0):.1%})",
        "",
        "| Domain | Tasks | Passed | Pass Rate | Avg Latency (ms) | Avg Tokens |",
        "| --- | --- | --- | --- | --- | --- |",
    ]

    for domain in sorted(by_domain):
        items = by_domain[domain]
        total = len(items)
        passed = sum(1 for i in items if i.get("passed"))
        rate = passed / total if total else 0.0
        avg_lat = sum(float(i.get("latency_ms", 0.0)) for i in items) / total if total else 0.0
        avg_tok = sum(int(i.get("tokens", 0)) for i in items) / total if total else 0.0
        lines.append(f"| `{domain}` | {total} | {passed} | {rate:.1%} | {avg_lat:.1f} | {avg_tok:.0f} |")

    return "\n".join(lines) + "\n"
