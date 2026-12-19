"""Unit tests for AegisFlow latency- and policy-aware routing overrides."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

POLICY_PATH = (
    Path(__file__).resolve().parent.parent
    / "backend"
    / "packages"
    / "harness"
    / "deerflow"
    / "models"
    / "routing_policy.py"
)
_spec = importlib.util.spec_from_file_location("aegis_routing_policy", POLICY_PATH)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
sys.modules["aegis_routing_policy"] = _mod
_spec.loader.exec_module(_mod)


class TestRoutingPolicy(unittest.TestCase):
    """Verify explicit preference, low-latency, and p95 SLA overrides."""

    def test_explicit_preference_wins(self) -> None:
        res = _mod.apply_routing_policy("planner-fast", preferred_tier="coder-reasoner")
        self.assertEqual(res.tier, "coder-reasoner")
        self.assertTrue(res.overridden)

    def test_sla_breach_downgrades_coder_reasoner(self) -> None:
        res = _mod.apply_routing_policy("coder-reasoner", p95_latency_ms=3200.0, p95_ceiling_ms=2500.0)
        self.assertEqual(res.tier, "planner-fast")
        self.assertTrue(res.overridden)

    def test_no_override_when_within_sla(self) -> None:
        res = _mod.apply_routing_policy("coder-reasoner", p95_latency_ms=1200.0, p95_ceiling_ms=2500.0)
        self.assertEqual(res.tier, "coder-reasoner")
        self.assertFalse(res.overridden)


if __name__ == "__main__":
    unittest.main()
