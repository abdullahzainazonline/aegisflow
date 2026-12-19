# AegisFlow

[![Backend CI](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/frontend-ci.yml/badge.svg)](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/frontend-ci.yml)
[![Agent Evals CI](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/agent-evals-ci.yml/badge.svg)](https://github.com/abdullahzainazonline/aegisflow/actions/workflows/agent-evals-ci.yml)

**AegisFlow** is a production-grade Multi-Agent SuperAgent platform built on **LangGraph** and **ByteDance DeerFlow 2.0**, engineered for autonomous software engineering, security auditing, API contract validation, incident root-cause analysis, and deterministic evaluation.

Author: **Abdullah Zain** ([LinkedIn](https://www.linkedin.com/in/abdullahzain04))

---

## Core Capabilities

| Pillar | Description |
| --- | --- |
| **9-Layer Middleware Harness** | LangGraph Lead Agent (`make_lead_agent`) with `ThreadData`, `Uploads`, `Sandbox`, `Summarization`, `TodoList`, `Title`, `Memory`, `ViewImage`, and `Clarification` layers |
| **Tiered Model Routing** | Configured slots for `planner-fast`, `coder-reasoner`, and `vision-analyst` with per-tier token pricing |
| **Execution Telemetry** | Thread-safe `TelemetryCollector` tracking node/subagent latency and token counters via `GET /api/telemetry/summary` |
| **Thread-Isolated Sandboxes** | Per-thread workspace isolation with loop-detection guardrails (`hard_limit: 4`) and context compaction |
| **Modular Domain Skills** | Extensible `skills/public/` packages with structured `SKILL.md` specs and deterministic helper scripts |
| **Workspace UI** | Next.js interface with slate-emerald design tokens and live `AgentTelemetryPill` header status |

## System Architecture

```mermaid
flowchart LR
    UI["Next.js Workspace (:2026)"] --> Nginx["Nginx Proxy"]
    Nginx --> Gateway["FastAPI Gateway (:8001)"]
    Gateway --> Lead["Lead Agent (LangGraph)"]
    Lead --> MW["9-Layer Middleware Chain"]
    MW --> Models["Tiered Models (planner-fast / coder-reasoner / vision-analyst)"]
    MW --> Subagents["SubagentExecutor"]
    MW --> Telemetry["TelemetryCollector"]
    Subagents --> Sandbox["Thread-Isolated Sandbox"]
    Subagents --> Skills["skills/public/"]
    Subagents --> MCP["MCP Servers"]
```

For full subsystem details, see [docs/AEGISFLOW_ARCHITECTURE.md](docs/AEGISFLOW_ARCHITECTURE.md).

---

## Custom Domain Skills

AegisFlow includes four production-ready autonomous skills under `skills/public/`:

| Skill | Purpose | Deterministic Tooling |
| --- | --- | --- |
| `repo-security-auditor` | Secret & dependency scanning with redacted severity reports | `audit_repo.py`, `format_report.py` |
| `api-contract-validator` | OpenAPI 3.x linting, breaking-change diffing & fuzz payloads | `validate_openapi.py`, `generate_fuzz_cases.py` |
| `tech-spec-synthesizer` | ADR & system design synthesis with Mermaid syntax checking | `check_mermaid.py`, `adr_template.md` |
| `incident-root-cause-analyzer` | Multi-service log clustering, trace correlation & postmortems | `parse_logs.py` |
| `db-migration-auditor` | SQL migration safety analysis & zero-downtime rollback plans | `audit_sql.py`, `migration_plan.md` |

See [docs/CUSTOM_SKILLS_GUIDE.md](docs/CUSTOM_SKILLS_GUIDE.md) and [docs/SECURITY_GUARDRAILS.md](docs/SECURITY_GUARDRAILS.md) for usage and governance.

---

## Workspace MCP Server & Adaptive Routing

AegisFlow ships a traversal-guarded stdio MCP server (`backend/mcp_servers/aegis_workspace_mcp.py`) alongside `ComplexityRouter` (`deerflow.models.complexity_router`) and `compact_memory_entries` (`deerflow.memory.compactor`):

| MCP Tool | Capability |
| --- | --- |
| `ping_workspace` | Workspace root & readiness metadata |
| `inspect_workspace_tree` | Traversal-guarded directory tree & file size inspection |
| `search_code_symbols` | Python AST class/function symbol lookup |
| `query_telemetry_history` | Live node/subagent latency & token summary |

See [docs/MCP_AND_ROUTING.md](docs/MCP_AND_ROUTING.md) for routing thresholds and sequence diagrams.

---

## Benchmark Results (`evals/results/baseline_benchmark.md`)

| Domain | Tasks | Passed | Pass Rate | Avg Latency (ms) | Avg Tokens |
| --- | --- | --- | --- | --- | --- |
| `adr_synthesis` | 5 | 5 | 100.0% | 17.6 | 548 |
| `incident_rca` | 5 | 5 | 100.0% | 17.6 | 548 |
| `openapi_validation` | 5 | 5 | 100.0% | 19.0 | 548 |
| `security_audit` | 5 | 5 | 100.0% | 19.0 | 548 |

Run locally via `python evals/run_benchmarks.py --dry-run`.

---

## Quickstart (Local Development)

```bash
# 1. Copy example environment and configuration files
cp .env.example .env
cp config.example.yaml config.yaml
cp extensions_config.example.json extensions_config.json

# 2. Verify environment & configuration schema
python scripts/doctor_env.py

# 3. Install dependencies and launch the stack (serves on http://localhost:2026)
make install
make dev
```

Run AegisFlow unit tests & release checks:

```bash
make test-aegis
python scripts/verify_release.py
```

## Repository Structure

```text
aegisflow/
├── backend/
│   ├── app/                          # FastAPI Gateway & /api/telemetry/summary
│   ├── mcp_servers/                  # aegis_workspace_mcp.py (stdio MCP)
│   └── packages/harness/deerflow/    # Lead Agent, telemetry, complexity_router, compactor, batch_runner
├── frontend/src/                     # Next.js UI, AgentTelemetryPill, DomainSkillStarterCards
├── skills/public/                    # repo-security-auditor, api-contract-validator, tech-spec-synthesizer, incident-root-cause-analyzer
├── evals/                            # 20 golden tasks, deterministic graders, baseline_benchmark.md
├── docs/                             # Architecture, custom skills, MCP & routing guides
├── scripts/                          # doctor_env.py, verify_release.py
└── tests/                            # Unit & integration test suites
```

## Docker Deployment

```bash
# Build and start production services with resource limits & healthchecks
make up

# Follow production logs
make prod-logs

# Stop and remove containers
make down
```

---

## Architecture & Open-Source Attribution

AegisFlow is built upon the open-source MIT-licensed foundation of:

- **[ByteDance DeerFlow 2.0](https://github.com/bytedance/deer-flow)** — Core multi-agent runtime harness, 9-layer middleware pipeline, sandbox isolation, and Next.js workspace foundation.
- **[LangGraph](https://github.com/langchain-ai/langgraph)** & **[LangChain](https://github.com/langchain-ai/langchain)** — Stateful graph orchestration and model/tool abstractions.

### Original AegisFlow Subsystems

- Tiered model routing templates (`planner-fast`, `coder-reasoner`, `vision-analyst`) & tuned `loop_detection` / `summarization` budgets
- `deerflow.telemetry.TelemetryCollector` & Gateway `/api/telemetry/summary` observability endpoint
- `scripts/doctor_env.py` cross-platform environment & config schema validator
- Slate-emerald UI theme tokens & `AgentTelemetryPill` workspace header component
- Custom domain skills, workspace MCP server, complexity-aware model router, and deterministic evaluation harness (built across the 4-day roadmap)

Licensed under the [MIT License](LICENSE).
