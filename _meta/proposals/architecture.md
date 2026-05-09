---
type: knowledge
scope: global
tags: [architecture, design, system]
created: 2026-05-09
source: openclaw-main
confidence: high
---

# AIVault 架构设计

## 设计目标

构建一个**个人 AI 共享记忆系统**，解决以下痛点：

1. **记忆散落** — 多个 AI Agent（OpenClaw × 8、Claude Code、Codex、Hermes、GPT、Gemini）各有各的记忆，互不互通
2. **多机隔离** — 三台电脑独立运行，上下文完全割裂
3. **无法复用** — 一个 Agent 学到的经验无法被其他 Agent 利用
4. **难以维护** — 没有统一的记忆管理、检索、整理机制

## 架构分层

```
┌─────────────────────────────────────────┐
│           AI Agents (消费者)              │
│  OpenClaw │ Claude Code │ Codex │ Hermes │
├─────────────────────────────────────────┤
│         MCP (Model Context Protocol)     │
│         统一读写接口 :8765/mcp            │
├─────────────────────────────────────────┤
│         memsearch (语义检索层)            │
│    ┌──────────┐  ┌──────────────────┐   │
│    │ 向量索引  │  │ Markdown 全文索引 │   │
│    └──────────┘  └──────────────────┘   │
├─────────────────────────────────────────┤
│    Obsidian Vault (AIVault/)            │
│    ┌─────────┬──────────┬────────────┐  │
│    │ _memory │ _knowledge│ _compiled │  │
│    │ 原始记忆 │ 结构化知识 │ LLM编译   │  │
│    └─────────┴──────────┴────────────┘  │
├─────────────────────────────────────────┤
│    Git (多机同步 + 版本控制)              │
└─────────────────────────────────────────┘
```

## 各组件职责

| 组件 | 职责 | 替代成本 |
|------|------|----------|
| **AIVault (Obsidian)** | 唯一事实源，Markdown 文件存储 | 低（纯文件） |
| **memsearch** | 语义检索接口，MCP server | 中（需重建索引） |
| **向量库** | 向量存储与相似度搜索 | 低（可从 Markdown 重建） |
| **MCP** | Agent 统一读写协议 | 中（需重新配置各 Agent） |
| **Git** | 多机同步、版本历史 | 极低 |
| **LLM cron** | 定期知识编译、去重、提炼 | 中（需要调度机制） |

## 设计决策

### 为什么用 Markdown 而不是数据库？

- 人类可读、可编辑
- Git 友好（diff、merge）
- 工具无关（任何编辑器都能打开）
- 删除数据库不丢数据

### 为什么用 memsearch 而不是直接文件搜索？

- 语义搜索 > 关键词搜索
- Agent 可以用自然语言查询
- MCP 协议是 Agent 互操作的标准

### 为什么 scope 分层而不是全共享？

- 避免信息污染（项目 A 的细节干扰项目 B）
- 隐私隔离（敏感信息仅特定 Agent 可见）
- 减少上下文噪音

### 为什么 Git 而不是 iCloud/同步盘？

- 版本历史完整
- 冲突解决机制成熟
- 可在终端操作（Agent 友好）
- 支持 hook 自动化

## 多机方案

```
机器 A (主力) ←── push/pull ──→ Git Remote (GitHub/Gitea)
机器 B (办公) ←── push/pull ──→ Git Remote
机器 C (其他) ←── push/pull ──→ Git Remote
```

每台机器：
- 本地跑 memsearch + 向量库
- 共享 Markdown 文件（通过 Git）
- 向量索引各机独立（可从 Markdown 重建）

## 未来扩展

- [ ] Dataview 查询（Obsidian 插件）
- [ ] 自动 memory consolidation（cron 定期执行）
- [ ] LLM WIKI 编译流水线
- [ ] 飞书文档双向同步
- [ ] 移动端访问方案

---

*创建于 2026-05-09 | v1.0*
