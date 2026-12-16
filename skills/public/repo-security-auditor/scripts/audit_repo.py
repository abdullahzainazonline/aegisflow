#!/usr/bin/env python3
"""Deterministic dependency and secret scanner for AegisFlow repo-security-auditor."""

from __future__ import annotations

import argparse
import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", ".next", "dist", "build"}

SECRET_PATTERNS: list[tuple[str, str, re.Pattern[str]]] = [
    ("CRITICAL", "Private Key Header", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("CRITICAL", "AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("HIGH", "OpenAI-style API Key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("HIGH", "GitHub Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("HIGH", "Google API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
]

ASSIGNMENT_RE = re.compile(
    r"""(?i)\b(?:api_key|secret_key|access_token|auth_token|password|private_key)\b\s*[:=]\s*["']([^"'\s]{12,})["']"""
)


@dataclass(frozen=True)
class Finding:
    severity: str
    category: str
    file: str
    line: int
    message: str
    remediation: str


def shannon_entropy(value: str) -> float:
    """Compute Shannon entropy in bits per character."""
    if not value:
        return 0.0
    counts = {ch: value.count(ch) for ch in set(value)}
    length = len(value)
    return -sum((c / length) * math.log2(c / length) for c in counts.values())


def redact_secret(raw: str) -> str:
    """Redact middle characters of a potential secret."""
    if len(raw) <= 8:
        return "****"
    return f"{raw[:4]}****{raw[-4:]}"


def scan_file_for_secrets(file_path: Path, root: Path) -> list[Finding]:
    """Scan a text file line-by-line for known secret patterns and high-entropy assignments."""
    findings: list[Finding] = []
    try:
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return findings

    rel = file_path.relative_to(root).as_posix()
    for idx, line in enumerate(lines, start=1):
        for severity, label, pattern in SECRET_PATTERNS:
            match = pattern.search(line)
            if match:
                findings.append(
                    Finding(
                        severity=severity,
                        category="secret",
                        file=rel,
                        line=idx,
                        message=f"Detected {label} ({redact_secret(match.group(0))})",
                        remediation="Remove hardcoded secret from source and load via environment variable.",
                    )
                )
        assign = ASSIGNMENT_RE.search(line)
        if assign:
            val = assign.group(1)
            if not val.startswith(("$", "<", "your-", "example")) and shannon_entropy(val) >= 3.2:
                findings.append(
                    Finding(
                        severity="MEDIUM",
                        category="high-entropy-secret",
                        file=rel,
                        line=idx,
                        message=f"High-entropy credential assignment ({redact_secret(val)})",
                        remediation="Move credential to `.env` or secret manager.",
                    )
                )
    return findings


def scan_dependencies(root: Path) -> list[Finding]:
    """Check requirements.txt, pyproject.toml, and package.json for unpinned or wildcard versions."""
    findings: list[Finding] = []

    req_file = root / "requirements.txt"
    if req_file.exists():
        for idx, raw_line in enumerate(req_file.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "==" not in line and "@" not in line:
                findings.append(
                    Finding(
                        severity="LOW",
                        category="dependency",
                        file="requirements.txt",
                        line=idx,
                        message=f"Unpinned Python dependency: `{line}`",
                        remediation="Pin exact version with `==` for reproducible builds.",
                    )
                )

    pkg_file = root / "package.json"
    if pkg_file.exists():
        try:
            pkg = json.loads(pkg_file.read_text(encoding="utf-8"))
            for section in ("dependencies", "devDependencies"):
                for name, version in pkg.get(section, {}).items():
                    if str(version).strip() in ("*", "latest"):
                        findings.append(
                            Finding(
                                severity="MEDIUM",
                                category="dependency",
                                file="package.json",
                                line=1,
                                message=f"Wildcard npm dependency `{name}: {version}` in {section}",
                                remediation="Pin a specific semver range instead of `*` or `latest`.",
                            )
                        )
        except json.JSONDecodeError:
            pass

    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        text = pyproject.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"""["'][A-Za-z0-9_.\-]+(?:\[[^\]]+\])?["']\s*,""", text):
            findings.append(
                Finding(
                    severity="LOW",
                    category="dependency",
                    file="pyproject.toml",
                    line=1,
                    message="Detected unversioned dependency specifier in pyproject.toml",
                    remediation="Add minimum/compatible version bounds (e.g. `>=1.0,<2.0`).",
                )
            )

    return findings


def audit_repository(target_dir: Path) -> dict[str, object]:
    """Run secret and dependency scans across target_dir."""
    root = target_dir.resolve()
    findings: list[Finding] = []

    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() not in {".png", ".jpg", ".woff2", ".pdf", ".zip"}:
            findings.extend(scan_file_for_secrets(path, root))

    findings.extend(scan_dependencies(root))

    severity_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    findings.sort(key=lambda item: (severity_rank.get(item.severity, 99), item.file, item.line))

    return {
        "target": str(root),
        "total_findings": len(findings),
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit repository for secrets and dependency risks.")
    parser.add_argument("target_dir", type=Path, help="Repository directory to scan")
    parser.add_argument("--output", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    result = audit_repository(args.target_dir)
    payload = json.dumps(result, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
