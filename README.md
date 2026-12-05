# Episoda Core MCP

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-brightgreen.svg)](server.py)
[![Tests: 44/44 Passing](https://img.shields.io/badge/tests-44%2F44%20passing-brightgreen.svg)](tests/)
[![MCP Checks: 14/14](https://img.shields.io/badge/MCP%20protocol-14%2F14%20checks-brightgreen.svg)](server.py)

**Episoda Core MCP is a zero-dependency, offline pure-stdlib Python MCP memory server backed by 44/44 passing unit tests and 14/14 live MCP protocol checks, keeping all agent memory in local SQLite FTS5 with zero telemetry.**

Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds) ([profile](https://lalithbuilds.github.io/about.html)). If you need `sqlite-vec` ANN embeddings, a knowledge graph, or Obsidian ingestion, see the sibling project [EpisodAI](https://github.com/lalithbuilds/episodai).

---

## Why Episoda Core MCP

1. **Zero-dependency & fully offline**: Runs on the Python 3 standard library (`sqlite3`, `json`, `curses`, `sys`, `hashlib`)—no `pip install`, no API keys, no Docker, and no cloud account.
2. **Test-verified**: Ships with **44/44 passing unit tests** and **14/14 live MCP protocol checks**.
3. **Local-first privacy**: Stores all memories in a local SQLite WAL database (`~/engram-mcp/memory.db`) with daily `.db.bak` backups and zero telemetry.

---

## Quickstart (Verified)

### 1. Clone and verify tests

```bash
git clone https://github.com/lalithbuilds/episoda-core-mcp.git
cd episoda-core-mcp
python3 -m pytest -q
```

Expected output: **44 passed**.

### 2. Try the `engram.py` CLI

```bash
python3 engram.py save "We use pnpm for frontend package management." --category project --importance 8
python3 engram.py search "frontend package manager"
python3 engram.py recall
python3 engram.py list
python3 engram.py stats
python3 engram.py tui
```

Supported `engram.py` subcommands: `save`, `search`, `recall`, `list`, `stats`, `delete`, `export`, `import`, `tui`.

### 3. Connect to an MCP client (Claude Desktop, Cursor, Claude Code)

Add `server.py` (JSON-RPC 2.0 over stdio) to your MCP client config:

```json
{
  "mcpServers": {
    "episoda-core": {
      "command": "python3",
      "args": ["/absolute/path/to/episoda-core-mcp/server.py"]
    }
  }
}
```

### Exposed MCP Tools (6)

| Tool | Purpose |
| :--- | :--- |
| `memory_auto_context` | Session boot: returns top memories (hard cap 8 results) and category counts. |
| `memory_smart_search` | SQLite FTS5 + BM25 keyword search with automatic `LIKE` fallback. |
| `memory_save` | Save or update a memory (max 8,000 chars) with conflict warnings and deduplication. |
| `memory_save_block` | Save structured memory blocks. |
| `memory_delete` | Delete a memory by ID. |
| `memory_stats` | Return database statistics and category counts. |

### How Decay Works

Unaccessed memories undergo **linear time decay**: when a memory has not been accessed for more than 30 days, `server.py` decrements `importance` by `1` per day (down to a floor of `1`). Searching or recalling a memory updates `last_accessed_at`, resetting the 30-day window.

---

## Honest Limitations

- **Keyword search only**: Uses SQLite FTS5 + BM25 with `LIKE` fallback. There are no dense vector embeddings, no semantic synonym matching, and no knowledge graph traversal (use [EpisodAI](https://github.com/lalithbuilds/episodai) for those).
- **Linear decay, not exponential**: Importance decreases linearly (`-1` per day after 30 days of inactivity), not via an exponential Ebbinghaus curve.
- **Single-machine SQLite**: Designed for local single-user / multi-client stdio workflows on one machine (`PRAGMA journal_mode=WAL`), not distributed multi-node sync.
- **CLI filename**: The CLI entrypoint in this repository is `engram.py` (not `episoda.py`).

---

## Competitive Comparison (Stars as of Dec 2026)

| Feature | **Episoda Core MCP** | `mem0` (70k ★) | `cognee` (34k ★) | `letta / MemGPT` (26k ★) | `doobidoo/mcp-memory-service` (2.2k ★) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dependencies** | **Zero (Python stdlib)** | Cloud / heavy stack | Heavy Python + LLM/graph deps | Full agent framework + DB | Python + `sqlite-vec` + ML stack |
| **Offline / No API Keys** | **Yes (100% offline)** | Cloud-first / API keys | Needs LLM/embedding keys | Needs LLM API keys | Local, heavier ML install |
| **Retrieval Engine** | SQLite FTS5 + BM25 (`LIKE` fallback) | Cloud vector / graph | Vector + graph | Multi-tier agent memory | `sqlite-vec` + graph |
| **MCP Tools** | 6 stdio tools | Separate / hosted integrations | MCP integrations | Agent runtime | MCP server |
| **Verified Test Suite** | **44/44 unit + 14/14 MCP checks** | Repo tests | Repo tests | Repo tests | Repo tests |
| **Privacy** | **Local SQLite, zero telemetry** | Hosted cloud option | Local/cloud depending on LLM | Local/cloud depending on LLM | Local SQLite |

---

## Roadmap

- Keep the core `server.py` and `engram.py` strictly Python-stdlib-only with zero external dependencies.
- Expand FTS5 query ergonomics and TUI filtering in `engram.py`.
- Sync secondary documentation and localized READMEs with the verified `44/44` test baseline and `engram.py` CLI.

---

## License

MIT — See [LICENSE](LICENSE).
