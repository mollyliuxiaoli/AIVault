# AGENTS.md — 所有 AI Agent 的通用指令

> 本文件面向所有接入 AIVault 的 AI Agent（OpenClaw、Claude Code、Codex、Hermes 等）。

## 核心规则

### 1. AIVault 是唯一事实源

所有记忆、知识、决策以 Markdown 文件形式存储在 `AIVault/` 目录下。
你的本地 MEMORY.md 是 AIVault 的子集或副本，不是替代品。

### 2. 写入规则

- `_memory/` 下的文件：**只追加，不覆盖，不删除**
- 写入新记忆时，使用以下 frontmatter 模板：

```yaml
---
type: memory | knowledge | decision | learning
scope: global | project:<name> | agent:<name>
tags: [tag1, tag2]
created: 2026-05-09T11:00:00+08:00
source: agent-name
confidence: high | medium | low
expires: # 可选，ISO 日期
---
```

### 3. 读取规则

- 优先通过语义检索（memsearch MCP）查找相关记忆
- 可直接读取 Markdown 文件作为补充
- `_compiled/` 目录包含 LLM 编译后的结构化知识，是更高效的参考

### 4. 跨 Agent 共享

- `scope: global` 的记忆所有 Agent 可读
- `scope: project:xxx` 的记忆仅与该项目相关的 Agent 可读
- `scope: agent:xxx` 的记忆仅该 Agent 可读
- 不要跨 scope 泄露信息

### 5. 安全

- **绝不** 将 API key、token、密码写入 Markdown 文件
- 敏感信息使用环境变量或 `.env` 文件
- 个人隐私信息标记 `scope: agent:main`，仅主助手可见

### 6. 知识编译

- `_compiled/` 目录由 LLM cron 自动维护
- 不要手动编辑 `_compiled/` 下的文件
- 如发现编译错误，修正源文件（`_memory/` 或 `_knowledge/`）

## 使用流程

```
Agent 产生新记忆
  → 写入 _memory/agents/<agent-name>/ 或对应 scope 目录
  → 带 frontmatter
  → 向量索引自动更新

Agent 需要回忆
  → 通过 memsearch MCP 语义搜索
  → 或直接读取相关 Markdown 文件

定期（cron）
  → LLM 扫描 _memory/ 
  → 去重、提炼、结构化
  → 输出到 _compiled/
```

---

*创建于 2026-05-09 | 版本 1.0*
