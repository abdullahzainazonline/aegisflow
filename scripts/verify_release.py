#!/usr/bin/env python3
"""Release verification script checking required docs, skills, evals, and unit tests."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "aegisflow.manifest.json",
    "config.example.yaml",
    "extensions_config.example.json",
    "docs/AEGISFLOW_ARCHITECTURE.md",
    "docs/CUSTOM_SKILLS_GUIDE.md",
    "docs/MCP_AND_ROUTING.md",
    "evals/datasets/golden_tasks.json",
    "evals/results/baseline_benchmark.md",
    ".github/workflows/backend-ci.yml",
    ".github/workflows/frontend-ci.yml",
    ".github/workflows/agent-evals-ci.yml",
]


def main() -> int:
    missing = [rel for rel in REQUIRED_FILES if not (REPO_ROOT / rel).exists()]
    if missing:
        print("Missing required release files:")
        for rel in missing:
            print(f"  - {rel}")
        return 1

    print(f"[PASS] All {len(REQUIRED_FILES)} required release artifacts present.")

    test_files = [
        "tests/test_aegisflow_config.py",
        "tests/test_telemetry_metrics.py",
        "tests/test_skill_registry.py",
        "tests/test_aegis_workspace_mcp.py",
        "tests/test_complexity_router.py",
        "tests/test_memory_compactor.py",
        "tests/test_batch_runner.py",
        "tests/test_frontend_components.py",
        "tests/test_evals_suite.py",
        "tests/skills/test_repo_security_auditor.py",
        "tests/skills/test_api_contract_validator.py",
        "tests/skills/test_tech_spec_synthesizer.py",
        "tests/skills/test_incident_analyzer.py",
    ]
    cmd = [sys.executable, "-m", "unittest", *test_files]
    proc = subprocess.run(cmd, cwd=REPO_ROOT)
    if proc.returncode != 0:
        return proc.returncode

    print("[PASS] AegisFlow release verification succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
