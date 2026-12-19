"""Unit tests for AegisFlow telemetry cost estimation and SLA percentile tracking."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

TELEMETRY_DIR = (
    Path(__file__).resolve().parent.parent / "backend" / "packages" / "harness" / "deerflow" / "telemetry"
)


def _load(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, TELEMETRY_DIR / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


cost_mod = _load("aegis_telemetry_cost", "cost.py")
sla_mod = _load("aegis_telemetry_sla", "sla.py")


class TestTelemetryCostAndSLA(unittest.TestCase):
    """Verify USD cost estimates and p50/p95/p99 SLA checks."""

    def test_cost_estimation_per_tier(self) -> None:
        summary = {
            "tokens_by_tier": {
                "planner-fast": {"input_tokens": 1_000_000, "output_tokens": 1_000_000},
                "coder-reasoner": {"input_tokens": 500_000, "output_tokens": 200_000},
            }
        }
        breakdown = cost_mod.estimate_summary_cost(summary)
        self.assertEqual(breakdown.currency, "USD")
        self.assertAlmostEqual(breakdown.by_tier["planner-fast"], 0.75, places=4)
        self.assertAlmostEqual(breakdown.by_tier["coder-reasoner"], 3.25, places=4)
        self.assertAlmostEqual(breakdown.total_usd, 4.00, places=4)

    def test_sla_tracker_percentiles(self) -> None:
        tracker = sla_mod.SLATracker()
        for ms in range(10, 110, 10):
            tracker.record("planner", float(ms))
        stats = tracker.percentiles("planner")
        self.assertEqual(stats["count"], 10)
        self.assertEqual(stats["p50_ms"], 50.0)
        self.assertEqual(stats["p95_ms"], 100.0)
        self.assertTrue(tracker.check_sla("planner", 120.0))
        self.assertFalse(tracker.check_sla("planner", 80.0))


if __name__ == "__main__":
    unittest.main()
