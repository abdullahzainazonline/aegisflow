"""Skill package integrity tests for AegisFlow custom domain skills."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSPECTOR_PATH = REPO_ROOT / "backend" / "packages" / "harness" / "deerflow" / "skills" / "inspector.py"

_spec = importlib.util.spec_from_file_location("aegis_skill_inspector", INSPECTOR_PATH)
assert _spec and _spec.loader
_inspector = importlib.util.module_from_spec(_spec)
sys.modules["aegis_skill_inspector"] = _inspector
_spec.loader.exec_module(_inspector)

AEGIS_DOMAIN_SKILLS = {
    "repo-security-auditor",
    "api-contract-validator",
    "tech-spec-synthesizer",
    "incident-root-cause-analyzer",
}


class TestSkillRegistry(unittest.TestCase):
    """Verify all AegisFlow domain skills pass frontmatter and script-path checks."""

    def test_aegisflow_domain_skills_are_valid(self) -> None:
        skills_root = REPO_ROOT / "skills" / "public"
        results = _inspector.inspect_all_skills(skills_root, only_names=AEGIS_DOMAIN_SKILLS)
        self.assertEqual({r.name for r in results}, AEGIS_DOMAIN_SKILLS)
        for result in results:
            self.assertTrue(result.valid, f"Skill {result.name} failed checks: {result.errors}")


if __name__ == "__main__":
    unittest.main()
