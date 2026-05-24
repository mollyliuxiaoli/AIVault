#!/bin/bash
# sync-and-index.sh — 同步 + 索引 + Git 提交
# 由 cron 定时调用

set -e

VAULT="$HOME/Documents/AIVault"
PYTHON="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"
LOCK_DIR="$VAULT/_meta/sync-and-index.lockdir"

if ! mkdir "$LOCK_DIR" 2>/dev/null; then
    echo "=== $(date '+%Y-%m-%d %H:%M') AIVault Sync skipped: previous run still active ==="
    exit 0
fi
trap 'rmdir "$LOCK_DIR"' EXIT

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
    nice -n 15 git commit -m "auto: sync + reindex $(date '+%Y-%m-%d %H:%M')"
    nice -n 15 git push 2>&1 || echo "Push failed (will retry next cycle)"
fi

echo "=== Done ==="
