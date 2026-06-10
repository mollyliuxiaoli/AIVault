# AIVault Multi-Device Sync

## Goal

Use GitHub as the shared AIVault remote. Each computer syncs every 30 minutes:

1. Pull remote changes from GitHub.
2. Collect local OpenClaw, Hermes, and Codex memories into AIVault.
3. Rebuild the local semantic index.
4. Commit and push local changes back to GitHub.

This lets all computers collect and share memory while keeping each machine's own Codex sessions in a separate folder.

## Folder Naming

Use one Codex folder per computer:

- Current work computer: `_memory/agents/work_codex/`
- Other computer 1: choose a stable name such as `_memory/agents/home_codex/`
- Other computer 2: choose a stable name such as `_memory/agents/laptop_codex/`

Do not use `openclaw-codex` for Codex CLI sessions. Keep `openclaw-*` names for OpenClaw agents.

## Per-Machine Local Config

Create this file on each computer:

```bash
~/Documents/AIVault/_meta/local.env
```

Example for this work computer:

```bash
AIVAULT_CODEX_AGENT_NAME=work_codex
```

Example for another computer:

```bash
AIVAULT_CODEX_AGENT_NAME=home_codex
```

`_meta/local.env` is intentionally gitignored, so each machine can keep its own name without overwriting the others.

## Cron

Install these cron jobs on each computer:

```cron
0,30 * * * * /bin/bash /Users/didi/Documents/AIVault/_meta/sync-and-index.sh >> /Users/didi/Documents/AIVault/_meta/sync.log 2>&1
30 11,14 * * * /bin/bash /Users/didi/Documents/AIVault/_meta/daily-compile.sh >> /Users/didi/Documents/AIVault/_meta/daily-compile.log 2>&1
0 17,21 * * * /bin/bash /Users/didi/Documents/AIVault/_meta/daily-compile.sh >> /Users/didi/Documents/AIVault/_meta/daily-compile.log 2>&1
```

Adjust `/Users/didi/Documents/AIVault` if the AIVault path is different on another computer. The daily compile script keeps a local `_meta/daily-compile.last` stamp, so the retry times skip automatically after the first successful compile each day.

## Daily Compile

The daily compile currently generates a compile task in `_compiled/` for new or changed memory files, then commits and pushes it. This is the daily organizing checkpoint.

If you want fully automatic LLM-authored compiled summaries, add a model-backed compiler step to `_meta/knowledge-compile.py` or run an agent daily against the generated compile task.
