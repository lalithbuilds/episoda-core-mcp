"""Reproducible fixed-seed benchmark for Episoda Core MCP (N=1k, 10k, 50k)."""

import importlib
import os
import platform
import random
import tempfile
import time
from pathlib import Path


def run_benchmark(sizes=(1000, 10000, 50000), seed=42):
    random.seed(seed)
    print(f"Machine: {platform.machine()} {platform.system()} Python {platform.python_version()}")
    for n in sizes:
        with tempfile.TemporaryDirectory() as td:
            os.environ["ENGRAM_DB_PATH"] = str(Path(td) / f"bench_{n}.db")
            import server

            server._SCHEMA_INITIALIZED = False
            importlib.reload(server)
            conn = server.get_db()
            t0 = time.perf_counter()
            rows = []
            for i in range(n):
                c = f"seed{seed} doc {i} topic_{i % 200} architecture sqlite wal fts5"
                rows.append(
                    (
                        server.make_id(c),
                        "project",
                        c,
                        "bench",
                        5,
                        server.now(),
                        server.now(),
                        0,
                        server.now(),
                    )
                )
            conn.executemany("INSERT OR IGNORE INTO memories VALUES (?,?,?,?,?,?,?,?,?)", rows)
            conn.commit()
            conn.close()
            save_ms = (time.perf_counter() - t0) * 1000

            latencies = []
            hits = 0
            for q_idx in range(20):
                target = f"topic_{q_idx}"
                tq0 = time.perf_counter()
                res = server.t_smart_search({"query": f"{target} sqlite", "limit": 5})
                latencies.append((time.perf_counter() - tq0) * 1000)
                if any(target in r["content"] for r in res["results"]):
                    hits += 1
            latencies.sort()
            p50 = latencies[len(latencies) // 2]
            print(
                f"N={n}: save_total={save_ms:.1f}ms ({save_ms / n:.4f}ms/doc) | "
                f"search_p50={p50:.2f}ms | recall@5={hits / 20 * 100:.0f}%"
            )


if __name__ == "__main__":
    run_benchmark()
