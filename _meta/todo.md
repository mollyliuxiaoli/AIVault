---
type: decision
scope: global
tags: [todo, backlog, deployment]
created: 2026-05-09T17:45:00+08:00
source: openclaw-main
confidence: high
---

# AIVault 待办事项

## 🔴 待办（按优先级）

### P0 — 其他电脑部署
> Molly 确认理解后自行操作，或在那台电脑装 OpenClaw 后远程操作

**电脑 B/C 各需执行：**
```bash
# 1. 基础工具
brew install git ollama

# 2. Clone AIVault
git clone https://github.com/mollyliuxiaoli/AIVault.git ~/Documents/AIVault

# 3. Ollama + 嵌入模型
ollama serve &
ollama pull nomic-embed-text

# 4. Python 依赖
pip3 install ollama

# 5. 建语义索引
python3 ~/Documents/AIVault/_meta/indexer.py index

# 6.（可选）安装 OpenClaw + 配置 AIVault MCP
```

**前提：** 本机的 Ollama 和 AIVault 已经在这台电脑跑通。

---

### P1 — LLM cron 定期知识编译
- 每天凌晨扫描 `_memory/` 新文件
- LLM 做去重、提炼、结构化
- 输出到 `_compiled/`
- 增量更新语义索引

### P2 — OpenClaw 记忆自动同步到 AIVault
- cron 定期把各 Agent 的 `memory/*.md` 增量复制到 AIVault
- 运行 `indexer.py index` 增量更新索引
- git commit + push

### P3 — Obsidian Git 自动同步
- 安装 Obsidian Git 社区插件
- 配置自动 commit + push（每 30 分钟）
- 其他电脑定期 git pull

### P4 — GPT/Gemini 网页对话归档流程
- 建立一个简易工作流：复制重要对话 → 粘贴到 `_incoming/`
- 或用 Share Link 导出

---

*创建于 2026-05-09*
