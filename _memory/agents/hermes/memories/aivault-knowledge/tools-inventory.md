---
type: knowledge
scope: global
tags: [tools, mcp, skills, inventory]
created: 2026-05-09T17:00:00+08:00
source: openclaw-main
confidence: high
---

# 工具清单 — 本机 (molly的私人MacBook Pro)

> 记录所有已安装的 AI Agent、Skills、MCP、CLI 工具及其状态

---

## 📋 AI Agent 总览

| Agent | 版本 | 安装路径 | 状态 |
|-------|------|---------|------|
| OpenClaw | 2026.4.8 | /usr/local/bin/openclaw | ✅ 运行中 |
| Claude Code | 2.0.55 | /usr/local/bin/claude | ✅ 已安装 |
| Codex CLI | — | ~/.codex/ | ✅ 已安装 |
| Hermes | — | — | ❌ 未安装 |
| Ollama | 0.23.2 | /usr/local/bin/ollama | ✅ 运行中 |

## 🔧 OpenClaw Skills（技能）

### 系统内置（激活状态）

| Skill                 | 用途                                     | 可用指令                |
| --------------------- | -------------------------------------- | ------------------- |
| **acp-router**        | 路由 ACP harness 请求（Claude Code/Codex 等） | 自动触发                |
| **feishu-doc**        | 飞书文档读写                                 | `feishu_doc` tool   |
| **feishu-drive**      | 飞书云盘文件管理                               | `feishu_drive` tool |
| **feishu-perm**       | 飞书权限管理                                 | `feishu_perm` tool  |
| **feishu-wiki**       | 飞书知识库导航                                | `feishu_wiki` tool  |
| **coding-agent**      | 委派编码任务给 Codex/Claude Code/Pi           | 后台 spawn            |
| **gh-issues**         | GitHub Issues 自动处理+PR                  | `/gh-issues`        |
| **github**            | GitHub 操作（issues, PR, CI）              | `gh` CLI            |
| **healthcheck**       | 主机安全审计+加固                              | `/healthcheck`      |
| **mcporter**          | MCP 服务器管理/调用                           | `/mcporter`         |
| **nano-pdf**          | 自然语言编辑 PDF                             | `nano-pdf` CLI      |
| **node-connect**      | 设备连接诊断                                 | 自动触发                |
| **skill-creator**     | 创建/改进 AgentSkills                      | 自动触发                |
| **video-frames**      | 视频帧/片段提取（ffmpeg）                       | `ffmpeg`            |
| **weather**           | 天气查询（wttr.in / Open-Meteo）             | 自动触发                |
| **follow-builders**   | AI 行业动态摘要                              | `/ai`               |
| **xhs-note-creator**  | 小红书笔记创作+发布                             | 自动触发                |
| **tikhub-api-helper** | 社交媒体数据查询（抖音/小红书/YouTube等）              | 自动触发                |

### 自定义 Skills

| Skill                  | 所属 Agent                  | 用途             |
| ---------------------- | ------------------------- | -------------- |
| **follow-builders**    | 全局 (~/.openclaw/skills/)  | AI builders 动态 |
| **xiaohongshu-skills** | 全局 (~/.openclaw/skills/)  | 小红书笔记          |
| **tikhub-api-skill**   | main + douyin-content-bot | 社交媒体 API       |
| **douyin-search**      | douyin-content-bot        | 抖音搜索           |

### 系统内置（未激活 / 按需加载）

共 60+ 个内置 skill，包括：1password, apple-notes, apple-reminders, bear-notes, discord, gemini, github, himalaya (email), notion, obsidian, spotify, trello, voice-call, weather 等。

## 🔌 MCP Servers

### OpenClaw MCP

| Server | 类型 | 地址/命令 | 用途 |
|--------|------|----------|------|
| **tvremix** | HTTP | https://tvremix.xyz/api/mcp/v1 | 视频混剪 |
| **aivault** | stdio | python3 mcp_server.py | AIVault 记忆读写 |

### Claude Code MCP

| Server | 范围 | 用途 |
|--------|------|------|
| **aivault** | 全局 | AIVault 记忆读写 |
| **douyin-mcp** | 项目级 (auto-book-laodu) | 抖音数据 |

### Claude Code Plugins

| Plugin | 用途 |
|--------|------|
| **superpowers@superpowers-marketplace** | 增强 Claude Code 能力 |
| **andrej-karpathy-skills@karpathy-skills** | Karpathy 风格编码技能 |
| **codex@openai-codex** | Codex 集成 |

### Codex CLI MCP

| Server | 用途 |
|--------|------|
| **aivault** | AIVault 记忆读写 |

## 📦 CLI 工具

| 工具 | 路径 | 用途 |
|------|------|------|
| openclaw | /usr/local/bin/openclaw | Agent 编排 |
| claude | /usr/local/bin/claude | Claude Code CLI |
| gh | /usr/local/bin/gh | GitHub CLI |
| ollama | /usr/local/bin/ollama | 本地 LLM 推理 |
| brew | /usr/local/bin/brew | 包管理 |
| python3 | /Library/Frameworks/Python.framework/.../python3 | Python 3.14 |
| git | /usr/bin/git | 版本控制 |

## 🔄 工具共享矩阵

| 工具/Skill | OpenClaw | Claude Code | Codex CLI | 说明 |
|------------|----------|-------------|-----------|------|
| AIVault MCP | ✅ | ✅ | ✅ | 通过 MCP stdio 共享 |
| tvremix MCP | ✅ | ❌ | ❌ | 仅 OpenClaw |
| douyin-mcp | ❌ | ✅(项目级) | ❌ | 仅 Claude Code 特定项目 |
| OpenClaw Skills | ✅ | ❌ | ❌ | OpenClaw 独有 |
| CC Plugins | ❌ | ✅ | ❌ | Claude Code 独有 |
| gh CLI | ✅ | ✅ | ✅ | 系统级，均可调用 |
| Ollama | ✅ | ✅ | ✅ | 系统级，均可调用 |

**关键结论：**
- Skills 是 **Agent 独有**的，不跨 Agent 共享
- MCP Servers 是 **可共享的**，只要在对应工具里注册
- 系统级 CLI 工具（gh, git, ollama）所有 Agent 都能调用
- AIVault 是**第一个跨 Agent 共享的 MCP**

---

*最后更新：2026-05-09 | 由 openclaw-main 自动生成*
