# Security Policy

## Sandbox & Runtime Isolation

- **Thread-Isolated Sandboxes:** Every conversation thread executes inside an isolated sandbox workspace (`SandboxMiddleware`), preventing cross-thread state leakage.
- **Path Traversal Guard:** `backend/mcp_servers/aegis_workspace_mcp.py` enforces `resolve_safe_path()` so all directory tree and AST symbol queries remain strictly within `workspace_root`.
- **Loop & Token Guardrails:** `config.example.yaml` enforces `loop_detection.hard_limit: 4` and `token_budget` thresholds to prevent runaway tool loops.

## Secret Hygiene

- Never commit `.env`, `config.yaml`, or `extensions_config.json` containing live API keys.
- Use `skills/public/repo-security-auditor/scripts/audit_repo.py` to scan repositories for leaked credentials; detected secrets are automatically redacted (`sk-****1234`) in reports.

## Reporting a Vulnerability

Please report security issues privately to the maintainer (**Abdullah Zain**) rather than opening a public issue.
