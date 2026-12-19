#!/usr/bin/env python3
"""AegisFlow Workspace Intelligence stdio MCP (Model Context Protocol) server."""

from __future__ import annotations

import ast
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

SERVER_INFO = {
    "name": "aegis-workspace-mcp",
    "version": "1.0.0",
}
PROTOCOL_VERSION = "2024-11-05"

ToolHandler = Callable[[dict[str, Any], Path], dict[str, Any]]
SKIP_TREE_DIRS = {".git", "node_modules", ".venv", "__pycache__", ".next", "dist", "build"}


class WorkspaceMCPError(Exception):
    """Raised when an MCP tool call fails validation or safety checks."""


def resolve_safe_path(workspace_root: Path, relative_path: str = ".") -> Path:
    """Resolve a relative path inside workspace_root and block directory traversal."""
    root = workspace_root.resolve()
    candidate = (root / relative_path).resolve()
    if candidate != root and root not in candidate.parents:
        raise WorkspaceMCPError(f"Path traversal blocked: `{relative_path}` escapes workspace root")
    return candidate


def tool_inspect_workspace_tree(arguments: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    """Return bounded directory tree and file metadata for a safe workspace path."""
    rel = str(arguments.get("path", "."))
    max_depth = max(1, min(int(arguments.get("max_depth", 3)), 6))
    max_entries = max(1, min(int(arguments.get("max_entries", 150)), 500))

    target = resolve_safe_path(workspace_root, rel)
    if not target.exists():
        raise WorkspaceMCPError(f"Path does not exist: {rel}")

    entries: list[dict[str, Any]] = []
    if target.is_file():
        stat = target.stat()
        entries.append({"path": target.relative_to(workspace_root).as_posix(), "type": "file", "size_bytes": stat.st_size})
        return {"root": rel, "entries": entries, "truncated": False}

    truncated = False
    for current_root, dirnames, filenames in os.walk(target):
        current_path = Path(current_root)
        depth = len(current_path.relative_to(target).parts)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_TREE_DIRS and not d.startswith("."))
        if depth >= max_depth:
            dirnames[:] = []

        for dname in dirnames:
            if len(entries) >= max_entries:
                truncated = True
                break
            dpath = (current_path / dname).relative_to(workspace_root).as_posix()
            entries.append({"path": dpath, "type": "dir"})

        for fname in sorted(filenames):
            if len(entries) >= max_entries:
                truncated = True
                break
            fpath = current_path / fname
            entries.append(
                {
                    "path": fpath.relative_to(workspace_root).as_posix(),
                    "type": "file",
                    "size_bytes": fpath.stat().st_size,
                }
            )
        if truncated:
            break

    return {"root": rel, "count": len(entries), "truncated": truncated, "entries": entries}


def tool_search_code_symbols(arguments: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    """Search Python files for class, function, and async function definitions using AST."""
    query = str(arguments.get("query", "")).strip().lower()
    rel = str(arguments.get("path", "."))
    limit = max(1, min(int(arguments.get("limit", 50)), 200))

    target = resolve_safe_path(workspace_root, rel)
    if not target.exists():
        raise WorkspaceMCPError(f"Path does not exist: {rel}")

    matches: list[dict[str, Any]] = []
    py_files = [target] if target.is_file() else sorted(target.rglob("*.py"))
    for py_file in py_files:
        if any(part in SKIP_TREE_DIRS for part in py_file.parts):
            continue
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8", errors="ignore"))
        except SyntaxError:
            continue
        rel_file = py_file.relative_to(workspace_root).as_posix()
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if query and query not in node.name.lower():
                    continue
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                matches.append({"symbol": node.name, "kind": kind, "file": rel_file, "line": node.lineno})
                if len(matches) >= limit:
                    return {"query": query, "count": len(matches), "truncated": True, "symbols": matches}

    return {"query": query, "count": len(matches), "truncated": False, "symbols": matches}


def tool_query_telemetry_history(_arguments: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    """Return aggregated AegisFlow telemetry metrics from the active TelemetryCollector."""
    metrics_path = workspace_root / "backend" / "packages" / "harness" / "deerflow" / "telemetry" / "metrics.py"
    if not metrics_path.exists():
        # Fallback to importing from repo root relative to this script
        metrics_path = Path(__file__).resolve().parents[1] / "packages" / "harness" / "deerflow" / "telemetry" / "metrics.py"

    import importlib.util

    spec = importlib.util.spec_from_file_location("aegis_telemetry_metrics", metrics_path)
    if spec is None or spec.loader is None:
        raise WorkspaceMCPError("Unable to load telemetry metrics module")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["aegis_telemetry_metrics"] = mod
    spec.loader.exec_module(mod)
    return mod.get_telemetry_collector().get_summary()


def tool_read_telemetry_sla(arguments: dict[str, Any], workspace_root: Path) -> dict[str, Any]:
    """Return cost estimate and SLA target configuration for active AegisFlow tiers."""
    p95_ceiling_ms = float(arguments.get("p95_ceiling_ms", 2500.0))
    summary = tool_query_telemetry_history({}, workspace_root)
    cost_path = workspace_root / "backend" / "packages" / "harness" / "deerflow" / "telemetry" / "cost.py"
    if not cost_path.exists():
        cost_path = Path(__file__).resolve().parents[1] / "packages" / "harness" / "deerflow" / "telemetry" / "cost.py"

    import importlib.util

    spec = importlib.util.spec_from_file_location("aegis_telemetry_cost", cost_path)
    if spec is None or spec.loader is None:
        raise WorkspaceMCPError("Unable to load telemetry cost module")
    cost_mod = importlib.util.module_from_spec(spec)
    sys.modules["aegis_telemetry_cost"] = cost_mod
    spec.loader.exec_module(cost_mod)
    breakdown = cost_mod.estimate_summary_cost(summary)
    return {
        "currency": breakdown.currency,
        "total_usd": breakdown.total_usd,
        "by_tier": breakdown.by_tier,
        "p95_ceiling_ms": p95_ceiling_ms,
        "totals": summary.get("totals", {}),
    }


class AegisWorkspaceMCPServer:
    """JSON-RPC 2.0 stdio MCP server exposing safe workspace intelligence tools."""

    def __init__(self, workspace_root: Path | None = None) -> None:
        env_root = os.environ.get("AEGISFLOW_WORKSPACE_ROOT")
        self.workspace_root = (workspace_root or (Path(env_root) if env_root else Path.cwd())).resolve()
        self._tools: dict[str, dict[str, Any]] = {}
        self._handlers: dict[str, ToolHandler] = {}
        self._register_builtin_tools()

    def _register_builtin_tools(self) -> None:
        self.register_tool(
            name="ping_workspace",
            description="Return workspace root path and server readiness metadata.",
            input_schema={"type": "object", "properties": {}, "additionalProperties": False},
            handler=lambda _args, root: {"status": "ok", "workspace_root": str(root), "server": SERVER_INFO},
        )
        self.register_tool(
            name="inspect_workspace_tree",
            description="Inspect directory tree and file sizes within the workspace root (traversal-guarded).",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "default": "."},
                    "max_depth": {"type": "integer", "default": 3},
                    "max_entries": {"type": "integer", "default": 150},
                },
            },
            handler=tool_inspect_workspace_tree,
        )
        self.register_tool(
            name="search_code_symbols",
            description="Search Python AST for class and function definitions inside the workspace.",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "default": ""},
                    "path": {"type": "string", "default": "."},
                    "limit": {"type": "integer", "default": 50},
                },
            },
            handler=tool_search_code_symbols,
        )
        self.register_tool(
            name="query_telemetry_history",
            description="Return aggregated AegisFlow node/subagent latency and token usage telemetry.",
            input_schema={"type": "object", "properties": {}, "additionalProperties": False},
            handler=tool_query_telemetry_history,
        )
        self.register_tool(
            name="read_telemetry_sla",
            description="Return estimated run cost by model tier and active SLA latency ceiling.",
            input_schema={
                "type": "object",
                "properties": {"p95_ceiling_ms": {"type": "number", "default": 2500.0}},
            },
            handler=tool_read_telemetry_sla,
        )

    def register_tool(
        self,
        name: str,
        description: str,
        input_schema: dict[str, Any],
        handler: ToolHandler,
    ) -> None:
        """Register an MCP tool definition and its handler."""
        self._tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": input_schema,
        }
        self._handlers[name] = handler

    def handle_request(self, request: dict[str, Any]) -> dict[str, Any] | None:
        """Process a single JSON-RPC 2.0 request and return a response dict (or None for notifications)."""
        req_id = request.get("id")
        method = request.get("method", "")
        params = request.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": SERVER_INFO,
                },
            }

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": list(self._tools.values())},
            }

        if method == "tools/call":
            tool_name = params.get("name", "")
            arguments = params.get("arguments") or {}
            handler = self._handlers.get(tool_name)
            if handler is None:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                }
            try:
                payload = handler(arguments, self.workspace_root)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(payload, indent=2)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": str(exc)}],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }

    def serve_stdio(self) -> None:
        """Read newline-delimited JSON-RPC messages from stdin and write responses to stdout."""
        for raw_line in sys.stdin:
            line = raw_line.strip()
            if not line:
                continue
            try:
                request = json.loads(line)
            except json.JSONDecodeError as exc:
                resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": f"Parse error: {exc}"}}
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
                continue
            response = self.handle_request(request)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()


def main() -> int:
    AegisWorkspaceMCPServer().serve_stdio()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
