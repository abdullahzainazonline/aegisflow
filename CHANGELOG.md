# Changelog

All notable changes to **AegisFlow** are documented in this file.

## [1.1.0-alpha] - 2026-12-19

### Day 5 — Enterprise Guardrails, Cost/SLA Telemetry & SQL Auditor
- Added `db-migration-auditor` skill under `skills/public/` with `audit_sql.py` and `migration_plan.md`.
- Added per-tier USD cost estimation (`telemetry/cost.py`) and rolling percentile SLA tracking (`telemetry/sla.py`).
- Added deterministic prompt-injection guardrail scanner (`security/prompt_guard.py`).
- Added latency/policy routing overrides (`models/routing_policy.py`) and `read_telemetry_sla` MCP tool.
- Added `ModelCostSummaryCard` and `GuardrailStatusBanner` workspace widgets and `evals/datasets/v1_1_tasks.json`.

## [1.0.0] - 2026-12-18

### Day 1 — Foundation, Telemetry & Branding
- Initialized AegisFlow baseline on LangGraph & ByteDance DeerFlow 2.0 (`aegisflow.manifest.json`).
- Added tiered model routing templates (`planner-fast`, `coder-reasoner`, `vision-analyst`) and tuned `loop_detection` / `summarization` budgets in `config.example.yaml`.
- Implemented thread-safe `TelemetryCollector` and Gateway `GET /api/telemetry/summary` endpoint.
- Rebranded FastAPI Gateway & Next.js frontend with slate-emerald design tokens and `AgentTelemetryPill`.

### Day 2 — Custom Domain Skills & Sandbox Tooling
- Built 4 domain skills under `skills/public/`: `repo-security-auditor`, `api-contract-validator`, `tech-spec-synthesizer`, and `incident-root-cause-analyzer`.
- Added `deerflow.skills.inspector` registry validator and `DomainSkillStarterCards` UI component.

### Day 3 — Workspace MCP Server, Model Router & Memory Compactor
- Implemented stdio JSON-RPC `aegis_workspace_mcp.py` with `ping_workspace`, `inspect_workspace_tree`, `search_code_symbols`, and `query_telemetry_history`.
- Added `ComplexityRouter` with budget-aware fallback, `compact_memory_entries`, and concurrent `BatchRunner`.
- Added `ArtifactInspectorToolbar`, `SubagentExecutionBadge`, and `useWorkspaceShortcuts`.

### Day 4 — Deterministic Evals, CI/CD & v1.0.0 Release
- Built 20-task golden evaluation suite (`evals/`) with deterministic graders and Markdown/JSON reporting.
- Added GitHub Actions CI workflows (`backend-ci.yml`, `frontend-ci.yml`, `agent-evals-ci.yml`).
- Added `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, and `scripts/verify_release.py`.
