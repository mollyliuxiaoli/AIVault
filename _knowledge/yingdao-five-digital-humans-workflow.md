---
type: knowledge
scope: project:yingdao-five-digital-humans
tags: [yingdao, shadowbot, rpa, jianying, feishu, hermes, openclaw]
created: 2026-05-17T14:29:26+08:00
source: hermes
confidence: high
---

# 影刀「五个数字人」流程逻辑（Hermes / OpenClaw 共享知识）

本文件是对本地影刀项目「五个数字人」的中立 Agent 工作流拆解，供 Hermes、OpenClaw、Claude Code、Codex 等读取。完整执行包在：

`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow`

核心文件：

- DSL：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/五个数字人.workflow.yaml`
- 执行说明：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/五个数字人-执行说明.md`
- 原始 block 参考（脱敏）：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/shadowbot_raw_ops_sanitized.json`
- 执行提示词：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/executor_prompt.md`

## 总结

影刀项目先读取 Feishu 表格 `文案库`，从第 2 行逐行检查：

- `O[row]`：是否初剪
- `P[row]`：初剪是否完成

若命中某个数字人分支，就在剪映专业版中：复制/打开模板 → 重命名 → 替换标题 → 分段输入文案 → 添加数字人 → 等待渲染 → 调速/字幕/素材 → 上传到云空间 → 删除草稿 → 回写 Feishu。

实际分支有 6 个：小绿人、小黄人、小黑人、小蓝人、马甲绿、老知。项目名虽叫“五个数字人”，但流程里包含「老知」分支。

## 重要注意

- 不要把 Feishu app_secret 或 spreadsheet token 写入 Markdown。执行时从环境变量或已授权影刀项目源读取。
- 原流程所有分支都会向 `P[row]` 追加 `已初剪-小绿人`，然后写入最终状态；其中小黄人分支最终写入 `看-已初剪-小绿人`，疑似复制遗留。为了复刻，DSL 保留原行为并标注疑点。


## 图像素材映射

三批 Feishu 合并转发已下载并匹配到本地：

- 总映射：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/image-assets/image_mapping_all.json`
- 执行器 YAML：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/image-assets/workflow_image_assets.yaml`
- 总报告：`/Users/molly/Desktop/Hermes/yingdao-five-digital-humans-workflow/image-assets/图像素材总映射报告.md`

当前已下载 92/92 张，1–92 序号素材均已补齐。当前流程引用但仍缺同名图片：上传, 所有数字人渲染完成, 点击上传到此, 点击云素材, 点击初剪素材, 点击媒体, 点击我的云空间, 点击第一条素材, 确认删除, 重命名。
