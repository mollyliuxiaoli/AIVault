---
type: knowledge
scope: global
tags: [skills, tools, reference, inventory]
created: 2026-05-09T18:20:00+08:00
source: openclaw-main
confidence: high
---

# Skills & 工具详解手册

> 人可查、AI 可用的完整工具参考。覆盖 OpenClaw + Claude Code + Codex CLI。

---

## 一、OpenClaw Skills（技能）

### 1. 系统级 Skills（53个，按需自动加载，所有 Agent 共享）

#### 🧩 acp-router
**用途：** 路由 ACP harness 请求到各种编码 Agent
**核心能力：**
- 自动识别「在 Claude Code/Codex/Cursor 里做」的意图
- 两条路径：OpenClaw ACP runtime（默认）或直接 acpx CLI
- 支持 15+ 编码 Agent：Pi, Claude Code, Codex, Cursor, Copilot, OpenCode, Gemini CLI, Qwen, Kiro, Kimi 等
**可用指令/工作流：**
- 自动触发（用户说"用 Claude Code 跑一下"时）
- `sessions_spawn` 创建 ACP 会话 → 后台运行 → 自动回报结果

#### 📄 feishu-doc
**用途：** 飞书文档读写操作
**核心能力：**
- 读取飞书 docx 文档（纯文本 + 结构化块）
- 写入/替换文档内容（Markdown 格式）
- 追加内容、创建表格、上传图片
- 文档内文本着色
**可用指令/工作流：**
- `feishu_doc(action="read", doc_token="xxx")` → 读取文档
- `feishu_doc(action="write", doc_token="xxx", content="# 标题\n内容")` → 写入
- `feishu_doc(action="append", doc_token="xxx", content="追加内容")` → 追加
- `feishu_doc(action="create", title="新文档")` → 创建文档
- `feishu_doc(action="list_blocks", doc_token="xxx")` → 列出块结构
- URL 格式：`https://xxx.feishu.cn/docx/ABC123` → token = `ABC123`

#### 📁 feishu-drive
**用途：** 飞书云盘文件管理
**核心能力：**
- 列出文件/文件夹
- 创建文件夹、移动、删除
- 管理文件评论
**可用指令/工作流：**
- `feishu_drive(action="list")` → 根目录
- `feishu_drive(action="list", folder_token="fldcnXXX")` → 指定文件夹
- `feishu_drive(action="create_folder", name="新文件夹")` → 创建
- `feishu_drive(action="move", file_token="xxx", folder_token="yyy")` → 移动
- `feishu_drive(action="delete", file_token="xxx")` → 删除

#### 🔐 feishu-perm
**用途：** 飞书文档权限管理
**核心能力：**
- 列出协作者
- 添加/移除协作者
- 设置权限级别（编辑/阅读/评论）
- 支持通过邮箱、用户ID、部门添加
**可用指令/工作流：**
- `feishu_perm(action="list", token="xxx", type="docx")` → 列出协作者
- `feishu_perm(action="add", token="xxx", type="docx", member_type="email", member_id="user@example.com", perm="edit")` → 添加
- `feishu_perm(action="remove", token="xxx", type="docx", member_id="xxx")` → 移除

#### 📚 feishu-wiki
**用途：** 飞书知识库导航
**核心能力：**
- 列出知识空间
- 浏览知识库节点树
- 创建/移动/重命名节点
**可用指令/工作流：**
- `feishu_wiki(action="spaces")` → 列出知识空间
- `feishu_wiki(action="nodes", space_id="7xxx")` → 列出节点
- `feishu_wiki(action="get", token="ABC123")` → 获取节点详情
- `feishu_wiki(action="create", space_id="7xxx", title="新页面")` → 创建
- URL 格式：`https://xxx.feishu.cn/wiki/ABC123` → token = `ABC123`

#### 🧑‍💻 coding-agent
**用途：** 委派编码任务给 Codex / Claude Code / Pi
**核心能力：**
- 后台 spawn 编码 Agent 执行复杂任务
- 支持 PTY 模式（Codex/Pi）和 --print 模式（Claude Code）
- 适用于：构建新功能、PR 审查、大规模重构、迭代编码
- 不适用于：简单修改（直接 edit）、读代码（用 read tool）
**可用指令/工作流：**
- 识别编码任务 → 选择合适的 Agent → spawn → 监控 → 报告结果
- Claude Code 模式：`claude --print --permission-mode bypassPermissions`
- Codex/Pi 模式：PTY=true 交互式

#### 🐛 gh-issues
**用途：** GitHub Issues 自动处理 + PR 提交
**核心能力：**
- 拉取 GitHub Issues
- 自动派子 Agent 实现修复
- 自动开 PR
- 监控 PR review 评论并响应
- 支持并行处理多个 Issue
**可用指令/工作流：**
- `/gh-issues owner/repo --label bug --limit 5` → 处理 Bug issues
- `/gh-issues owner/repo --milestone v1.0` → 按里程碑筛选
- `/gh-issues --watch --interval 5` → 持续监控模式
- `/gh-issues --dry-run` → 预览不执行
- 6阶段流程：获取Issues → 拆解计划 → 派子Agent → 实现修复 → 开PR → 处理Review

#### 🐙 github
**用途：** GitHub 操作 via `gh` CLI
**核心能力：**
- 查看 PR 状态 / CI 结果
- 创建/评论 Issues
- 列出/筛选 PRs 和 Issues
- 查看 CI run 日志
**可用指令/工作流：**
- `gh pr list --state open` → 列出 PR
- `gh issue create --title "xxx" --body "xxx"` → 创建 Issue
- `gh run view <id> --log` → 查看 CI 日志
- `gh api repos/{owner}/{repo}/...` → API 查询

#### 🛡️ healthcheck
**用途：** 主机安全审计 + 加固建议
**核心能力：**
- 评估主机安全状况
- 防火墙/SSH/更新加固建议
- 风险等级配置
- 版本状态检查
**可用指令/工作流：**
- 自动触发（用户提到安全审计时）
- 6阶段流程：模型自检 → 环境评估 → 基线扫描 → 风险分级 → 加固建议 → 定期cron

#### 📦 mcporter
**用途：** MCP 服务器管理/调用工具
**核心能力：**
- 列出、配置、认证 MCP 服务器
- 直接调用 MCP 工具（HTTP 或 stdio）
- 配置编辑、CLI/类型生成
**可用指令/工作流：**
- `mcporter list` → 列出服务器
- `mcporter call <server> <tool> [args]` → 调用工具
- `mcporter config` → 管理配置

#### 📑 nano-pdf
**用途：** 自然语言编辑 PDF
**核心能力：**
- 用自然语言指令修改 PDF 页面
- 无需手动操作 PDF 编辑器
**可用指令/工作流：**
- `nano-pdf edit <file> --page 1 --instruction "把标题改为红色"` → 编辑
- `nano-pdf extract <file> --pages 1-3` → 提取页面

#### 📡 node-connect
**用途：** OpenClaw 设备连接诊断
**核心能力：**
- 诊断 Android/iOS/macOS 伴侣应用的连接和配对失败
- 分析网络拓扑（同机/局域网/Tailscale/公网）
- 修复配对/认证问题
**可用指令/工作流：**
- 自动触发（设备连接失败时）
- 拓扑判断 → 端口检查 → 配对修复 → 验证

#### 🛠️ skill-creator
**用途：** 创建/改进 AgentSkills
**核心能力：**
- 从零创建新 Skill
- 审计/清理现有 Skill
- 验证 Skill 规范合规性
- 管理目录结构（references/, scripts/）
**可用指令/工作流：**
- 自动触发（用户说"创建一个 skill"等）
- 原则：简洁优先 → 只提供模型不知道的信息 → 控制 token 成本

#### 🎬 video-frames
**用途：** 视频帧/片段提取（ffmpeg）
**核心能力：**
- 从视频提取单帧或多帧
- 创建缩略图
- 提取短片段
**可用指令/工作流：**
- `ffmpeg -i input.mp4 -vf "select=eq(n\,100)" -vframes 1 frame.jpg` → 提取第100帧
- `ffmpeg -i input.mp4 -ss 00:01:30 -t 5 clip.mp4` → 提取片段

#### ☔ weather
**用途：** 天气查询
**核心能力：**
- 当前天气 + 预报
- 支持任意城市
- 无需 API key
**可用指令/工作流：**
- 自动触发（用户问天气时）
- `curl wttr.in/Beijing` → 北京天气
- 支持 Open-Meteo API 做更精确查询

---

### 2. 用户级 Skills（全局共享，~/.openclaw/skills/）

#### 🤖 follow-builders
**用途：** AI 行业动态摘要
**核心能力：**
- 追踪 Twitter/X 上顶级 AI builders 的动态
- 聚合 YouTube AI 播客内容
- 生成可读摘要
- 无需 API key，内容从中央 feed 获取
**可用指令/工作流：**
- `/ai` → 获取最新 AI 动态摘要
- 支持 cron 定时推送（OpenClaw 环境自动推送到消息渠道）

#### 📕 xhs-note-creator (xiaohongshu-skills)
**用途：** 小红书笔记创作+发布
**核心能力：**
- 自动撰写小红书风格笔记内容
- 生成精美图片卡片
- 支持一键发布到小红书
- 标题优化（20字以内、吸引眼球）
**可用指令/工作流：**
- 内容创作 → 图片卡片生成 → 发布
- 支持技术对比类、产品推荐类等多种笔记类型

#### 🔍 tikhub-api-skill
**用途：** 社交媒体数据查询（TikTok/抖音/小红书/YouTube 等）
**核心能力：**
- 搜索 TikHub API 端点
- 支持 TikTok、抖音、小红书、Lemon8、Instagram、YouTube、Twitter、Reddit
- 中英文查询
**可用指令/工作流：**
- `python api_searcher.py "user profile"` → 关键词搜索 API
- `python api_searcher.py tag:Douyin-App-V3-API` → 按分类浏览
- `python api_searcher.py popular` → 常用 API
- `python api_searcher.py tags` → 所有分类标签

#### 🎵 douyin-search
**用途：** 抖音视频关键词搜索
**核心能力：**
- 按关键词搜索抖音视频
- 支持排序（综合/最多点赞/最新）
- 支持时长过滤（0-1分钟/1-5分钟/5分钟+）
- 分页支持
**可用指令/工作流：**
- `python douyin_search.py "人类简史" --sort most_likes --duration 1-5`
- `python douyin_search.py "思想的力量" --sort latest`
- 编程接口：`DouyinSearcher().search(keyword="xxx", sort_by="most_likes", duration="1-5")`
- **前提：** Chrome 浏览器已登录 douyin.com

---

## 二、Claude Code Plugins（插件）

### 🦸 Superpowers
**用途：** AI 编码的方法论框架
**核心能力：**
- 🎯 强制 TDD：写测试→看它失败→写最少代码→通过→重构
- 🤖 子 Agent 驱动开发：每个任务派独立子 Agent 执行，两阶段审查
- 📋 自动拆解计划：把设计拆成 2-5 分钟的 bite-sized 任务
- 🔍 系统性 Debug：4 阶段根因分析法
**可用指令/工作流：**
- `/brainstorm` → 需求澄清和头脑风暴
- `/write-plan` → 计划拆解
- `/execute-plan` → 执行计划（子Agent开发）
- TDD 循环：红→绿→重构
- 代码审查 → 收尾分支

### 📐 Karpathy Guidelines
**用途：** 减少 LLM 编码错误的行为准则
**核心能力：**
- 🧠 Think Before Coding：先思考再写，明确假设，提出权衡
- ✂️ Simplicity First：最少代码解决问题，不过度工程
- 🔪 Surgical Changes：精准修改，不碰无关代码
- 🎯 Goal-Driven Execution：测试先行，可验证的成功标准
**可用指令/工作流：**
- 自动生效（编码/审查/重构时自动加载）
- 四原则：先思考 → 简单优先 → 精准修改 → 目标驱动

### 🔄 Codex Plugin
**用途：** Claude Code 与 Codex CLI 协作
**核心能力：**
- Claude Code 卡住时，转发任务给 Codex 做第二遍实现
- 共享运行时，无缝切换
- GPT-5.4 prompting 优化
**可用指令/工作流：**
- Codex Rescue：当 Claude Code 遇到困难时，自动/手动将任务转发给 Codex
- `codex-rescue` agent：薄转发层，不自己执行

---

## 三、Codex CLI Skills

### 无自定义 Skills
Codex CLI 目前没有额外的 skill 系统。通过 MCP 接入了 AIVault。

---

## 四、MCP Servers（跨 Agent 共享）

### 🧠 AIVault MCP
**用途：** 个人 AI 共享记忆系统
**核心能力：**
- `search_memory` — 语义搜索所有 Agent 的记忆
- `read_file` — 读取 AIVault 中的文件
- `write_file` — 写入新记忆/知识到 AIVault
- `list_files` — 列出文件
- `get_stats` — 索引统计
**已接入：** OpenClaw ✅ | Claude Code ✅ | Codex CLI ✅

### 🎬 tvremix MCP
**用途：** 视频混剪 API
**核心能力：**
- 视频自动混剪
- 通过 HTTP API 调用
**已接入：** OpenClaw only

### 🎵 douyin-mcp
**用途：** 抖音数据 MCP
**核心能力：**
- 抖音数据获取
**已接入：** Claude Code（仅 auto-book-laodu 项目）

---

## 五、共享矩阵速查

| 工具                   | OpenClaw | Claude Code | Codex | 共享方式        |
| -------------------- | -------- | ----------- | ----- | ----------- |
| AIVault MCP          | ✅        | ✅           | ✅     | MCP stdio   |
| tvremix MCP          | ✅        | ❌           | ❌     | 仅 OpenClaw  |
| OpenClaw Skills (53) | ✅        | ❌           | ❌     | OpenClaw 独有 |
| 用户级 Skills (4)       | ✅        | ❌           | ❌     | OpenClaw 独有 |
| Superpowers          | ❌        | ✅           | ❌     | CC 独有       |
| Karpathy             | ❌        | ✅           | ❌     | CC 独有       |
| Codex Plugin         | ❌        | ✅           | ✅     | CC↔Codex    |
| gh CLI               | ✅        | ✅           | ✅     | 系统级         |
| Ollama               | ✅        | ✅           | ✅     | 系统级         |

---

*最后更新：2026-05-09 | 由 openclaw-main 自动整理*
