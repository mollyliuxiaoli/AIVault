---
type: knowledge
scope: global
tags: [skills, agents, inventory, architecture]
created: 2026-05-09T17:50:00+08:00
source: openclaw-main
confidence: high
---

# Skills 现状分析与整理方案

## 📊 Skills 的三层结构

OpenClaw 的 Skills 分三层，从上到下作用域递减：

```
┌─────────────────────────────────────────────────┐
│  第 1 层：系统级（53 个）                         │
│  路径: /usr/local/lib/node_modules/openclaw/skills/ │
│  范围: 所有 Agent 都可用                          │
│  状态: 按需加载（Agent 遇到匹配任务时自动读取）      │
│  管理: 随 openclaw npm 包更新，用户不直接改         │
├─────────────────────────────────────────────────┤
│  第 2 层：用户级（2 个）                          │
│  路径: ~/.openclaw/skills/                       │
│  范围: 所有 Agent 都可用                          │
│  状态: 按需加载                                   │
│  管理: 用户自己安装/创建                           │
├─────────────────────────────────────────────────┤
│  第 3 层：Agent 级（4 个）                        │
│  路径: ~/.openclaw/agents/<agent>/skills/        │
│  范围: 仅该 Agent 可用                            │
│  状态: 按需加载                                   │
│  管理: 用户/Agent 自己安装                        │
└─────────────────────────────────────────────────┘
```

## 📋 当前实际安装情况

### 第 1 层：系统级（53 个，全局共享）

| 分类 | Skills |
|------|--------|
| **编码** | coding-agent, gh-issues, github, skill-creator, acp-router |
| **飞书** | feishu-doc, feishu-drive, feishu-perm, feishu-wiki |
| **工具** | mcporter, nano-pdf, video-frames, weather, healthcheck |
| **设备** | node-connect, canvas |
| **通信** | discord, slack, bluebubbles, imsg (iMessage), signal, whatsapp, telegram... |
| **效率** | apple-notes, apple-reminders, bear-notes, notion, obsidian, things-mac, trello |
| **媒体** | sag (TTS), spotify-player, voice-call, camsnap, peekaboo, songsee |
| **其他** | gemini, openai-whisper, follow-builders, himalaya (email), tmux, summarize... |

**这些已经对所有 Agent 共享了，不需要额外配置。**

### 第 2 层：用户级（2 个，全局共享）

| Skill | 路径 | 用途 |
|-------|------|------|
| **follow-builders** | ~/.openclaw/skills/follow-builders/ | AI 行业动态摘要 |
| **xiaohongshu-skills** | ~/.openclaw/skills/xiaohongshu-skills/ | 小红书笔记创作+发布 |

**这两个也已经对所有 Agent 共享。**

### 第 3 层：Agent 级（4 个，不共享）

| Skill | 所属 Agent | 用途 | 是否可提升为全局 |
|-------|-----------|------|----------------|
| **tikhub-api-skill** | main | 社交媒体 API 查询 | ✅ 可以 |
| **tikhub-api-skill** | douyin-content-bot | 同上（**完全相同的副本**） | ✅ 应该 |
| **douyin-search** | douyin-content-bot | 抖音搜索 | ⚠️ 可考虑 |
| **book-workflow** | douyin-content-bot | 读书号内容工作流（代码项目） | ❌ 专用的 |

**问题：tikhub-api-skill 被复制了两份，内容完全相同，应该提升到用户级。**

## 🎯 整理建议

### 立即可做：去重

```
现在：main/skills/tikhub-api-skill/ + douyin-content-bot/skills/tikhub-api-skill/
改为：~/.openclaw/skills/tikhub-api-skill/（用户级，全局共享）
删除：两个 Agent 级的副本
```

### 考虑做：douyin-search 提升为全局

如果其他 Agent 也可能需要搜索抖音内容，可以提升到 `~/.openclaw/skills/`。但如果是 douyin-content-bot 专用的逻辑，保持现状也行。

### 不动：book-workflow

这是一个完整的 Python 项目（代码+配置+状态机），绑定在 douyin-content-bot 的业务逻辑上，不适合全局化。

## ❓ 能不能让所有 Skills 都变成系统级全局共享？

**答案：可以，但不一定有必要。**

| 方案 | 做法 | 优点 | 缺点 |
|------|------|------|------|
| **A. 全放用户级** | 所有 skill 放 `~/.openclaw/skills/` | 所有 Agent 共享，装一次 | 通用 skill 和专用 skill 混在一起 |
| **B. 保持三层** | 共用的放用户级，专用的放 Agent 级 | 职责清晰，减少噪音 | 需要记住哪些在哪 |
| **C. 全放系统级** | 修改 npm 包内的 skills | 随 openclaw 更新会丢 | ❌ 不推荐 |

**推荐方案 A**：对你来说简单最重要。除了 book-workflow 这种业务绑定的，其他的都放 `~/.openclaw/skills/`。

### 以后安装新 Skill 的标准流程

```bash
# 全局共享的 Skill（推荐）
~/.openclaw/skills/<skill-name>/SKILL.md

# 专用 Skill（仅特定 Agent 需要）
~/.openclaw/agents/<agent>/skills/<skill-name>/SKILL.md
```

**默认装全局，除非明确知道只给某个 Agent 用。**

## 🔄 跨工具共享的情况

| 维度 | OpenClaw | Claude Code | Codex CLI |
|------|----------|-------------|-----------|
| **Skills** | ✅ 三层体系 | ❌ 无 Skill 概念 | ❌ 无 Skill 概念 |
| **Plugins** | ❌ | ✅ 有插件系统 | ❌ |
| **MCP Servers** | ✅ | ✅ | ✅ |
| **CLI 工具** | ✅ | ✅ | ✅ |

**关键结论：**
- Skills 是 OpenClaw **独有的概念**，Claude Code 和 Codex 没有
- MCP 是**跨工具共享的唯一通道**（已通过 AIVault MCP 实现）
- Skills 不能也不需要让 Claude Code/Codex 用，因为它们的架构不同
- 未来如果要共享能力，应该把 Skill 的核心逻辑封装成 **MCP Server**

---

*创建于 2026-05-09 | 由 openclaw-main 生成*
