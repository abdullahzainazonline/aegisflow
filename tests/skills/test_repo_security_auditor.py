"""Unit tests for the repo-security-auditor skill scripts."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "skills" / "public" / "repo-security-auditor" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from audit_repo import audit_repository, redact_secret  # noqa: E402
from format_report import render_markdown  # noqa: E402


class TestRepoSecurityAuditor(unittest.TestCase):
    """Verify secret scanning, dependency checks, and Markdown reporting."""

    def test_detects_secrets_and_unpinned_dependencies(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            (root / "app.py").write_text(
                'OPENAI_KEY = "sk-proj1234567890abcdefghijklmnop"\n',
                encoding="utf-8",
            )
            (root / "requirements.txt").write_text("requests\nfastapi==0.115.0\n", encoding="utf-8")
            (root / "package.json").write_text('{"dependencies": {"lodash": "*"}}', encoding="utf-8")

            report = audit_repository(root)
            self.assertGreaterEqual(report["total_findings"], 3)
            categories = {f["category"] for f in report["findings"]}
            self.assertIn("secret", categories)
            self.assertIn("dependency", categories)

            md = render_markdown(report)
            self.assertIn("# AegisFlow Security Audit Report", md)
            self.assertIn("****", md)
            self.assertNotIn("sk-proj1234567890abcdefghijklmnop", md)

    def test_redact_secret_masks_middle(self) -> None:
        self.assertEqual(redact_secret("short"), "****")
        self.assertEqual(redact_secret("AKIAIOSFODNN7EXAMPLE"), "AKIA****MPLE")


if __name__ == "__main__":
    unittest.main()
