#!/bin/bash
# daily-compile.sh — 每日知识编译
# 每天运行：拉取 → 同步 → 生成编译任务 → 索引 → Git

set -e

VAULT="$HOME/Documents/AIVault"
PYTHON="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"
LOCAL_ENV="$VAULT/_meta/local.env"
RUN_STAMP="$VAULT/_meta/daily-compile.last"
TODAY="$(date '+%Y-%m-%d')"

if [ -f "$LOCAL_ENV" ]; then
    set -a
    # shellcheck disable=SC1090
    . "$LOCAL_ENV"
    set +a
fi

echo "=== $(date '+%Y-%m-%d %H:%M') Daily Knowledge Compile ==="

cd "$VAULT"

if [ -f "$RUN_STAMP" ] && [ "$(cat "$RUN_STAMP")" = "$TODAY" ]; then
    echo "Daily compile already completed for $TODAY; skipping"
    exit 0
fi

# Step 0: Pull first so the daily compile sees memories from other computers.
echo "--- Git pull ---"
git fetch origin --prune 2>&1 || echo "Fetch failed (will continue with local compile)"
git pull --rebase --autostash origin main 2>&1 || echo "Pull failed (will continue with local compile)"

# Step 1: Sync local sources first
echo "--- Syncing OpenClaw memories ---"
$PYTHON "$VAULT/_meta/sync-to-aivault.py"

echo "--- Syncing Hermes ↔ AIVault ---"
$PYTHON "$VAULT/_meta/hermes-aivault-sync.py"

echo "--- Syncing Codex sessions ---"
$PYTHON "$VAULT/_meta/codex-to-aivault.py"

# Step 2: Generate compile task
echo "--- Generating compile task ---"
$PYTHON "$VAULT/_meta/knowledge-compile.py"

# Step 3: Re-index
echo "--- Re-indexing ---"
$PYTHON "$VAULT/_meta/reindex.py"

# Step 4: Git commit & push
echo "--- Git commit & push ---"
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit"
else
    git commit -m "auto: daily compile + sync $(date '+%Y-%m-%d')"
fi
if ! git push 2>&1; then
    echo "Push failed; trying one rebase + retry"
    if git pull --rebase --autostash origin main 2>&1; then
        git push 2>&1 || echo "Push retry failed"
    else
        echo "Rebase retry failed"
    fi
fi

echo "$TODAY" > "$RUN_STAMP"
echo "=== Daily compile done ==="
