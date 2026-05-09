#!/usr/bin/env python3
"""
hermes-aivault-sync.py — Hermes ↔ AIVault 双向记忆同步
由 cron 定期调用

策略：
1. Hermes 新产生的记忆 → 复制到 AIVault/_memory/agents/hermes/
2. AIVault 中 scope:global 的编译知识 → 复制到 Hermes memories/
3. Hermes 可以通过文件系统直接读取 AIVault 的所有内容
"""
import os, shutil, hashlib
from pathlib import Path

HERMES_MEMORIES = os.path.expanduser("~/.hermes/memories")
HERMES_HOME = os.path.expanduser("~/.hermes")
AIVAULT = os.path.expanduser("~/Documents/AIVault")
HERMES_DIR = os.path.join(AIVAULT, "_memory/agents/hermes")

def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def sync_dir(src_dir, dst_dir):
    """One-way sync: copy new/changed files from src to dst"""
    if not os.path.exists(src_dir):
        return 0
    synced = 0
    os.makedirs(dst_dir, exist_ok=True)
    for f in Path(src_dir).rglob("*.md"):
        rel = f.relative_to(src_dir)
        dst = Path(dst_dir) / rel
        if dst.exists() and file_hash(str(f)) == file_hash(str(dst)):
            continue
        os.makedirs(dst.parent, exist_ok=True)
        shutil.copy2(str(f), str(dst))
        synced += 1
    return synced

def main():
    total = 0
    
    # 1. Hermes memories → AIVault
    n = sync_dir(HERMES_MEMORIES, os.path.join(HERMES_DIR, "memories"))
    if n:
        print(f"Hermes → AIVault: {n} files")
        total += n
    
    # 2. Hermes SOUL.md → AIVault
    soul_src = os.path.join(HERMES_HOME, "SOUL.md")
    if os.path.exists(soul_src):
        dst = os.path.join(HERMES_DIR, "SOUL.md")
        if not os.path.exists(dst) or file_hash(soul_src) != file_hash(dst):
            shutil.copy2(soul_src, dst)
            print("Hermes SOUL.md → AIVault")
            total += 1
    
    # 3. Hermes config → AIVault (for reference, non-sensitive)
    config_src = os.path.join(HERMES_HOME, "config.yaml")
    if os.path.exists(config_src):
        dst = os.path.join(HERMES_DIR, "config.yaml")
        if not os.path.exists(dst) or file_hash(config_src) != file_hash(dst):
            shutil.copy2(config_src, dst)
            print("Hermes config → AIVault")
            total += 1
    
    # 4. AIVault compiled knowledge → Hermes memories (so Hermes can read it)
    compiled_dir = os.path.join(AIVAULT, "_compiled")
    if os.path.exists(compiled_dir):
        n = sync_dir(compiled_dir, os.path.join(HERMES_MEMORIES, "aivault-compiled"))
        if n:
            print(f"AIVault compiled → Hermes: {n} files")
            total += n
    
    # 5. AIVault global knowledge → Hermes memories
    knowledge_dir = os.path.join(AIVAULT, "_knowledge")
    if os.path.exists(knowledge_dir):
        n = sync_dir(knowledge_dir, os.path.join(HERMES_MEMORIES, "aivault-knowledge"))
        if n:
            print(f"AIVault knowledge → Hermes: {n} files")
            total += n
    
    if total == 0:
        print("All in sync")
    else:
        print(f"Total synced: {total}")
    
    return total

if __name__ == "__main__":
    main()
