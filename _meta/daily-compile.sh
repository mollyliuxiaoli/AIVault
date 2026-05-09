#!/bin/bash
# daily-compile.sh — 每日知识编译
# 凌晨3点运行：同步 → 编译 → 索引 → Git

set -e

VAULT="$HOME/Documents/AIVault"
PYTHON="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"

echo "=== $(date '+%Y-%m-%d %H:%M') Daily Knowledge Compile ==="

# Step 1: Sync first
echo "--- Syncing ---"
$PYTHON "$VAULT/_meta/sync-to-aivault.py"

# Step 2: Generate compile task
echo "--- Generating compile task ---"
$PYTHON "$VAULT/_meta/knowledge-compile.py"

# Step 3: Re-index
echo "--- Re-indexing ---"
$PYTHON "$VAULT/_meta/reindex.py"

# Step 4: Git commit & push
echo "--- Git commit & push ---"
cd "$VAULT"
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit"
else
    git commit -m "auto: daily compile + sync $(date '+%Y-%m-%d')"
    git push 2>&1 || echo "Push failed"
fi

echo "=== Daily compile done ==="
