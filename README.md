# AIVault — 个人 AI 共享记忆系统

> **唯一事实源 (Single Source of Truth)**  
> 所有 AI Agent 的记忆、知识、决策都以 Markdown 形式沉淀于此。

## 目录结构

```
AIVault/
├── _memory/                    # 原始记忆（只追加，不覆盖）
│   ├── agents/                 # 按 Agent 分目录
│   │   ├── openclaw-main/      # OpenClaw 主助手
│   │   ├── openclaw-advisor/   # 专家智囊团
│   │   ├── openclaw-be-rich/   # 理财助手
│   │   ├── openclaw-claude/    # OpenClaw Claude Agent
│   │   ├── <machine>_codex/    # Codex sessions for each computer
│   │   ├── openclaw-douyin/    # 抖音内容Bot
│   │   ├── openclaw-product-req/ # 产品需求Bot
│   │   ├── openclaw-work-assistant/ # 打工助手
│   │   ├── claude-code/        # Claude Code
│   │   ├── codex-cli/          # Codex CLI
│   │   ├── hermes/             # Hermes
│   │   ├── gpt-web/            # ChatGPT 网页导出
│   │   └── gemini-web/         # Gemini 网页导出
│   ├── preferences/            # 用户偏好
│   ├── projects/               # 项目知识
│   └── learnings/              # 经验教训
├── _knowledge/                 # 结构化知识库
├── _compiled/                  # LLM 编译产物（wiki）
├── _incoming/                  # 待整理的导入数据
├── _meta/                      # 系统元数据与设计文档
│   └── proposals/              # 架构提案
├── AGENTS.md                   # 所有 Agent 的通用指令
└── README.md                   # 本文件
```

## 规则

1. **Markdown 优先** — 所有内容以 `.md` 文件存储，使用 frontmatter 标记元数据
2. **只追加不覆盖** — `_memory/` 下的内容不删除，只追加
3. **编译产物分离** — 原始记忆在 `_memory/`，LLM 加工后的在 `_compiled/`
4. **Git 同步** — 通过 Git 在多台机器间保持同步
5. **删除向量库不丢数据** — 所有知识都有 Markdown 原文，向量索引可重建

## 组件

| 组件 | 职责 |
|------|------|
| Obsidian | 人类可读的编辑器 / 浏览器 |
| Git | 多机同步与版本控制 |
| memsearch + 向量库 | 语义检索 |
| MCP | Agent 读写接口 |
| LLM cron | 定期知识编译与整理 |

---

*创建于 2026-05-09*
