# AIVault 记忆系统

> Hermes 通过文件系统连接 AIVault 个人共享记忆系统

## 访问方式

Hermes 可以直接读写以下目录：

```
~/Documents/AIVault/
├── _memory/agents/hermes/    ← 你的记忆存在这里
├── _memory/agents/           ← 所有 Agent 的记忆（可读）
├── _knowledge/               ← 结构化知识库（可读）
├── _compiled/                ← LLM 编译后的知识（可读）
├── _incoming/                ← 待整理的导入数据
└── _meta/todo.md             ← 全局待办
```

## 读写规则

1. **写入自己的记忆**：往 `_memory/agents/hermes/memories/` 写 Markdown 文件
2. **读取其他 Agent 的记忆**：直接读取 `_memory/agents/*/` 下的文件
3. **搜索知识**：读取 `_knowledge/` 和 `_compiled/` 目录
4. **同步周期**：每小时自动同步 Hermes ↔ AIVault

## 语义搜索

AIVault 有语义索引（112 chunks, 44 files），支持自然语言搜索。
MCP 接口（待 Hermes 修复 StdioServerParameters bug 后启用）：
- `search_memory` — 语义搜索
- `read_file` — 读取文件
- `write_file` — 写入文件

当前可通过文件系统直接访问所有内容。

## 文件格式

新记忆建议使用 frontmatter：

```yaml
---
type: memory
scope: global
tags: [hermes]
created: 2026-05-10
source: hermes
---
```
