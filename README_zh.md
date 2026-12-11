<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=cylinder&color=gradient&customColorList=1,2&height=180&section=header&text=Episoda%20Core%20MCP&fontSize=75&fontAlignY=45&animation=scaleIn&fontColor=ffffff&desc=零外部依赖%20%7C%20纯%20Python%20标准库%20%7C%2048%2F48%20测试通过&descAlignY=65&descAlign=62" width="100%"/>

  <br>

  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
  [![English Docs](https://img.shields.io/badge/English-README-blue?style=for-the-badge)](README.md)
  [![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen?style=for-the-badge&logo=python)](https://www.python.org/)
</div>

<br>

> ⚡ **需要向量检索与知识图谱？**  
> 如果您需要 `sqlite-vec` ANN 向量检索、RRF 混合检索、知识图谱与 Obsidian 同步，请参阅 [**EpisodAI**](https://github.com/lalithbuilds/episodai)。

**Episoda Core MCP** 是一个零外部依赖、完全离线的纯 Python 标准库 MCP 记忆服务器，暴露 6 个工具，使用 SQLite FTS5 + BM25（带 `LIKE` 回退）存储本地持久化记忆，已通过 **48/48 单元测试**，零遥测。

### 🌟 核心特性
1. **纯标准库（0 依赖、完全离线）：** 仅依赖纯 Python 3 标准库（零第三方导入，CI 强制校验），无需 `pip install`、无需 API Key、无需 Docker。
2. **测试验证（48/48）：** 附带 48 个通过的单元测试（CI 覆盖 Python 3.11/3.12 × ubuntu/macOS）。
3. **本地隐私与线性时间衰减：** 所有数据保存在本地 SQLite WAL 数据库（`~/engram-mcp/memory.db`）并自动备份；超过 30 天未访问的记忆按每天重要度 `-1` 进行**线性时间衰减**（最低降至 1）。
4. **内置交互式终端 CLI 与 TUI：** 通过 `python3 src/episoda_core_mcp/engram.py tui` 或 `save` / `search` / `recall` / `list` / `stats` / `delete` / `export` / `import` 命令行直接管理记忆。

---

## ⚡ 快速配置 (Claude Code / Cursor)

在 Cursor 的 `~/.cursor/mcp.json` 中配置：
```json
{
  "mcpServers": {
    "episoda-core": {
      "command": "python3",
      "args": ["/你的本地路径/episoda-core-mcp/src/episoda_core_mcp/server.py"]
    }
  }
}
```

或者使用 Claude Code CLI 一键挂载：
```bash
claude mcp add episoda-core python3 /你的本地路径/episoda-core-mcp/src/episoda_core_mcp/server.py
```

---

## 📜 开源协议
MIT 开源许可证 · 由 [Lalith Alpuri](https://github.com/lalithbuilds) 研发构建。
