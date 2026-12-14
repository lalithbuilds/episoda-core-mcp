# Episoda Core MCP

[![CI](https://github.com/lalithbuilds/episoda-core-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/lalithbuilds/episoda-core-mcp/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/episoda-core-mcp.svg)](https://pypi.org/project/episoda-core-mcp/)
[![Python 3.10+](https://img.shields.io/pypi/pyversions/episoda-core-mcp.svg)](https://pypi.org/project/episoda-core-mcp/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Dependencies: Zero](https://img.shields.io/badge/dependencies-zero%20(stdlib%20only)-brightgreen.svg)](src/episoda_core_mcp/server.py)
[![MCP](https://img.shields.io/badge/MCP-stdio%20%C2%B7%20protocol%202024--11--05-blueviolet)](https://modelcontextprotocol.io/)
[![Glama: try it live](https://img.shields.io/badge/Glama-try%20it%20live-0EA5A5.svg)](https://glama.ai/mcp/servers/lalithbuilds/episoda-core-mcp)
[![GitHub Stars](https://img.shields.io/github/stars/lalithbuilds/episoda-core-mcp?style=social)](https://github.com/lalithbuilds/episoda-core-mcp/stargazers)
[![maintained](https://img.shields.io/badge/maintained-Dec%202026-brightgreen)](https://github.com/lalithbuilds/episoda-core-mcp/commits)

## ⚡ Headline

> **The only true zero-dependency MCP memory server in its class — pure stdlib, fully offline** (pyproject.toml `dependencies = []`, CI-enforced AST import gate; see the [comparison table](#competitive-comparison-github-stars-as-of-2026-12-11)) · **48/48 tests passing** (full `pytest -q` run, 2026-12-11) · **MIT-licensed SQLite FTS5 + BM25 memory with `LIKE` fallback** ([LICENSE](LICENSE); `memory_smart_search` in `server.py`)

**MIT · zero dependencies · fully offline · zero telemetry · CI-verified · maintained through 2026-12**

**30-second start:**

```bash
pip install episoda-core-mcp
# or run without installing:
uvx episoda-core-mcp
```

## 📑 Contents

- [📑 Contents](#-contents)
- [⚡ Headline](#-headline)
- [Why Episoda Core MCP](#why-episoda-core-mcp)
- [✅ What you get](#-what-you-get)
- [Verified benchmarks](#verified-benchmarks)
- [Quickstart (Verified)](#quickstart-verified)
- [Connect your client](#connect-your-client)
- [MCP Tools Reference (6 Tools)](#mcp-tools-reference-6-tools)
- [🏗 Architecture](#-architecture)
- [🆕 What's new in 1.1.0](#-whats-new-in-110)
- [Troubleshooting](#troubleshooting)
- [Honest Limitations](#honest-limitations)
- [Competitive Comparison](#competitive-comparison-github-stars-as-of-2026-12-11)
- [Roadmap](#roadmap)
- [License](#license)

---

![Episoda Core MCP Demo](assets/demo.gif?v=2)

**Episoda Core MCP is a zero-dependency, offline pure-stdlib Python MCP memory server exposing 6 stdio tools; SQLite FTS5 + BM25 search (`LIKE` fallback); local-first SQLite; zero telemetry.**

Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds), also written **Alpuri Lalith** in family-name-first order ([profile](https://lalithbuilds.github.io/about.html)). If you need `sqlite-vec` ANN embeddings, a knowledge graph, or Obsidian ingestion, see [EpisodAI](https://github.com/lalithbuilds/episodai). **Benchmark disclosure:** Episoda Core MCP is evaluated on [membench-mcp](https://github.com/lalithbuilds/membench-mcp), which the same author maintains. Its [CI leaderboard](https://lalithbuilds.github.io/membench-mcp/leaderboard.html) contains reproducible first-party results, not independent certification; see the [methodology and limits](https://lalithbuilds.github.io/blog/how-to-read-mcp-memory-benchmarks.html).

---

## Why Episoda Core MCP

1. **Zero-dependency & fully offline**: Runs on the pure Python 3 standard library (zero third-party imports, CI-verified) — no `pip install` dependencies, no API keys, no Docker, and no cloud account.
2. **Test-verified**: Every behavior-affecting change is gated by unit and MCP protocol regression tests in CI (see [CI workflow](.github/workflows/ci.yml) and [BENCHMARKS.md](BENCHMARKS.md)).
3. **Local-first privacy**: Stores all memories in a local SQLite WAL database (`~/engram-mcp/memory.db` by default, or `ENGRAM_DB_PATH`) with daily `.db.bak` backups and zero telemetry.

---

## ✅ What you get

| Feature | Detail |
| :--- | :--- |
| **6 MCP tools over stdio** | `memory_auto_context`, `memory_smart_search`, `memory_save`, `memory_save_block`, `memory_delete`, `memory_stats` (`TOOLS` registry in `server.py`; mirrored in `server.json`). |
| **Zero runtime dependencies** | Pure Python standard library, CI-enforced (`pyproject.toml` `dependencies = []`; AST import gate in `ci.yml`). |
| **48/48 tests passing** | Full `pytest -q` suite (21 in `tests/` + 27 CLI tests); CI runs it on Python 3.11/3.12 × ubuntu/macos. |
| **Sub-millisecond operations** | 0.009 ms save / 0.021 ms search — raw SQLite FTS5 baseline, auto-refreshed weekly ([BENCHMARKS.md](BENCHMARKS.md)). |
| **Linear memory decay** | −1 importance/day after 30 days without access, floor 1, hourly throttle (`server.py:93–100`). |
| **Daily self-backups** | Native `sqlite3.backup()` → `memory.db.bak` with a 24h gate (`server.py:102–124`). |
| **Path-traversal hardening** | Symlinked DB paths refused; `chmod 0600` on DB and backup (`server.py:58–61, 80–81, 111–114`; regression-tested in `tests/test_correctness.py`). |
| **Strict MCP handshake** | Requests before `initialize` rejected with −32002; tool args schema-validated with −32602 before dispatch (`server.py:462–525`; `tests/test_hardening.py`). |
| **Content-addressed dedup** | id = `sha1(content)[:16]` with upsert, plus conflict warnings when a save overlaps an existing memory (`server.py:133–134, 275–302`). |

---

## Verified benchmarks

Measured on `ubuntu-latest` / Python 3.12, auto-run weekly by GitHub Actions (last updated 2026-12-07). *Scope: raw SQLite FTS5 baseline (standalone script) — not the full `memory_save` / `memory_smart_search` server code path.*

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
python3 src/episoda_core_mcp/engram.py stats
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

## 🏗 Architecture

```
┌──────────────────────────────────────────────────────────┐
│        MCP client (Claude Code / Cursor / Zed)            │
└──────────────┬──────────────────────────┬────────────────┘
                 │ JSON-RPC 2.0 stdio       │ shell
                 ▼                          ▼
┌─────────────────────────────┐  ┌──────────────────────────┐
│ server.py — main() L612     │  │ engram.py — main() L370  │
│  initialize → -32002 guard  │  │  save search recall list │
│  tools/list → TOOLS L371    │  │  stats delete export     │
│  tools/call → validate L462 │  │  import tui (curses)     │
└──────────────┬──────────────┘  └────────────┬─────────────┘
                 ▼                              ▼
┌──────────────────────────────────────────────────────────┐
│ get_db() L54 · WAL · 10s timeout · chmod 0600            │
│ SQLite  ~/engram-mcp/memory.db   (or ENGRAM_DB_PATH)     │
│  ├─ memories      id = sha1(content)[:16]                │
│  ├─ memories_fts  FTS5 porter+unicode61                  │
│  ├─ triggers ai/ad/au → FTS sync                      │
│  └─ memory.db.bak  daily via sqlite3.backup()            │
│ decay: −1 imp/day if idle > 30d · floor 1 · 1h throttle  │
└──────────────────────────────────────────────────────────┘
```

*Data flow from MCP client to on-disk SQLite store; module and line references per `src/episoda_core_mcp/server.py` (v1.1.0).*

---

## 🆕 What's new in 1.1.0

- Renamed the server identity `engram-mcp` → `episoda-core-mcp` (JSON-RPC `serverInfo.name` and all stderr log prefixes).
- Documentation corrected: default DB path (`~/engram-mcp/memory.db`) and decay wording — importance decays linearly; only the BM25 recency factor is exponential.
- Repo hygiene: removed the duplicate `episoda.py` module and a merge-artifact Contributing paragraph.

---

## Troubleshooting

- **Database is locked**: `server.py` enables SQLite `PRAGMA journal_mode=WAL` with a 10s timeout. If multiple writers contend on a slow disk, retry the operation, or verify no stale process holds an exclusive lock on `ENGRAM_DB_PATH`.
- **FTS5 missing or malformed query**: If SQLite FTS5 is unavailable or a query has invalid FTS5 syntax, `memory_smart_search` automatically falls back to escaped `LIKE` substring matching.
- **Symlinked `ENGRAM_DB_PATH`**: `server.py` refuses to open a symlinked database path for security. Point `ENGRAM_DB_PATH` to a regular file path.

---

## Honest Limitations

- **Keyword search only**: Uses SQLite FTS5 + BM25 with `LIKE` fallback. There are no dense vector embeddings nor knowledge-graph traversal (use [EpisodAI](https://github.com/lalithbuilds/episodai) for those).
- **Linear decay, not exponential**: Importance decreases linearly (`-1` per day after 30 days of inactivity), not via an exponential curve.
- **Single-machine SQLite**: Designed for local single-user / multi-client stdio workflows on one machine.

---

## Competitive Comparison (GitHub Stars as of 2026-12-11)

| Feature | **Episoda Core MCP** | `mem0` (70,337 ★) | `cognee` (33,947 ★) | `letta` (25,711 ★) | `doobidoo/mcp-memory-service` (2,204 ★) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Dependencies** | **Zero (Python stdlib)** | Cloud / heavy stack | Heavy Python + LLM/graph deps | Full agent framework + DB | Python + `sqlite-vec` + ML stack |
| **Offline / No API Keys** | **Yes (100% offline)** | Cloud-first / API keys | Needs LLM/embedding keys | Needs LLM API keys | Local, heavier ML install |
| **Retrieval Engine** | SQLite FTS5 + BM25 (`LIKE` fallback) | Cloud vector / graph | Vector + graph | Multi-tier agent memory | `sqlite-vec` + graph |
| **Privacy** | **Local SQLite, zero telemetry** | Hosted cloud option | Depends on LLM provider | Depends on LLM provider | Local SQLite |

---

## Roadmap

- Evaluate bumping the pinned MCP `protocolVersion` (`2024-11-05`) when stdio clients converge on a newer spec revision.
- Track cancellation of in-flight tool calls (`notifications/cancelled` is currently accepted as a no-op).
- Re-run the weekly benchmark through the actual `memory_save` / `memory_smart_search` server code path (see the scope note in [BENCHMARKS.md](BENCHMARKS.md)).
- See [CONTRIBUTING.md](CONTRIBUTING.md) for good-first-issues and development guidelines.

## License

MIT — See [LICENSE](LICENSE).

---

Built and maintained by [Lalith Alpuri](https://github.com/lalithbuilds) · The full stack: [EpisodAI](https://github.com/lalithbuilds/episodai) (flagship: `sqlite-vec` ANN + graph RRF memory) · [lalithbuilds.github.io](https://lalithbuilds.github.io/) (all projects)

If this saves you time, a star ⭐ helps others find it.

---

MCP registry name: `mcp-name: io.github.lalithbuilds/episoda-core-mcp`
