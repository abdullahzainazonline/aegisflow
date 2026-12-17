"""Structural and export verification tests for AegisFlow frontend components."""

from __future__ import annotations

import unittest
from pathlib import Path

FRONTEND_SRC = Path(__file__).resolve().parent.parent / "frontend" / "src"

NEW_COMPONENTS = [
    ("components/workspace/agent-telemetry-pill.tsx", "export function AgentTelemetryPill"),
    ("components/workspace/domain-skill-starter-cards.tsx", "export function DomainSkillStarterCards"),
    ("components/workspace/artifact-inspector-toolbar.tsx", "export function ArtifactInspectorToolbar"),
    ("components/workspace/subagent-execution-badge.tsx", "export function SubagentExecutionBadge"),
    ("hooks/useWorkspaceShortcuts.ts", "export function useWorkspaceShortcuts"),
]


class TestFrontendComponents(unittest.TestCase):
    """Verify AegisFlow UI components, client directives, and barrel exports."""

    def test_components_have_client_directive_and_exports(self) -> None:
        for rel_path, expected_export in NEW_COMPONENTS:
            file_path = FRONTEND_SRC / rel_path
            self.assertTrue(file_path.exists(), f"Missing frontend file: {rel_path}")
            text = file_path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith('"use client";'), f"{rel_path} must start with 'use client'")
            self.assertIn(expected_export, text, f"{rel_path} missing `{expected_export}`")

    def test_barrel_index_exports_all_components(self) -> None:
        index_path = FRONTEND_SRC / "components" / "workspace" / "aegis-index.ts"
        text = index_path.read_text(encoding="utf-8")
        for symbol in (
            "AgentTelemetryPill",
            "DomainSkillStarterCards",
            "ArtifactInspectorToolbar",
            "SubagentExecutionBadge",
            "useWorkspaceShortcuts",
        ):
            self.assertIn(symbol, text)


if __name__ == "__main__":
    unittest.main()
