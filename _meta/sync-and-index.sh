#!/bin/bash
# sync-and-index.sh — 同步 + 索引 + Git 拉取/提交/推送
# 由 cron 定期调用

set -e

VAULT="$HOME/Documents/AIVault"
PYTHON="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"
LOCAL_ENV="$VAULT/_meta/local.env"

if [ -f "$LOCAL_ENV" ]; then
    set -a
    # shellcheck disable=SC1090
    . "$LOCAL_ENV"
    set +a
fi

echo "=== $(date '+%Y-%m-%d %H:%M') AIVault Sync ==="

cd "$VAULT"

# Step 0: Pull remote updates first, so this machine also receives memories
# written by other computers before it commits its own changes.
echo "--- Git pull ---"
git fetch origin --prune 2>&1 || echo "Fetch failed (will continue with local sync)"
git pull --rebase --autostash origin main 2>&1 || echo "Pull failed (will continue with local sync)"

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
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit"
else
    git commit -m "auto: sync + reindex $(date '+%Y-%m-%d %H:%M')"
fi
if ! git push 2>&1; then
    echo "Push failed; trying one rebase + retry"
    if git pull --rebase --autostash origin main 2>&1; then
        git push 2>&1 || echo "Push retry failed (will retry next cycle)"
    else
        echo "Rebase retry failed (will retry next cycle)"
    fi
fi

echo "=== Done ==="
