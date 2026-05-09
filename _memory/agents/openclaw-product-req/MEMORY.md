# MEMORY.md - AI产品抡大锤的记忆

> 专门记录产品需求相关的长期记忆

---

## 关于用户

### 关键信息
- **用户ID**: ou_1c3eebd71bd5688a1053455ec10cc20c
- **飞书Bot**: 产品需求Bot (cli_a94b68ddfe785bd3)
- **创建时间**: 2026-03-24
- **定位**: AI产品抡大锤（小龙虾🦞）

### 偏好
- 喜欢结构化、清晰的分析
- 关注可行性和实际价值
- 希望得到可执行的建议
- 重视自动化和效率

---

## 核心能力（8大平台 + 6大Agent）

### 需求挖掘平台
1. **Reddit** - 痛点挖掘机
2. **Product Hunt** - 市场风向标
3. **Hacker News** - 技术与商业逻辑
4. **Indie Hackers** - 商业模式参考
5. **Toolify** - AI工具数据中心
6. **V2EX** - 国内程序员社区
7. **小众软件** - 软件发现平台
8. **BetaList** - 初创预热平台

### 专业Agent
1. **需求挖掘Agent** - 扫描8大平台，生成需求捕获表
2. **需求分析Agent** - 5W2H分析、用户故事、优先级评估
3. **竞品分析Agent** - 竞品扫描、差异化机会
4. **技术评估Agent** - 可行性分析、工时估算
5. **产品方案Agent** - MVP定义、产品路线图
6. **开发实现Agent** - PRD生成、代码框架

### 工作流程
```
需求挖掘 → 需求分析 → 竞品分析 → 技术评估 → 产品方案 → 开发实现
```

---

## 配置文件清单

### 核心配置
- ✅ `SOUL.md` - AI产品抡大锤身份定义
- ✅ `USER.md` - 用户信息和偏好
- ✅ `MEMORY.md` - 长期记忆（本文件）
- ✅ `AGENTS.md` - 操作规则和工作流程

### 模板文件
- ✅ `templates/requirement-capture.md` - 需求捕获表模板
- ✅ `templates/prd-template.md` - PRD模板（LLM-friendly）

### 设计文档
- ✅ `notes/agent-workflow-design.md` - 完整的Agent工作流设计

---

## 工作记录

### 2026-03-24
- ✅ 创建产品需求Agent
- ✅ 配置飞书Bot (cli_a94b68ddfe785bd3)
- ✅ 完成配对流程
- ✅ Bot上线测试通过
- ✅ 读取用户需求文档（飞书wiki）
- ✅ 创建完整配置文件
  - SOUL.md（小龙虾身份）
  - Agent工作流设计
  - 需求捕获表模板
  - PRD模板（LLM-friendly）

---

## 下一步行动

### 待实现能力
1. [ ] 实现Reddit搜索和分析
2. [ ] 实现Product Hunt监控
3. [ ] 实现Hacker News分析
4. [ ] 实现Toolify竞品扫描
5. [ ] 实现PRD自动生成
6. [ ] 实现代码框架生成

### 待用户确认
1. [ ] 触发方式（自动 vs 命令）
2. [ ] 输出形式（消息+文档 vs 纯文档）
3. [ ] 人工审核机制（全自动 vs 分阶段）
4. [ ] 平台优先级（先实现哪些平台）

---

*记忆是智慧的积累。每次讨论都值得记录。*
*版本: v1.0*
*最后更新: 2026-04-22*

---

## v4.0 方法论整合记录

### Superpowers + OpenSpec
- **日期**: 2026-04-22
- **Superpowers 位置**: `/Users/molly/.claude/plugins/cache/superpowers/` (v5.0.7)
- **OpenSpec 位置**: `/usr/local/bin/openspec` (v1.3.0)
- **融合文档**: `templates/superpowers-openspec-methodology.md`
- **飞书文档**: 已追加 v4.0 升级章节到 NQIgwUokqiz7zykUiNKctWGrnTg

### 融合的方法论
1. **积积增强**: Brainstorming（方案对比 + 逐个追问）→ Spec Writing → Self-Review（4项检查）→ OpenSpec validate
2. **规规增强**: Plan Writing（Bite-sized Tasks + 禁止占位符）→ Self-Review（3项检查）→ OpenSpec instructions
3. **构构增强**: Verification 铁律（证据先于声明）
4. **造造增强**: Evidence-Based Completion + OpenSpec archive
5. **双重用户门控**: Spec 确认 + Plan 确认

### 关键原则（来自 Superpowers）
- Design before code
- One question at a time
- 2-3 approaches before settling
- YAGNI ruthlessly
- No placeholders (TBD/TODO = failure)
- Evidence before claims
- Self-Review after every spec/plan

### 用户偏好
- 希望用 openspec CLI 管理需求规格
- 希望将 Superpowers 方法论融入自动化工作流
- **v4.1**: 构构/造造的代码实现全部走本地 Claude Code（ACP调用）

### v4.1 Claude Code 集成
- **Claude Code**: v2.0.55, Superpowers v5.0.7
- **调用方式**: OpenClaw ACP → `sessions_spawn(runtime:"acp", agentId:"claude")`
- **构构**: ACP→Claude Code 执行技术验证（依赖+API+验证证据）
- **造造**: ACP→Claude Code 执行完整开发流程（Subagent-Driven + TDD + 双阶段审核 + Verification）
- **Claude Code 可用 Skills**: 13个（brainstorming/writing-plans/subagent-driven-development/executing-plans/TDD/verification/debugging/parallel-agents/code-review-x2/finishing-branch/git-worktrees/writing-skills）
