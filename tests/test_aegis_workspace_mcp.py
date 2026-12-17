"""Unit and JSON-RPC protocol tests for AegisFlow workspace intelligence MCP server."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

MCP_DIR = Path(__file__).resolve().parent.parent / "backend" / "mcp_servers"
if str(MCP_DIR) not in sys.path:
    sys.path.insert(0, str(MCP_DIR))

from aegis_workspace_mcp import AegisWorkspaceMCPServer, WorkspaceMCPError, resolve_safe_path  # noqa: E402


class TestAegisWorkspaceMCP(unittest.TestCase):
    """Verify MCP JSON-RPC protocol, path traversal guards, and AST lookup."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "pkg").mkdir()
        (self.root / "pkg" / "sample.py").write_text(
            "class SampleEngine:\n    pass\n\ndef compute_score(x: int) -> int:\n    return x * 2\n",
            encoding="utf-8",
        )
        self.server = AegisWorkspaceMCPServer(workspace_root=self.root)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_initialize_and_tools_list(self) -> None:
        init_resp = self.server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init_resp["result"]["serverInfo"]["name"], "aegis-workspace-mcp")

        list_resp = self.server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        tool_names = {t["name"] for t in list_resp["result"]["tools"]}
        self.assertTrue(
            {"ping_workspace", "inspect_workspace_tree", "search_code_symbols", "query_telemetry_history"}.issubset(
                tool_names
            )
        )

    def test_path_traversal_is_blocked(self) -> None:
        with self.assertRaises(WorkspaceMCPError):
            resolve_safe_path(self.root, "../../etc/passwd")

        resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "inspect_workspace_tree", "arguments": {"path": "../outside"}},
            }
        )
        self.assertTrue(resp["result"]["isError"])

    def test_ast_symbol_search_and_tree_inspection(self) -> None:
        tree_resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "inspect_workspace_tree", "arguments": {"path": "."}},
            }
        )
        tree_payload = json.loads(tree_resp["result"]["content"][0]["text"])
        self.assertFalse(tree_resp["result"]["isError"])
        self.assertTrue(any(e["path"] == "pkg/sample.py" for e in tree_payload["entries"]))

        sym_resp = self.server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {"name": "search_code_symbols", "arguments": {"query": "compute"}},
            }
        )
        sym_payload = json.loads(sym_resp["result"]["content"][0]["text"])
        self.assertEqual(sym_payload["count"], 1)
        self.assertEqual(sym_payload["symbols"][0]["symbol"], "compute_score")


if __name__ == "__main__":
    unittest.main()
