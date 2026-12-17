"""Unit tests for AegisFlow ComplexityRouter scoring and budget fallback."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROUTER_PATH = (
    Path(__file__).resolve().parent.parent
    / "backend"
    / "packages"
    / "harness"
    / "deerflow"
    / "models"
    / "complexity_router.py"
)
_spec = importlib.util.spec_from_file_location("aegis_complexity_router", ROUTER_PATH)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
sys.modules["aegis_complexity_router"] = _mod
_spec.loader.exec_module(_mod)

ComplexityRouter = _mod.ComplexityRouter


class TestComplexityRouter(unittest.TestCase):
    """Verify prompt scoring, tier selection, and budget-aware fallback."""

    def setUp(self) -> None:
        self.router = ComplexityRouter()

    def test_routes_simple_prompt_to_planner_fast(self) -> None:
        decision = self.router.route("List the files in the repository.")
        self.assertEqual(decision.tier, "planner-fast")
        self.assertFalse(decision.downgraded)

    def test_routes_deep_engineering_prompt_to_coder_reasoner(self) -> None:
        prompt = (
            "Audit the concurrency architecture for security vulnerabilities and refactor "
            "the OpenAPI validation pipeline:\n```python\ndef handle(): pass\n```"
        )
        decision = self.router.route(prompt)
        self.assertEqual(decision.tier, "coder-reasoner")
        self.assertGreaterEqual(decision.score, 0.45)

    def test_routes_visual_prompt_to_vision_analyst(self) -> None:
        decision = self.router.route("Inspect this screenshot of the UI layout.", has_images=True)
        self.assertEqual(decision.tier, "vision-analyst")

    def test_budget_fallback_downgrades_to_planner_fast(self) -> None:
        prompt = "Refactor architecture security audit concurrency algorithm implementation"
        decision = self.router.route(prompt, tokens_used=180_000, token_budget_limit=200_000)
        self.assertEqual(decision.tier, "planner-fast")
        self.assertTrue(decision.downgraded)


if __name__ == "__main__":
    unittest.main()
