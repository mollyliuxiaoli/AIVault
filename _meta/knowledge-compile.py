#!/usr/bin/env python3
"""
knowledge-compile.py — OpenAI-backed knowledge compilation for AIVault.

Safe mode:
- Reads new/changed files under _memory/.
- Writes LLM summaries under _compiled/.
- Updates _compiled/index.md.
- Never edits original memory files.

If OPENAI_API_KEY is missing, it writes a compile task only and leaves state
unchanged so the same changes can be compiled later.
"""
import hashlib
import json
import os
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

VAULT = Path(os.path.expanduser("~/Documents/AIVault"))
STATE_FILE = VAULT / "_meta" / "compile-state.json"
MEMORY_DIR = VAULT / "_memory"
COMPILED_DIR = VAULT / "_compiled"
DAILY_DIR = COMPILED_DIR / "daily"
AGENTS_DIR = COMPILED_DIR / "agents"
INDEX_FILE = COMPILED_DIR / "index.md"

MODEL = os.environ.get("AIVAULT_OPENAI_MODEL", "gpt-5.5")
MAX_FILE_CHARS = int(os.environ.get("AIVAULT_COMPILE_MAX_FILE_CHARS", "12000"))
MAX_AGENT_CHARS = int(os.environ.get("AIVAULT_COMPILE_MAX_AGENT_CHARS", "70000"))
MAX_OUTPUT_TOKENS = int(os.environ.get("AIVAULT_COMPILE_MAX_OUTPUT_TOKENS", "5000"))


def load_state():
    if STATE_FILE.exists():
        with STATE_FILE.open(encoding="utf-8") as f:
            return json.load(f)
    return {"last_run": None, "processed_files": {}, "compiled_count": 0}


def save_state(state):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with STATE_FILE.open("w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def md5_text(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def agent_for_path(rel_path):
    parts = rel_path.split("/")
    if len(parts) >= 3 and parts[0] == "_memory" and parts[1] == "agents":
        return parts[2]
    return "_global"


def scan_new_files(state):
    """Find memory files that changed since last successful compile."""
    new_or_changed = []
    for path in sorted(MEMORY_DIR.rglob("*.md")):
        if path.name == "_template.md" or path.name.endswith(".hash"):
            continue

        rel = str(path.relative_to(VAULT))
        content = path.read_text(encoding="utf-8", errors="ignore")
        fhash = md5_text(content)

        if state["processed_files"].get(rel) != fhash:
            new_or_changed.append({
                "path": rel,
                "agent": agent_for_path(rel),
                "hash": fhash,
                "size": len(content),
                "lines": content.count("\n") + 1,
                "content": content,
            })
    return new_or_changed


def write_compile_task(new_files, today, reason=None):
    COMPILED_DIR.mkdir(parents=True, exist_ok=True)
    task_file = COMPILED_DIR / f"compile-task-{today}.md"
    by_agent = group_by_agent(new_files)

    lines = [
        f"# 知识编译任务 — {today}",
        "",
        "## 状态",
        f"- 模式：{'fallback task only' if reason else 'llm compile ready'}",
    ]
    if reason:
        lines.append(f"- 原因：{reason}")
    lines.extend([
        "",
        "## 概要",
        f"- 新增/变更文件：{len(new_files)} 个",
        f"- 涉及 Agent：{len(by_agent)} 个",
        "",
        "## 待编译文件",
        "",
    ])

    for agent, files in sorted(by_agent.items()):
        lines.append(f"### {agent}")
        for item in files:
            lines.append(f"- `{item['path']}` ({item['lines']} 行, {item['size']} 字符)")
        lines.append("")

    task_file.write_text("\n".join(lines), encoding="utf-8")
    return task_file


def group_by_agent(files):
    by_agent = defaultdict(list)
    for item in files:
        by_agent[item["agent"]].append(item)
    return dict(by_agent)


def compact_file_block(item):
    content = item["content"].strip()
    truncated = len(content) > MAX_FILE_CHARS
    if truncated:
        head = content[: MAX_FILE_CHARS // 2]
        tail = content[-MAX_FILE_CHARS // 2 :]
        content = f"{head}\n\n[...中间内容已截断...]\n\n{tail}"

    return (
        f"## File: {item['path']}\n"
        f"- lines: {item['lines']}\n"
        f"- chars: {item['size']}\n"
        f"- truncated: {str(truncated).lower()}\n\n"
        f"{content}\n"
    )


def build_agent_input(agent, files):
    blocks = []
    budget = 0
    omitted = []

    for item in files:
        block = compact_file_block(item)
        if budget + len(block) > MAX_AGENT_CHARS:
            omitted.append(item)
            continue
        blocks.append(block)
        budget += len(block)

    omitted_lines = ""
    if omitted:
        omitted_lines = "\n\n## Omitted Due To Size\n" + "\n".join(
            f"- {item['path']} ({item['lines']} lines, {item['size']} chars)"
            for item in omitted
        )

    return (
        f"# Agent: {agent}\n"
        f"# Changed files included: {len(blocks)}\n"
        f"# Changed files omitted: {len(omitted)}\n\n"
        + "\n\n---\n\n".join(blocks)
        + omitted_lines
    )


def call_openai(system_prompt, user_prompt):
    from openai import OpenAI

    client = OpenAI()
    response = client.responses.create(
        model=MODEL,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_output_tokens=MAX_OUTPUT_TOKENS,
    )
    return response.output_text.strip()


def compile_agent(agent, files, today):
    system_prompt = (
        "你是 AIVault 的记忆编译器。你的任务是从原始 memory 中提炼知识，"
        "但绝不能要求或尝试改写原始 memory。输出必须是中文 Markdown，"
        "精炼、可检索、适合 Obsidian 阅读。区分长期事实、决策、任务、偏好、"
        "项目上下文、待确认事项和噪音。不要编造输入里没有的信息。"
    )
    user_prompt = f"""
请为 Agent `{agent}` 编译 {today} 的新增/变更 memory。

输出格式必须包含：

---
type: compiled
scope: agent
agent: {agent}
created: {today}
source: aivault-openai-compiler
model: {MODEL}
---

# {agent} — {today} 记忆编译

## 今日核心变化
## 长期事实
## 决策记录
## 用户偏好与工作方式
## 项目/任务线索
## 可忽略或重复信息
## 待确认
## 来源文件

要求：
- 不覆盖原始 memory。
- 来源文件必须列出文件路径。
- 如果某个栏目没有内容，写“无明确新增”。
- 对敏感、凭据、token、私密内容只描述类别，不复述原文。

以下是输入：

{build_agent_input(agent, files)}
"""
    return call_openai(system_prompt, user_prompt)


def compile_daily(agent_outputs, today):
    system_prompt = (
        "你是 AIVault 的总编译器。请从多个 agent 的编译稿中生成全局日报，"
        "保留关键事实、跨设备变化、项目状态和待办，不改写原始 memory。"
    )
    joined = "\n\n--- AGENT COMPILE ---\n\n".join(agent_outputs)
    user_prompt = f"""
请生成 AIVault {today} 的全局每日记忆整理。

输出格式：

---
type: compiled
scope: global
created: {today}
source: aivault-openai-compiler
model: {MODEL}
---

# AIVault Daily Compile — {today}

## 总览
## 跨 Agent / 跨设备共识
## 重要决策
## 项目进展
## 用户偏好与长期记忆
## 风险、冲突与待确认
## 下一步建议
## Agent 编译索引

要求：
- 中文 Markdown。
- 不要重复大段原文。
- 不要编造。
- 对敏感信息只做类别化描述。

输入：

{joined}
"""
    return call_openai(system_prompt, user_prompt)


def write_outputs(by_agent, today):
    agent_outputs = []
    written = []

    for agent, files in sorted(by_agent.items()):
        print(f"Compiling agent {agent}: {len(files)} changed files")
        compiled = compile_agent(agent, files, today)
        agent_dir = AGENTS_DIR / agent
        agent_dir.mkdir(parents=True, exist_ok=True)
        out = agent_dir / f"{today}.md"
        out.write_text(compiled + "\n", encoding="utf-8")
        agent_outputs.append(compiled)
        written.append(str(out.relative_to(VAULT)))

    print("Compiling daily global summary")
    DAILY_DIR.mkdir(parents=True, exist_ok=True)
    daily = DAILY_DIR / f"{today}.md"
    daily.write_text(compile_daily(agent_outputs, today) + "\n", encoding="utf-8")
    written.append(str(daily.relative_to(VAULT)))

    update_index(today, by_agent, written)
    written.append(str(INDEX_FILE.relative_to(VAULT)))
    return written


def update_index(today, by_agent, written):
    COMPILED_DIR.mkdir(parents=True, exist_ok=True)
    existing = INDEX_FILE.read_text(encoding="utf-8") if INDEX_FILE.exists() else ""
    header = "# AIVault Compiled Knowledge Index\n\n"
    marker = f"## {today}\n"

    section = [
        marker,
        "",
        f"- Model: `{MODEL}`",
        f"- Changed agents: {', '.join(sorted(by_agent))}",
        f"- Output files: {len(written)}",
        "",
    ]
    for path in written:
        section.append(f"- [[{path}]]")
    section.append("")

    if existing.startswith(header):
        body = existing[len(header):]
    else:
        body = existing

    if marker in body:
        before = body.split(marker, 1)[0]
        rest = body.split(marker, 1)[1]
        after_parts = rest.split("\n## ", 1)
        after = ("\n## " + after_parts[1]) if len(after_parts) > 1 else ""
        body = before + "\n".join(section) + after
    else:
        body = "\n".join(section) + "\n" + body

    INDEX_FILE.write_text(header + body.strip() + "\n", encoding="utf-8")


def main():
    today = datetime.now().strftime("%Y-%m-%d")
    state = load_state()
    new_files = scan_new_files(state)

    if not new_files:
        print(f"No new/changed files since last run. Total processed: {len(state['processed_files'])}")
        return

    print(f"Found {len(new_files)} new/changed files")
    write_compile_task(new_files, today)

    if not os.environ.get("OPENAI_API_KEY"):
        task_file = write_compile_task(new_files, today, "OPENAI_API_KEY is not set")
        print(f"OPENAI_API_KEY missing. Fallback task generated: {task_file}")
        print("State not updated; these files will be compiled when the key is available.")
        sys.exit(2)

    by_agent = group_by_agent(new_files)
    written = write_outputs(by_agent, today)
    print("Compiled outputs:")
    for path in written:
        print(f"  - {path}")

    for item in new_files:
        state["processed_files"][item["path"]] = item["hash"]
    state["last_run"] = datetime.now().isoformat()
    state["compiled_count"] = state.get("compiled_count", 0) + 1
    state["last_model"] = MODEL
    save_state(state)

    print(f"State saved. Total processed: {len(state['processed_files'])}")


if __name__ == "__main__":
    main()
