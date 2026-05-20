#!/usr/bin/env python3
"""
reindex.py — 增量更新 AIVault 语义索引
由 sync cron 在同步完成后调用
"""
import subprocess, sys, os

INDEXER = os.path.expanduser("~/Documents/AIVault/_meta/indexer.py")
PYTHON = sys.executable

result = subprocess.run(
    [PYTHON, INDEXER, "index"],
    capture_output=True, text=True, timeout=600
)
print(result.stdout)
if result.stderr:
    # Filter out known warnings
    for line in result.stderr.split("\n"):
        if "pkg_resources" not in line and line.strip():
            print(f"STDERR: {line}")

# Print stats
result2 = subprocess.run(
    [PYTHON, INDEXER, "stats"],
    capture_output=True, text=True, timeout=10
)
print(result2.stdout)
