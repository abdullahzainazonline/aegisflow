"""End-to-end release integrity test for AegisFlow v1.0.0."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_release import REPO_ROOT, REQUIRED_FILES  # noqa: E402


class TestReleaseIntegrity(unittest.TestCase):
    """Confirm all required release files and manifest metadata are present."""

    def test_required_release_files_exist(self) -> None:
        for rel in REQUIRED_FILES:
            self.assertTrue((REPO_ROOT / rel).exists(), f"Missing release file: {rel}")

    def test_manifest_has_expected_modules(self) -> None:
        manifest = json.loads((REPO_ROOT / "aegisflow.manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "AegisFlow")
        for key in ("harness", "gateway", "frontend", "skills", "mcp_servers", "evals", "scripts"):
            self.assertIn(key, manifest["modules"])


if __name__ == "__main__":
    unittest.main()
