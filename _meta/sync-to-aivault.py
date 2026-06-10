#!/usr/bin/env python3
"""
sync-to-aivault.py — 将 OpenClaw 各 Agent 的记忆增量同步到 AIVault
由 cron 定期调用，每小时执行一次
"""
import os, shutil, hashlib
from pathlib import Path

AGENTS_DIR = os.path.expanduser("~/.openclaw/agents")
VAULT = os.path.expanduser("~/Documents/AIVault/_memory/agents")

# Agent 名称到 AIVault 目录的映射
AGENT_MAP = {
    "main": "openclaw-main",
    "advisor": "openclaw-advisor",
    "be-rich": "openclaw-be-rich",
    "claude": "openclaw-claude",
    "codex": os.environ.get("AIVAULT_OPENCLAW_CODEX_AGENT_NAME", "openclaw-codex"),
    "douyin-content-bot": "openclaw-douyin",
    "product-req": "openclaw-product-req",
    "work-assistant": "openclaw-work-assistant",
}

def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def sync_file(src, dst):
    """Copy file if different"""
    if os.path.exists(dst):
        if file_hash(src) == file_hash(dst):
            return False  # unchanged
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return True

def sync_agent(agent_name, vault_dir_name):
    src_dir = Path(AGENTS_DIR) / agent_name
    dst_dir = Path(VAULT) / vault_dir_name
    
    if not src_dir.exists():
        return 0
    
    synced = 0
    
    # Sync MEMORY.md
    src_memory = src_dir / "MEMORY.md"
    if src_memory.exists():
        if sync_file(str(src_memory), str(dst_dir / "MEMORY.md")):
            synced += 1
    
    # Sync memory/*.md
    src_mem_dir = src_dir / "memory"
    if src_mem_dir.exists():
        for f in src_mem_dir.glob("*.md"):
            if sync_file(str(f), str(dst_dir / f.name)):
                synced += 1
    
    # Sync SOUL.md (identity info)
    src_soul = src_dir / "SOUL.md"
    if src_soul.exists():
        if sync_file(str(src_soul), str(dst_dir / "SOUL.md")):
            synced += 1
    
    return synced

def main():
    total = 0
    changed_agents = []
    
    for agent_name, vault_dir in AGENT_MAP.items():
        n = sync_agent(agent_name, vault_dir)
        if n > 0:
            total += n
            changed_agents.append(f"{agent_name}({n})")
    
    if total > 0:
        print(f"Synced {total} files: {', '.join(changed_agents)}")
    else:
        print("All up to date, nothing to sync")
    
    return total

if __name__ == "__main__":
    main()
