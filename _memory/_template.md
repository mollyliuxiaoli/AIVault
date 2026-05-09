---
type: template
scope: global
tags: [template, frontmatter]
created: 2026-05-09
source: system
---

# 记忆条目模板

> 复制此模板创建新的记忆条目。删除不需要的字段。

```yaml
---
type: memory          # memory | knowledge | decision | learning
scope: global         # global | project:<name> | agent:<name>
tags: [tag1, tag2]    # 自由标签
created: 2026-05-09T11:00:00+08:00
source: agent-name    # 产生此记忆的 Agent 名称
confidence: high      # high | medium | low
expires:              # 可选，过期日期（ISO 格式）
---

# 标题

## 内容

（在这里写下你的记忆内容）

## 上下文

（可选：补充背景信息）

## 关联

- 相关记忆：[[link-to-other-memory]]
- 相关项目：project-name
```

## type 字段说明

| type | 用途 |
|------|------|
| `memory` | 日常记录、事件、对话摘要 |
| `knowledge` | 经过验证的结构化知识 |
| `decision` | 重要的决策及其理由 |
| `learning` | 经验教训、最佳实践 |

## scope 字段说明

| scope | 可见性 | 示例 |
|-------|--------|------|
| `global` | 所有 Agent | 用户偏好、通用知识 |
| `project:xxx` | 该项目相关 Agent | 项目特定上下文 |
| `agent:xxx` | 仅该 Agent | Agent 私有状态 |

## confidence 字段说明

| confidence | 含义 |
|------------|------|
| `high` | 已验证、确定的事实 |
| `medium` | 有根据但不完全确定 |
| `low` | 猜测、待验证的信息 |
