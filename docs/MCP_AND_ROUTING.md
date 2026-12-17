# AegisFlow Workspace MCP & Adaptive Model Routing

AegisFlow combines a traversal-guarded stdio **Model Context Protocol (MCP)** server with a complexity-aware, budget-enforced **Model Router** and category-weighted **Memory Compactor**.

## Request & Tool Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Router as ComplexityRouter
    participant Agent as Lead Agent
    participant MCP as aegis_workspace_mcp
    participant Telemetry as TelemetryCollector

    User->>Router: Submit prompt + token budget
    Router-->>Agent: Select tier (planner-fast / coder-reasoner / vision-analyst)
    Agent->>MCP: tools/call (inspect_workspace_tree / search_code_symbols)
    MCP-->>Agent: Traversal-guarded JSON result
    Agent->>Telemetry: Record node latency & tokens
    Agent->>MCP: tools/call (query_telemetry_history)
    MCP-->>Agent: Aggregated run metrics
    Agent-->>User: Synthesized response
```

## Workspace Intelligence MCP Tools (`aegis_workspace_mcp.py`)

| Tool | Description | Guardrails |
| --- | --- | --- |
| `ping_workspace` | Returns workspace root and server readiness | Read-only |
| `inspect_workspace_tree` | Lists bounded directory tree & file sizes | Blocks `..` traversal outside workspace root |
| `search_code_symbols` | Indexes Python AST `class`/`def`/`async def` symbols | Skips `.git`, `node_modules`, `.venv` |
| `query_telemetry_history` | Exposes `TelemetryCollector.get_summary()` via MCP | Read-only snapshot |

## Complexity-Aware Model Routing (`complexity_router.py`)

- **Scoring signals:** word count, embedded code blocks, deep engineering keywords (`security`, `architecture`, `concurrency`, `openapi`, `root cause`), and multimodal flags.
- **Tier selection:**
  - `vision-analyst` when visual/image inputs are detected
  - `coder-reasoner` when complexity score >= `0.45`
  - `planner-fast` for lightweight planning/queries
- **Budget fallback:** automatically downgrades to `planner-fast` with `downgraded=True` when `tokens_used / token_budget_limit >= 0.85`.
