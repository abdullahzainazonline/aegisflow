---
name: repo-security-auditor
description: Audit repositories inside the sandbox for hardcoded secrets, high-entropy tokens, insecure dependency pins, and risky configuration patterns, producing severity-ranked JSON and Markdown remediation reports.
---

# Repository Security Auditor

Use this skill when the user asks to audit a repository, scan for leaked secrets/API keys, inspect dependency manifests (`requirements.txt`, `pyproject.toml`, `package.json`), or generate a security posture report.

## Workflow

1. **Scope & Inventory**
   - Identify the target directory in the sandbox workspace.
   - Skip `.git`, `node_modules`, `.venv`, and binary build artifacts.

2. **Run Deterministic Scanner**
   - Execute `python scripts/audit_repo.py <target_dir> --output /tmp/security_findings.json` to detect:
     - Known secret prefixes (`sk-`, `ghp_`, `gho_`, `AKIA`, `AIza`, private key headers)
     - High-entropy strings assigned to secret-like variable names (`api_key`, `token`, `secret`, `password`)
     - Unpinned or insecure dependency declarations in `requirements.txt`, `pyproject.toml`, and `package.json`

3. **Format Severity-Ranked Report**
   - Execute `python scripts/format_report.py /tmp/security_findings.json --format markdown` to render a structured remediation table grouped by `CRITICAL`, `HIGH`, `MEDIUM`, and `LOW`.

4. **Verify & Present**
   - Never echo full raw secret values in the final report; redact middle characters (e.g. `sk-proj-****1234`).
   - Provide concrete file paths, line numbers, and actionable remediation steps.
