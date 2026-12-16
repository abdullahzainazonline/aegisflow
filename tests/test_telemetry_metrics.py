"""Unit tests for the AegisFlow telemetry metrics collector."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

HARNESS_SRC = Path(__file__).resolve().parent.parent / "backend" / "packages" / "harness"
if str(HARNESS_SRC) not in sys.path:
    sys.path.insert(0, str(HARNESS_SRC))

from deerflow.telemetry.metrics import TelemetryCollector, get_telemetry_collector  # noqa: E402


class TestTelemetryCollector(unittest.TestCase):
    """Validate node/subagent latency aggregation and token counters."""

    def setUp(self) -> None:
        self.collector = TelemetryCollector()

    def test_node_latency_aggregation(self) -> None:
        self.collector.record_node_latency("planner", 10.0)
        self.collector.record_node_latency("planner", 30.0)
        self.collector.record_node_latency("sandbox", 50.0)

        summary = self.collector.get_summary()
        planner = summary["nodes"]["planner"]
        self.assertEqual(planner["count"], 2)
        self.assertEqual(planner["total_ms"], 40.0)
        self.assertEqual(planner["avg_ms"], 20.0)
        self.assertEqual(planner["min_ms"], 10.0)
        self.assertEqual(planner["max_ms"], 30.0)
        self.assertEqual(summary["totals"]["node_invocations"], 3)

    def test_subagent_and_token_counters(self) -> None:
        self.collector.record_subagent_latency("security-auditor", 125.5)
        self.collector.record_tokens("planner-fast", input_tokens=400, output_tokens=150)
        self.collector.record_tokens("planner-fast", input_tokens=200, output_tokens=50)
        self.collector.record_tokens("coder-reasoner", input_tokens=1000, output_tokens=500)

        summary = self.collector.get_summary()
        self.assertEqual(summary["subagents"]["security-auditor"]["count"], 1)
        self.assertEqual(summary["tokens_by_tier"]["planner-fast"]["calls"], 2)
        self.assertEqual(summary["tokens_by_tier"]["planner-fast"]["total_tokens"], 800)
        self.assertEqual(summary["totals"]["input_tokens"], 1600)
        self.assertEqual(summary["totals"]["output_tokens"], 700)
        self.assertEqual(summary["totals"]["total_tokens"], 2300)

    def test_reset_and_singleton(self) -> None:
        self.collector.record_node_latency("memory", 12.0)
        self.collector.reset()
        summary = self.collector.get_summary()
        self.assertEqual(summary["totals"]["node_invocations"], 0)
        self.assertIs(get_telemetry_collector(), get_telemetry_collector())


if __name__ == "__main__":
    unittest.main()
