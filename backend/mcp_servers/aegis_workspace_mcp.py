#!/usr/bin/env python3
"""AegisFlow Workspace Intelligence stdio MCP (Model Context Protocol) server."""

from __future__ import annotations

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


class WorkspaceMCPError(Exception):
    """Raised when an MCP tool call fails validation or safety checks."""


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
