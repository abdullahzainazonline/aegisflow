"""Unit tests for AegisFlow memory compactor and category weighting."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

COMPACTOR_PATH = (
    Path(__file__).resolve().parent.parent
    / "backend"
    / "packages"
    / "harness"
    / "deerflow"
    / "memory"
    / "compactor.py"
)
_spec = importlib.util.spec_from_file_location("aegis_memory_compactor", COMPACTOR_PATH)
assert _spec and _spec.loader
_mod = importlib.util.module_from_spec(_spec)
sys.modules["aegis_memory_compactor"] = _mod
_spec.loader.exec_module(_mod)

compact_memory_entries = _mod.compact_memory_entries


class TestMemoryCompactor(unittest.TestCase):
    """Verify confidence pruning, deduplication, and category-weighted ranking."""

    def test_prunes_low_confidence_and_deduplicates(self) -> None:
        entries = [
            {"content": "Use strict OpenAPI 3.1 validation", "category": "architecture", "confidence": 0.8},
            {"content": "  use   strict openapi 3.1 validation ", "category": "preference", "confidence": 0.6},
            {"content": "Temporary scratch note", "category": "ephemeral", "confidence": 0.4},
            {"content": "Never commit API keys", "category": "security_policy", "confidence": 0.9},
        ]
        compacted, stats = compact_memory_entries(entries, min_confidence=0.45)

        self.assertEqual(stats.input_count, 4)
        self.assertEqual(stats.pruned_low_confidence, 1)
        self.assertEqual(stats.deduplicated, 1)
        self.assertEqual(stats.output_count, 2)
        self.assertEqual(compacted[0]["category"], "security_policy")


if __name__ == "__main__":
    unittest.main()
