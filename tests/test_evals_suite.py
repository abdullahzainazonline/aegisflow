"""Unit tests for AegisFlow deterministic graders and dry-run benchmark runner."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent.parent / "evals"
if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))

from config import DEFAULT_DATASET_PATH  # noqa: E402
from graders import grade_task_output  # noqa: E402
from reporter import render_markdown_report  # noqa: E402
from run_benchmarks import run_benchmark  # noqa: E402


class TestEvalsSuite(unittest.TestCase):
    """Verify deterministic graders and 20-task dry-run benchmark execution."""

    def test_dry_run_passes_all_20_golden_tasks(self) -> None:
        results = run_benchmark(DEFAULT_DATASET_PATH, dry_run=True)
        self.assertEqual(results["total_tasks"], 20)
        self.assertEqual(results["passed_tasks"], 20)
        self.assertEqual(results["pass_rate"], 1.0)
        md = render_markdown_report(results)
        self.assertIn("# AegisFlow Benchmark Report", md)
        self.assertIn("`security_audit`", md)

    def test_grader_flags_invalid_json_and_missing_mermaid(self) -> None:
        bad_json = grade_task_output({"id": "j1", "expected_format": "json"}, "{not-json")
        self.assertFalse(bad_json.passed)

        bad_md = grade_task_output(
            {"id": "m1", "expected_format": "markdown", "required_sections": ["Context"], "require_mermaid": True},
            "## Context\nNo diagram here.",
        )
        self.assertFalse(bad_md.passed)


if __name__ == "__main__":
    unittest.main()
