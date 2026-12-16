"""Unit tests for AegisFlow configuration schema validation."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestAegisFlowConfig(unittest.TestCase):
    """Verify config.example.yaml and extensions_config.example.json structure."""

    def test_config_example_yaml_parses_and_has_tiered_models(self) -> None:
        config_path = REPO_ROOT / "config.example.yaml"
        self.assertTrue(config_path.exists(), "config.example.yaml must exist")

        data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
        self.assertIn("config_version", data)
        self.assertIn("models", data)

        model_names = {entry["name"] for entry in data["models"]}
        for expected in ("planner-fast", "coder-reasoner", "vision-analyst"):
            self.assertIn(expected, model_names)

        for entry in data["models"]:
            self.assertIn("pricing", entry)
            self.assertEqual(entry["pricing"]["currency"], "USD")
            self.assertGreater(entry["context_window"], 0)

    def test_loop_detection_and_summarization_tuned(self) -> None:
        data = yaml.safe_load((REPO_ROOT / "config.example.yaml").read_text(encoding="utf-8"))
        loop_cfg = data["loop_detection"]
        self.assertTrue(loop_cfg["enabled"])
        self.assertEqual(loop_cfg["hard_limit"], 4)
        self.assertEqual(loop_cfg["window_size"], 16)

        summ_cfg = data["summarization"]
        self.assertTrue(summ_cfg["enabled"])
        self.assertEqual(summ_cfg["trigger"][0]["value"], 28000)

    def test_extensions_config_example_has_default_skills(self) -> None:
        ext_path = REPO_ROOT / "extensions_config.example.json"
        data = json.loads(ext_path.read_text(encoding="utf-8"))
        self.assertIn("skills", data)
        for skill_name in (
            "repo-security-auditor",
            "api-contract-validator",
            "tech-spec-synthesizer",
            "incident-root-cause-analyzer",
        ):
            self.assertTrue(data["skills"][skill_name]["enabled"])


if __name__ == "__main__":
    unittest.main()
