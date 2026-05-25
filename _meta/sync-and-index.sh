#!/bin/bash
# sync-and-index.sh — 同步 + 索引 + Git 提交
# 由 OpenClaw cron 每小时调用

set -e

VAULT="$HOME/Documents/AIVault"
PYTHON="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"

echo "=== $(date '+%Y-%m-%d %H:%M') AIVault Sync ==="

# Step 1: Sync OpenClaw memories to AIVault
echo "--- Syncing OpenClaw memories ---"
$PYTHON "$VAULT/_meta/sync-to-aivault.py"

# Step 1b: Sync Hermes ↔ AIVault
echo "--- Syncing Hermes ↔ AIVault ---"
$PYTHON "$VAULT/_meta/hermes-aivault-sync.py"

# Step 1c: Sync Codex sessions to AIVault
echo "--- Syncing Codex sessions ---"
$PYTHON "$VAULT/_meta/codex-to-aivault.py"

# Step 2: Re-index
echo "--- Re-indexing ---"
$PYTHON "$VAULT/_meta/reindex.py"

# Step 3: Git commit & push
echo "--- Git commit & push ---"
cd "$VAULT"
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit"
else
    git commit -m "auto: sync + reindex $(date '+%Y-%m-%d %H:%M')"
    git push 2>&1 || echo "Push failed (will retry next cycle)"
fi

echo "=== Done ==="
