"""Unit tests for tech-spec-synthesizer templates and Mermaid validator."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[2] / "skills" / "public" / "tech-spec-synthesizer"
if str(SKILL_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(SKILL_DIR / "scripts"))

from check_mermaid import validate_mermaid_markdown  # noqa: E402


class TestTechSpecSynthesizer(unittest.TestCase):
    """Validate bundled templates and Mermaid syntax checker."""

    def test_templates_pass_mermaid_validation(self) -> None:
        for template_name in ("adr_template.md", "system_design_template.md"):
            content = (SKILL_DIR / "templates" / template_name).read_text(encoding="utf-8")
            issues = validate_mermaid_markdown(content)
            self.assertEqual(issues, [], f"{template_name} should have valid Mermaid blocks")

    def test_invalid_mermaid_is_flagged(self) -> None:
        bad_md = "```mermaid\nunknownDiagram\n  A[unclosed --> B\n```"
        issues = validate_mermaid_markdown(bad_md)
        self.assertGreaterEqual(len(issues), 2)


if __name__ == "__main__":
    unittest.main()
