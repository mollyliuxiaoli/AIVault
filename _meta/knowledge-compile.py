#!/usr/bin/env python3
"""
knowledge-compile.py — LLM 知识编译：扫描 _memory/ 新内容，提炼输出到 _compiled/
由 cron 每天凌晨调用
"""
import os, json, hashlib
from pathlib import Path
from datetime import datetime

VAULT = os.path.expanduser("~/Documents/AIVault")
STATE_FILE = os.path.join(VAULT, "_meta", "compile-state.json")
MEMORY_DIR = os.path.join(VAULT, "_memory")
COMPILED_DIR = os.path.join(VAULT, "_compiled")

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return {"last_run": None, "processed_files": {}, "compiled_count": 0}

def save_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

def scan_new_files(state):
    """Find memory files that changed since last run"""
    new_or_changed = []
    for f in Path(MEMORY_DIR).rglob("*.md"):
        if "_template" in f.name:
            continue
        rel = str(f.relative_to(VAULT))
        content = f.read_text(encoding="utf-8", errors="ignore")
        fhash = hashlib.md5(content.encode()).hexdigest()
        
        if state["processed_files"].get(rel) != fhash:
            new_or_changed.append({
                "path": rel,
                "hash": fhash,
                "size": len(content),
                "lines": content.count("\n") + 1
            })
    return new_or_changed

def compile_knowledge(new_files):
    """
    Generate a compilation plan (not actual LLM call — that's the Agent's job).
    Output a task file that the Agent can read and execute.
    """
    os.makedirs(COMPILED_DIR, exist_ok=True)
    
    today = datetime.now().strftime("%Y-%m-%d")
    task_file = os.path.join(COMPILED_DIR, f"compile-task-{today}.md")
    
    # Group by agent
    by_agent = {}
    for f in new_files:
        parts = f["path"].split("/")
        if len(parts) >= 3 and "agents" in parts:
            agent = parts[2]  # e.g., openclaw-douyin
            by_agent.setdefault(agent, []).append(f)
        else:
            by_agent.setdefault("_global", []).append(f)
    
    # Generate task markdown
    lines = [
        f"# 知识编译任务 — {today}",
        "",
        f"## 概要",
        f"- 新增/变更文件：{len(new_files)} 个",
        f"- 涉及 Agent：{len(by_agent)} 个",
        "",
        "## 编译指令",
        "",
        "请对以下新增/变更的记忆文件进行知识编译：",
        "1. 去重：合并重复信息",
        "2. 提炼：提取核心知识要点",
        "3. 结构化：按主题组织",
        "4. 输出：将编译结果写入 `_compiled/<agent>-<date>.md`",
        "",
        "## 待编译文件",
        ""
    ]
    
    for agent, files in sorted(by_agent.items()):
        lines.append(f"### {agent}")
        for f in files:
            lines.append(f"- `{f['path']}` ({f['lines']} 行, {f['size']} 字节)")
        lines.append("")
    
    lines.append("## 编译模板")
    lines.append("")
    lines.append("```markdown")
    lines.append("---")
    lines.append(f"type: compiled")
    lines.append(f"scope: global")
    lines.append(f"tags: [compiled, knowledge]")
    lines.append(f"created: {today}")
    lines.append(f"source: aivault-compiler")
    lines.append(f"confidence: high")
    lines.append("---")
    lines.append("")
    lines.append(f"# 知识编译 — {agent} — {today}")
    lines.append("")
    lines.append("> 以下内容由 LLM 从原始记忆中提炼")
    lines.append("")
    lines.append("## 要点")
    lines.append("")
    lines.append("## 决策记录")
    lines.append("")
    lines.append("## 经验教训")
    lines.append("```")
    lines.append("")
    
    with open(task_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    
    return task_file

def main():
    state = load_state()
    new_files = scan_new_files(state)
    
    if not new_files:
        print(f"No new/changed files since last run. Total processed: {len(state['processed_files'])}")
        return
    
    print(f"Found {len(new_files)} new/changed files")
    task_file = compile_knowledge(new_files)
    print(f"Compilation task generated: {task_file}")
    
    # Update state
    for f in new_files:
        state["processed_files"][f["path"]] = f["hash"]
    state["last_run"] = datetime.now().isoformat()
    state["compiled_count"] = state.get("compiled_count", 0) + 1
    save_state(state)
    
    print(f"State saved. Total processed: {len(state['processed_files'])}")

if __name__ == "__main__":
    main()
