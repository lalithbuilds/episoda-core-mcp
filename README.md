# Episoda Core MCP

[![CI](https://github.com/lalithbuilds/episoda-core-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/lalithbuilds/episoda-core-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-brightgreen.svg)](src/episoda_core_mcp/server.py)

**MIT · zero dependencies · fully offline · zero telemetry · CI-verified · maintained 2026-12**

**30-second start:**

```bash
pip install episoda-core-mcp
# or run without installing:
uvx episoda-core-mcp
```

![Episoda Core MCP Demo](assets/demo.gif)

**Episoda Core MCP is a zero-dependency, offline pure-stdlib Python MCP memory server with 6 stdio tools, SQLite FTS5 + BM25 search with `LIKE` fallback, and a test-verified local-first SQLite architecture with zero telemetry.**

Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds) ([profile](https://lalithbuilds.github.io/about.html)). If you need `sqlite-vec` ANN embeddings, a knowledge graph, or Obsidian ingestion, see [EpisodAI](https://github.com/lalithbuilds/episodai).

---

## Why Episoda Core MCP

1. **Zero-dependency & fully offline**: Runs on the Python 3 standard library (`sqlite3`, `json`, `curses`, `sys`, `hashlib`)—no `pip install`, no API keys, no Docker, and no cloud account.
2. **Test-verified**: Every behavior-affecting change is gated by unit and MCP protocol regression tests in CI (see [CI workflow](.github/workflows/ci.yml) and [BENCHMARKS.md](BENCHMARKS.md)).
3. **Local-first privacy**: Stores all memories in a local SQLite WAL database (`~/engram-mcp/memory.db` by default, or `ENGRAM_DB_PATH`) with daily `.db.bak` backups and zero telemetry.

---

## Verified benchmarks

Measured on `ubuntu-latest` / Python 3.12, auto-run weekly by GitHub Actions (last updated 2026-12-07):

| Operation | Count | Per-op |
| :--- | ---: | ---: |
| Save (FTS5 insert) | 1,000 | 0.009 ms |
| Search (FTS5 MATCH) | 100 | 0.021 ms |

Zero API cost: $0 per operation — local SQLite, no embeddings, no network round-trip. Full methodology and reruns: [BENCHMARKS.md](BENCHMARKS.md).

---

## Quickstart (Verified)

### 1. Clone and run tests

```bash
git clone https://github.com/lalithbuilds/episoda-core-mcp.git
cd episoda-core-mcp
python3 -m pytest -q
```

### 2. Use the `engram.py` CLI

```bash
python3 src/episoda_core_mcp/engram.py save "We use pnpm for frontend package management." --category project --importance 8
python3 src/episoda_core_mcp/engram.py search "frontend package manager"
python3 src/episoda_core_mcp/engram.py stats
```

Supported `engram.py` subcommands: `save`, `search`, `recall`, `list`, `stats`, `delete`, `export`, `import`, `tui`.

### 3. Per-Project Isolation with `ENGRAM_DB_PATH`

Set `ENGRAM_DB_PATH` to isolate memories per project or workspace:

```bash
export ENGRAM_DB_PATH="$HOME/.episoda-core/my-project.db"
python3 engram.py stats
```

---

## Connect your client

**Claude Code CLI** — one command:

```bash
claude mcp add episoda-core -- uvx episoda-core-mcp
```

**Cursor / Codex / ChatGPT** — add the `uvx` form to your `mcpServers` JSON:

```json
{
  "mcpServers": {
    "episoda-core": {
      "command": "uvx",
      "args": ["episoda-core-mcp"],
      "env": {
        "ENGRAM_DB_PATH": "/absolute/path/to/project-memory.db"
      }
    }
  }
}
```

**Local clone (no install)** — add `server.py` (JSON-RPC `2.0` over stdio, enforcing `initialize` handshake) to your MCP client config:

```json
{
  "mcpServers": {
    "episoda-core": {
      "command": "python3",
      "args": ["/absolute/path/to/episoda-core-mcp/src/episoda_core_mcp/server.py"],
      "env": {
        "ENGRAM_DB_PATH": "/absolute/path/to/project-memory.db"
      }
    }
  }
}
```

---

## MCP Tools Reference (6 Tools)

| Tool | Purpose |
| :--- | :--- |
| `memory_auto_context` | Session boot: returns top memories (hard cap 8 results) and category counts. |
| `memory_smart_search` | SQLite FTS5 + BM25 keyword search with automatic `LIKE` fallback. |
| `memory_save` | Save or update a memory (max 8,000 chars) with conflict warnings and deduplication. |
| `memory_save_block` | Save structured memory blocks. |
| `memory_delete` | Delete a memory by ID. |
| `memory_stats` | Return database statistics and category counts. |

### Linear Decay

Unaccessed memories undergo **linear decay**: after 30 days without access, `server.py` decrements `importance` by `1` per day down to a floor of `1`.

---

## Troubleshooting

- **Database is locked**: `server.py` enables SQLite `PRAGMA journal_mode=WAL` with a 10s timeout. If multiple writers contend on a slow disk, retry or verify no stale process holds an exclusive lock on `ENGRAM_DB_PATH`.
- **FTS5 missing or malformed query**: If SQLite FTS5 is unavailable or a query has invalid FTS5 syntax, `memory_smart_search` automatically falls back to escaped `LIKE` substring matching.
- **Symlinked `ENGRAM_DB_PATH`**: `server.py` refuses to open a symlinked database path for security. Point `ENGRAM_DB_PATH` to a regular file path.

---

## Honest Limitations

- **Keyword search only**: Uses SQLite FTS5 + BM25 with `LIKE` fallback. There are no dense vector embeddings or knowledge graph traversal (use [EpisodAI](https://github.com/lalithbuilds/episodai) for those).
- **Linear decay, not exponential**: Importance decreases linearly (`-1` per day after 30 days of inactivity), not via an exponential curve.
- **Single-machine SQLite**: Designed for local single-user / multi-client stdio workflows on one machine.

---

## Competitive Comparison (Stars as of 2026-12-05)

| Feature | **Episoda Core MCP** | `mem0` (70,075 ★) | `cognee` (33,842 ★) | `letta` (25,652 ★) | `doobidoo/mcp-memory-service` (2,186 ★) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dependencies** | **Zero (Python stdlib)** | Cloud / heavy stack | Heavy Python + LLM/graph deps | Full agent framework + DB | Python + `sqlite-vec` + ML stack |
| **Offline / No API Keys** | **Yes (100% offline)** | Cloud-first / API keys | Needs LLM/embedding keys | Needs LLM API keys | Local, heavier ML install |
| **Retrieval Engine** | SQLite FTS5 + BM25 (`LIKE` fallback) | Cloud vector / graph | Vector + graph | Multi-tier agent memory | `sqlite-vec` + graph |
| **Privacy** | **Local SQLite, zero telemetry** | Hosted cloud option | Depends on LLM provider | Depends on LLM provider | Local SQLite |

---

## Roadmap

- See [CONTRIBUTING.md](CONTRIBUTING.md) for good-first-issues and development guidelines.

## License

MIT — See [LICENSE](LICENSE).
