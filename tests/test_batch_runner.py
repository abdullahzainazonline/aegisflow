"""Mock integration tests for AegisFlow BatchRunner."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

RUNNER_PATH = (
    Path(__file__).resolve().parent.parent
    / "backend"
    / "packages"
    / "harness"
    / "deerflow"
    / "client"
    / "batch_runner.py"
)
_spec = importlib.util.spec_from_file_location("aegis_batch_runner", RUNNER_PATH)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
sys.modules["aegis_batch_runner"] = _mod
_spec.loader.exec_module(_mod)

BatchRunner = _mod.BatchRunner
BatchTask = _mod.BatchTask


class _MockClient:
    def chat(self, prompt: str) -> str:
        if "fail" in prompt:
            raise RuntimeError("Simulated provider timeout")
        return f"OK:{prompt}"


class TestBatchRunner(unittest.TestCase):
    """Verify concurrent execution ordering and partial-failure isolation."""

    def test_run_batch_preserves_order_and_captures_errors(self) -> None:
        runner = BatchRunner(_MockClient(), max_workers=2)
        tasks = [
            BatchTask(task_id="t1", prompt="audit repo"),
            BatchTask(task_id="t2", prompt="force fail"),
            BatchTask(task_id="t3", prompt="validate openapi"),
        ]
        results = runner.run_batch(tasks)
        self.assertEqual([r.task_id for r in results], ["t1", "t2", "t3"])
        self.assertTrue(results[0].success)
        self.assertEqual(results[0].output, "OK:audit repo")
        self.assertFalse(results[1].success)
        self.assertIn("Simulated provider timeout", results[1].error or "")
        self.assertTrue(results[2].success)


if __name__ == "__main__":
    unittest.main()
