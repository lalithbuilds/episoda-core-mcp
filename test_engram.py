import io
import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# Set the DB path to a temporary file before importing server
temp_dir = tempfile.TemporaryDirectory()
os.environ["ENGRAM_DB_PATH"] = str(Path(temp_dir.name) / "test_memory.db")

from episoda_core_mcp import engram
from episoda_core_mcp import server


class TestSafeInt(unittest.TestCase):
    def test_safe_int_valid(self):
        self.assertEqual(server.safe_int("10", 5), 10)
        self.assertEqual(server.safe_int(10, 5), 10)

    def test_safe_int_invalid(self):
        self.assertEqual(server.safe_int("abc", 5), 5)
        self.assertEqual(server.safe_int(None, 5), 5)
        self.assertEqual(server.safe_int([], 5), 5)

    def test_safe_int_lo_bound(self):
        self.assertEqual(server.safe_int("10", 5, lo=15), 15)
        self.assertEqual(server.safe_int("20", 5, lo=15), 20)

    def test_safe_int_hi_bound(self):
        self.assertEqual(server.safe_int("20", 5, hi=15), 15)
        self.assertEqual(server.safe_int("10", 5, hi=15), 10)

    def test_safe_int_lo_hi_bound(self):
        self.assertEqual(server.safe_int("5", 10, lo=10, hi=20), 10)
        self.assertEqual(server.safe_int("25", 10, lo=10, hi=20), 20)
        self.assertEqual(server.safe_int("15", 10, lo=10, hi=20), 15)
        self.assertEqual(server.safe_int("abc", 10, lo=5, hi=15), 10)

class TestEngramMCP(unittest.TestCase):
    def setUp(self):
        self.conn = server.get_db()
        # Ensure fresh state for each test
        self.conn.execute("DELETE FROM memories")
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_exp_fallback(self):
        # Test the EXP function fallback logic in get_db
        class TestConn(sqlite3.Connection):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.exp_func_created = False
                self.exp_func = None

            def execute(self, sql, *args):
                if sql == "SELECT EXP(1)":
                    raise sqlite3.OperationalError("no such function: EXP")
                return super().execute(sql, *args)

            def create_function(self, name, num_args, func):
                if name == "EXP":
                    self.exp_func_created = True
                    self.exp_func = func
                return super().create_function(name, num_args, func)

        original_connect = sqlite3.connect

        def my_connect(*args, **kwargs):
            kwargs["factory"] = TestConn
            return original_connect(*args, **kwargs)

        original_schema_initialized = server._SCHEMA_INITIALIZED
        try:
            with patch('sqlite3.connect', side_effect=my_connect):
                # Reset the global so it forces get_db to run initialization logic
                server._SCHEMA_INITIALIZED = False

                conn = server.get_db()

                self.assertTrue(conn.exp_func_created)
                self.assertIsNotNone(conn.exp_func)

                # Test the fallback exp function behavior
                import math
                self.assertAlmostEqual(conn.exp_func(1), math.exp(1))
                self.assertAlmostEqual(conn.exp_func(2.5), math.exp(2.5))
                self.assertIsNone(conn.exp_func(None))
                self.assertIsNone(conn.exp_func("invalid_string"))

                conn.close()
        finally:
            server._SCHEMA_INITIALIZED = original_schema_initialized

    def test_schema_initialized(self):
        # Verify tables exist
        tables = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = [t[0] for t in tables]
        self.assertIn("memories", table_names)
        self.assertIn("memories_fts", table_names)

    def test_save_and_deduplication(self):
        # Save a memory
        result1 = server.t_save(
            {
                "category": "test",
                "content": "Hello World",
                "tags": "greeting",
                "importance": 7,
            }
        )
        self.assertEqual(result1.get("status"), "saved")

        # Save exact same content to test dedup
        result2 = server.t_save(
            {
                "category": "test",
                "content": "Hello World",
                "tags": "greeting",
                "importance": 7,
            }
        )
        self.assertEqual(result1["id"], result2["id"])

        # Check DB row count (should be 1)
        count = self.conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        fts_count = self.conn.execute("SELECT COUNT(*) FROM memories_fts").fetchone()[0]
        self.assertEqual(count, 1)
        self.assertEqual(fts_count, 1)  # FTS5 dedup fix verification

    def test_smart_search(self):
        server.t_save(
            {
                "category": "test",
                "content": "The quick brown fox jumps over the lazy dog",
                "tags": "fox",
                "importance": 5,
            }
        )
        server.t_save(
            {
                "category": "test",
                "content": "Something entirely different",
                "tags": "diff",
                "importance": 5,
            }
        )

        results = server.t_smart_search({"query": "fox"})
        self.assertIn("results", results)
        self.assertEqual(len(results["results"]), 1)
        self.assertIn("quick brown fox", results["results"][0]["content"])

    def test_cjk_search(self):
        server.t_save(
            {
                "category": "test",
                "content": "日本語のテスト",
                "tags": "cjk",
                "importance": 5,
            }
        )
        # This will use the LIKE fallback
        results = server.t_smart_search({"query": "テスト"})
        self.assertEqual(len(results["results"]), 1)
        self.assertIn("日本語", results["results"][0]["content"])

    def test_auto_context(self):
        server.t_save({"category": "c1", "content": "Low importance", "importance": 2})
        server.t_save(
            {"category": "c2", "content": "High importance", "importance": 10}
        )

        ctx = server.t_auto_context({"limit": 5, "min_importance": 5})
        self.assertEqual(ctx["n"], 1)
        self.assertIn("c2", ctx["ctx"])
        self.assertIn("High importance", ctx["ctx"])


    
    def test_save_with_provided_id(self):
        # Save initially
        result1 = server.t_save({
            "category": "test",
            "content": "Initial content",
            "importance": 5
        })
        mem_id = result1["id"]
        
        # Update with provided ID
        result2 = server.t_save({
            "id": mem_id,
            "category": "test2",
            "content": "Updated content",
            "importance": 9
        })
        
        self.assertEqual(result1["id"], result2["id"])
        
        # Verify DB update
        row = self.conn.execute("SELECT category, content, importance FROM memories WHERE id=?", (mem_id,)).fetchone()
        self.assertEqual(row["content"], "Updated content")
        self.assertEqual(row["category"], "test2")
        self.assertEqual(row["importance"], 9)
        
        # Verify FTS update
        fts_row = self.conn.execute("SELECT content FROM memories_fts WHERE id=?", (mem_id,)).fetchone()
        self.assertEqual(fts_row["content"], "Updated content")

    def test_save_block(self):
        server.t_save_block({"text": "This is a large block of text", "category": "general", "base_importance": 6})
        results = server.t_smart_search({"query": "large block"})
        self.assertEqual(len(results["results"]), 1)
        self.assertIn("large block", results["results"][0]["content"])
        self.assertEqual(results["results"][0]["category"], "general")

    def test_delete(self):
        saved = server.t_save({"category": "general", "content": "To be deleted", "importance": 5})
        mem_id = saved["id"]
        server.t_delete({"id": mem_id})
        count = self.conn.execute("SELECT COUNT(*) FROM memories WHERE id=?", (mem_id,)).fetchone()[0]
        self.assertEqual(count, 0)
        fts_count = self.conn.execute("SELECT COUNT(*) FROM memories_fts WHERE id=?", (mem_id,)).fetchone()[0]
        self.assertEqual(fts_count, 0)

    def test_stats(self):
        server.t_save({"category": "general", "content": "Stats item 1", "importance": 5})
        server.t_save({"category": "project", "content": "Stats item 2", "importance": 8})
        stats = server.t_stats({})
        self.assertEqual(stats["memories"], 2)
        self.assertEqual(stats["categories"], 2)
        self.assertEqual(stats["details"]["general"], 1)
        self.assertEqual(stats["details"]["project"], 1)


class TestEngramCLI(unittest.TestCase):
    def setUp(self):
        self.conn = server.get_db()
        self.conn.execute("DELETE FROM memories")
        self.conn.commit()

    def tearDown(self):
        self.conn.close()

    def test_json_output_stats(self):
        server.t_save({"category": "general", "content": "hello world", "importance": 5})
        args = type("Args", (), {"json": True})()

        with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            engram.cmd_stats(args)
            output = mock_stdout.getvalue()

        data = json.loads(output)
        self.assertEqual(data["total_memories"], 1)
        self.assertEqual(data["categories"]["general"], 1)

    def test_json_output_search(self):
        server.t_save({"category": "general", "content": "hello world", "importance": 5})
        args = type("Args", (), {"json": True, "query": ["hello"], "limit": 5})()

        with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            engram.cmd_search(args)
            output = mock_stdout.getvalue()

        data = json.loads(output)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["content"], "hello world")

    def test_json_output_list(self):
        server.t_save({"category": "general", "content": "hello world", "importance": 5})
        args = type("Args", (), {"json": True})()

        with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            engram.cmd_list(args)
            output = mock_stdout.getvalue()

        data = json.loads(output)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["content"], "hello world")

    def test_json_output_recall(self):
        server.t_save({"category": "general", "content": "hello world", "importance": 8})
        args = type("Args", (), {"json": True, "limit": 3, "min_importance": 7})()

        with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
            engram.cmd_recall(args)
            output = mock_stdout.getvalue()

        data = json.loads(output)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]["content"], "hello world")

    def test_conflict_warning_on_save(self):
        # Save first memory
        res1 = server.t_save({
            "category": "architecture",
            "content": "We use PostgreSQL for all database storage. No NoSQL.",
            "importance": 9
        })
        self.assertNotIn("warnings", res1)

        # Save conflicting memory
        res2 = server.t_save({
            "category": "architecture",
            "content": "We use MongoDB for all database storage. No SQL.",
            "importance": 9
        })
        self.assertIn("warnings", res2)
        self.assertIn("Similar memory found", res2["warnings"][0])

    def test_cli_export_import(self):
        # Save a couple of memories
        server.t_save({"content": "Export memory 1", "category": "exp"})
        server.t_save({"content": "Export memory 2", "category": "exp"})

        export_file = Path(temp_dir.name) / "export.json"
        args_export = type("Args", (), {"file": str(export_file), "json": False})()
        engram.cmd_export(args_export)

        self.assertTrue(export_file.exists())
        with open(export_file) as f:
            data = json.load(f)
        self.assertGreaterEqual(len(data), 2)

        # Clear db
        self.conn.execute("DELETE FROM memories")
        self.conn.commit()

        # Import
        args_import = type("Args", (), {"file": str(export_file), "json": False})()
        engram.cmd_import(args_import)

        # Verify
        count = self.conn.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        self.assertGreaterEqual(count, 2)

class TestServerUtils(unittest.TestCase):
    def test_make_id_basic(self):
        # hashlib.sha1(b"test").hexdigest()[:16] is a94a8fe5ccb19ba6
        self.assertEqual(server.make_id("test"), "a94a8fe5ccb19ba6")

    def test_make_id_empty_string(self):
        # hashlib.sha1(b"").hexdigest()[:16] is da39a3ee5e6b4b0d
        self.assertEqual(server.make_id(""), "da39a3ee5e6b4b0d")

    def test_make_id_non_string(self):
        # hashlib.sha1(b"123").hexdigest()[:16] is 40bd001563085fc3
        self.assertEqual(server.make_id(123), "40bd001563085fc3")

    def test_make_id_length(self):
        self.assertEqual(len(server.make_id("some long string " * 100)), 16)

    def test_make_id_deterministic(self):
        id1 = server.make_id("consistent input")
        id2 = server.make_id("consistent input")
        self.assertEqual(id1, id2)

if __name__ == "__main__":
    unittest.main()
