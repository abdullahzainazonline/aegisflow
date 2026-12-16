# AegisFlow System Architecture

AegisFlow is a production-grade Multi-Agent SuperAgent platform built on **LangGraph** and **ByteDance DeerFlow 2.0**, combining thread-isolated sandboxes, tiered model routing, MCP workspace intelligence, and per-node execution telemetry.

## High-Level System Topology

```mermaid
flowchart TB
    User["User / Next.js UI (:2026)"] --> Nginx["Nginx Reverse Proxy (:2026)"]
    Nginx --> Frontend["Next.js Frontend (:3000)"]
    Nginx --> Gateway["FastAPI Gateway (:8001)"]

    subgraph Harness["AegisFlow LangGraph Harness"]
        Lead["Lead Agent (make_lead_agent)"]
        MW["9-Layer Middleware Chain"]
        Router["Tiered Model Router (planner-fast / coder-reasoner / vision-analyst)"]
        Subagents["SubagentExecutor"]
        Telemetry["TelemetryCollector (Latency & Tokens)"]
    end

    Gateway --> Lead
    Lead --> MW
    MW --> Router
    MW --> Subagents
    MW --> Telemetry
    Telemetry -->|"GET /api/telemetry/summary"| Gateway

    subgraph Execution["Isolated Execution & Tools"]
        Sandbox["Thread-Isolated Sandbox"]
        Skills["skills/public/ Domain Skills"]
        MCP["MCP Servers (stdio / HTTP)"]
        Memory["Long-Term Memory Store"]
    end

    Subagents --> Sandbox
    Lead --> Sandbox
    Lead --> Skills
    Lead --> MCP
    MW --> Memory
```

## Core Subsystems

1. **Lead Agent & 9-Layer Middleware Pipeline**
   - `ThreadDataMiddleware`, `UploadsMiddleware`, `SandboxMiddleware` manage per-thread isolation and workspace state.
   - `SummarizationMiddleware`, `TodoListMiddleware`, `TitleMiddleware` handle context compaction and task tracking.
   - `MemoryMiddleware`, `ViewImageMiddleware`, `ClarificationMiddleware` provide persistent memory, multimodal inspection, and human-in-the-loop clarification.
   - `loop_detection` enforces hard limits (`hard_limit: 4`, `window_size: 16`) to prevent runaway tool loops.

2. **Tiered Model Routing**
   - `planner-fast`: Low-latency planning and structured orchestration.
   - `coder-reasoner`: Deep reasoning, code synthesis, and security/architecture analysis.
   - `vision-analyst`: Multimodal diagram, screenshot, and UI inspection.

3. **Telemetry & Observability**
   - `deerflow.telemetry.TelemetryCollector` tracks per-node latency, per-subagent latency, and token usage per model tier in a thread-safe singleton.
   - Exposed via `GET /api/telemetry/summary` on the FastAPI Gateway and surfaced in the workspace header via `AgentTelemetryPill`.

4. **Thread-Isolated Sandbox & Skills**
   - Each conversation thread receives isolated workspace storage and executes modular `skills/public/` packages without polluting host state.
