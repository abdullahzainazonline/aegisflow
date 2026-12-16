# AegisFlow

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
