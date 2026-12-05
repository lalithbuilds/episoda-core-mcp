# Contributing to Episoda Core MCP

Thank you for contributing! Episoda Core MCP is intentionally **zero-dependency pure Python 3 standard library**.

## Setup & Verification

```bash
git clone https://github.com/lalithbuilds/episoda-core-mcp.git
cd episoda-core-mcp
python3 -m pytest -q
ruff check server.py engram.py tests/
```

## Rules for Contributors

- **Zero third-party imports** in `server.py` and `engram.py` (enforced by CI).
- **Every behavior-affecting change** must include a regression test in `tests/`.
- **Conventional commits** (`fix:`, `feat:`, `docs:`, `test:`, `refactor:`).

## Good First Issues

1. Add MCP `notifications/cancelled` cancellation-token tracking for in-flight search queries.
2. Add `engram.py tui` keyboard shortcut help overlay (`?`).
3. Add a CLI `--limit` validation test for `engram.py search` with `0` and negative values.
