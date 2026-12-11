"""Regression tests for MCP handshake, JSON-RPC validation, params, and IDs."""

import json
import os
import sys
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

_TEMP_DIR = tempfile.TemporaryDirectory()
os.environ["ENGRAM_DB_PATH"] = str(Path(_TEMP_DIR.name) / "hardening.db")

from episoda_core_mcp import server


class TestHardening(unittest.TestCase):
    def setUp(self):
        server._INITIALIZED = False
        self.conn = server.get_db()
        self.conn.execute("DELETE FROM memories")
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def _call_handle(self, msg):
        buf = StringIO()
        with patch("sys.stdout", buf):
            ret = server.handle(msg)
        raw = buf.getvalue().strip()
        if raw:
            return json.loads(raw)
        return ret

    def test_rejects_non_2_0_jsonrpc(self):
        res = self._call_handle({"jsonrpc": "1.0", "id": 1, "method": "ping"})
        self.assertEqual(res["error"]["code"], -32600)

    def test_requires_initialize_handshake_except_ping(self):
        ping_res = self._call_handle({"jsonrpc": "2.0", "id": 1, "method": "ping"})
        self.assertEqual(ping_res["result"], {})

        pre_res = self._call_handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(pre_res["error"]["code"], -32002)

        init_res = self._call_handle({"jsonrpc": "2.0", "id": 3, "method": "initialize"})
        self.assertIn("protocolVersion", init_res["result"])

        post_res = self._call_handle({"jsonrpc": "2.0", "id": 4, "method": "tools/list"})
        self.assertEqual(len(post_res["result"]["tools"]), 6)

    def test_invalid_tool_params_return_32602_and_runtime_errors_return_is_error(self):
        self._call_handle({"jsonrpc": "2.0", "id": 1, "method": "initialize"})

        bad_args = self._call_handle(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "memory_save", "arguments": ["not-a-dict"]},
            }
        )
        self.assertEqual(bad_args["error"]["code"], -32602)

        missing_req = self._call_handle(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "memory_smart_search", "arguments": {}},
            }
        )
        self.assertEqual(missing_req["error"]["code"], -32602)

        wrong_type = self._call_handle(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "memory_save",
                    "arguments": {"content": "ok", "importance": "high"},
                },
            }
        )
        self.assertEqual(wrong_type["error"]["code"], -32602)

        not_found = self._call_handle(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "memory_delete",
                    "arguments": {"id": "nonexistent-id"},
                },
            }
        )
        self.assertTrue(not_found["result"]["isError"])

    def test_make_id_widened_and_collision_upserts(self):
        mid = server.make_id("collision-test")
        self.assertGreaterEqual(len(mid), 16)
        with patch.object(server, "make_id", return_value="deadbeefcafebabe"):
            r1 = server.t_save({"content": "first payload", "importance": 4})
            r2 = server.t_save({"content": "second payload", "importance": 9})
        self.assertEqual(r1["id"], "deadbeefcafebabe")
        self.assertEqual(r2["id"], "deadbeefcafebabe")
        rows = self.conn.execute("SELECT content, importance FROM memories").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["content"], "second payload")
        self.assertEqual(rows[0]["importance"], 9)


if __name__ == "__main__":
    unittest.main()
