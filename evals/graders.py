"""Deterministic structural and schema graders for AegisFlow benchmark outputs."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

MERMAID_BLOCK_RE = re.compile(r"```mermaid\s*\n(.*?)```", re.DOTALL)
CITATION_RE = re.compile(r"(?:`[^`]+\.[a-z0-9]{1,5}(?::\d+)?`|\[[^\]]+\]\([^)]+\)|trace_id=[A-Za-z0-9\-_]+)")


@dataclass(frozen=True)
class GradeResult:
    task_id: str
    passed: bool
    score: float
    checks: dict[str, bool]
    notes: list[str]


def check_json_valid(output: str) -> bool:
    """Return True if output is valid JSON."""
    try:
        json.loads(output)
        return True
    except json.JSONDecodeError:
        return False


def check_markdown_sections(output: str, required_sections: list[str]) -> tuple[bool, list[str]]:
    """Verify all required Markdown headings/sections are present."""
    lowered = output.lower()
    missing = [sec for sec in required_sections if sec.lower() not in lowered]
    return not missing, missing


def check_mermaid_valid(output: str) -> bool:
    """Verify at least one non-empty, delimiter-balanced Mermaid block exists."""
    blocks = MERMAID_BLOCK_RE.findall(output)
    if not blocks:
        return False
    for block in blocks:
        if not block.strip():
            return False
        for o, c in (("[", "]"), ("(", ")"), ("{", "}")):
            if block.count(o) != block.count(c):
                return False
    return True


def check_citations_present(output: str) -> bool:
    """Verify output includes at least one file/line reference, link, or trace citation."""
    return bool(CITATION_RE.search(output))


def grade_task_output(task: dict[str, Any], output: str) -> GradeResult:
    """Grade a single model/dry-run output against the task's deterministic rubric."""
    checks: dict[str, bool] = {}
    notes: list[str] = []

    expected_format = task.get("expected_format", "markdown")
    if expected_format == "json":
        ok_json = check_json_valid(output)
        checks["json_valid"] = ok_json
        if not ok_json:
            notes.append("Output is not valid JSON")
    else:
        req_sections = task.get("required_sections", [])
        ok_sec, missing = check_markdown_sections(output, req_sections)
        checks["required_sections"] = ok_sec
        if not ok_sec:
            notes.append(f"Missing sections: {', '.join(missing)}")

    if task.get("require_mermaid"):
        ok_mermaid = check_mermaid_valid(output)
        checks["mermaid_valid"] = ok_mermaid
        if not ok_mermaid:
            notes.append("Missing or unbalanced Mermaid diagram")

    if task.get("require_citation"):
        ok_cite = check_citations_present(output)
        checks["citations_present"] = ok_cite
        if not ok_cite:
            notes.append("Missing file/link/trace citations")

    total = len(checks)
    passed_count = sum(1 for v in checks.values() if v)
    score = round(passed_count / total, 4) if total else 1.0
    return GradeResult(
        task_id=str(task["id"]),
        passed=all(checks.values()),
        score=score,
        checks=checks,
        notes=notes,
    )
