#!/usr/bin/env python3
"""Static safety analyzer for SQL database migration files."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

RULES: list[tuple[str, str, re.Pattern[str], str]] = [
    (
        "CRITICAL",
        "destructive-drop",
        re.compile(r"\bDROP\s+(?:TABLE|DATABASE|SCHEMA)\b", re.IGNORECASE),
        "Verify backups and use expand-and-contract before dropping objects.",
    ),
    (
        "HIGH",
        "drop-column",
        re.compile(r"\bALTER\s+TABLE\b.*\bDROP\s+COLUMN\b", re.IGNORECASE),
        "Stop reading/writing the column in app code first, then drop in a follow-up migration.",
    ),
    (
        "CRITICAL",
        "truncate-table",
        re.compile(r"\bTRUNCATE\s+(?:TABLE\s+)?\w+", re.IGNORECASE),
        "Avoid TRUNCATE in automated migrations; prefer explicit batched cleanup.",
    ),
    (
        "HIGH",
        "unbounded-delete",
        re.compile(r"^\s*DELETE\s+FROM\s+\w+\s*;", re.IGNORECASE),
        "Add a WHERE clause or confirm full-table deletion is intentional.",
    ),
    (
        "MEDIUM",
        "non-concurrent-index",
        re.compile(r"\bCREATE\s+(?:UNIQUE\s+)?INDEX\b(?!\s+CONCURRENTLY)", re.IGNORECASE),
        "Consider `CREATE INDEX CONCURRENTLY` on PostgreSQL to avoid write locks.",
    ),
    (
        "MEDIUM",
        "not-null-no-default",
        re.compile(r"\bADD\s+COLUMN\b(?!.*\bDEFAULT\b).*\bNOT\s+NULL\b", re.IGNORECASE),
        "Add nullable column first, backfill in batches, then apply NOT NULL constraint.",
    ),
]


@dataclass(frozen=True)
class SqlFinding:
    severity: str
    rule: str
    file: str
    line: int
    snippet: str
    remediation: str


def audit_sql_text(sql_text: str, filename: str = "migration.sql") -> list[SqlFinding]:
    """Inspect SQL migration text line-by-line and return matching safety findings."""
    findings: list[SqlFinding] = []
    for line_no, raw_line in enumerate(sql_text.splitlines(), start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        for severity, rule, pattern, remediation in RULES:
            if pattern.search(stripped):
                findings.append(
                    SqlFinding(
                        severity=severity,
                        rule=rule,
                        file=filename,
                        line=line_no,
                        snippet=stripped[:120],
                        remediation=remediation,
                    )
                )
    return findings


def audit_path(target: Path) -> dict[str, object]:
    """Audit a single SQL file or all .sql files in a directory."""
    findings: list[SqlFinding] = []
    files = [target] if target.is_file() else sorted(target.rglob("*.sql"))
    for sql_file in files:
        content = sql_file.read_text(encoding="utf-8", errors="ignore")
        findings.extend(audit_sql_text(content, filename=sql_file.name))

    rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    findings.sort(key=lambda item: (rank.get(item.severity, 99), item.file, item.line))
    return {
        "target": str(target),
        "total_findings": len(findings),
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit SQL migration files for risky DDL/DML.")
    parser.add_argument("target", type=Path, help="SQL file or directory of .sql files")
    args = parser.parse_args()
    print(json.dumps(audit_path(args.target), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
