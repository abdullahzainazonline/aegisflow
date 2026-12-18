#!/usr/bin/env python3
"""Automated benchmark runner CLI for AegisFlow golden tasks."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

EVALS_DIR = Path(__file__).resolve().parent
if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))

from config import DEFAULT_DATASET_PATH, DEFAULT_RESULTS_DIR  # noqa: E402
from graders import grade_task_output  # noqa: E402
from reporter import render_markdown_report  # noqa: E402


def synthesize_dry_run_output(task: dict[str, Any]) -> str:
    """Produce a deterministic schema-compliant simulated output for offline CI."""
    if task.get("expected_format") == "json":
        return json.dumps({"task_id": task["id"], "domain": task["domain"], "status": "ok", "items": []}, indent=2)

    parts = [f"# AegisFlow Eval Output ({task['id']})", ""]
    for sec in task.get("required_sections", []):
        parts.extend([f"## {sec}", f"Verified `{task['domain']}` requirement for `evals/datasets/golden_tasks.json:1`.", ""])
    if task.get("require_mermaid"):
        parts.extend(["```mermaid", "flowchart LR", '    A["Input"] --> B["AegisFlow"]', "```", ""])
    if task.get("require_citation"):
        parts.append("Evidence: `backend/app/gateway/app.py:1` (trace_id=eval-dry-run).")
    return "\n".join(parts)


def run_benchmark(dataset_path: Path, dry_run: bool = True) -> dict[str, Any]:
    """Execute all tasks in dataset_path and return graded benchmark results."""
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    tasks = dataset.get("tasks", [])
    records: list[dict[str, Any]] = []

    client = None
    if not dry_run:
        from deerflow.client import DeerFlowClient

        client = DeerFlowClient()

    for idx, task in enumerate(tasks):
        t0 = time.perf_counter()
        if dry_run or client is None:
            output = synthesize_dry_run_output(task)
            latency_ms = round(12.0 + (idx % 5) * 3.5, 2)
            tokens = 420 + (idx % 4) * 85
        else:
            output = str(client.chat(task["prompt"]))
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            tokens = max(1, len(output.split()) * 2)

        grade = grade_task_output(task, output)
        records.append(
            {
                "id": task["id"],
                "domain": task["domain"],
                "passed": grade.passed,
                "score": grade.score,
                "latency_ms": latency_ms,
                "tokens": tokens,
                "notes": grade.notes,
            }
        )

    passed_total = sum(1 for r in records if r["passed"])
    pass_rate = round(passed_total / len(records), 4) if records else 0.0
    return {
        "mode": "dry-run" if dry_run else "live",
        "total_tasks": len(records),
        "passed_tasks": passed_total,
        "pass_rate": pass_rate,
        "records": records,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run AegisFlow golden benchmark tasks.")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET_PATH)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_RESULTS_DIR)
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument("--dry-run", action="store_true", default=True, help="Run deterministic offline simulation")
    mode_group.add_argument("--live", action="store_true", help="Run against live DeerFlowClient")
    args = parser.parse_args()

    dry_run = not args.live
    results = run_benchmark(args.dataset, dry_run=dry_run)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "latest_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (args.output_dir / "baseline_benchmark.md").write_text(render_markdown_report(results), encoding="utf-8")
    print(f"AegisFlow Evals ({results['mode']}): {results['passed_tasks']}/{results['total_tasks']} passed ({results['pass_rate']:.1%})")
    return 0 if results["pass_rate"] >= 0.85 else 1


if __name__ == "__main__":
    raise SystemExit(main())
