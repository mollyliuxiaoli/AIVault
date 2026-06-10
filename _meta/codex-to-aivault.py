#!/usr/bin/env python3
"""
codex-to-aivault.py — 将 Codex CLI 聊天记录同步到 AIVault
由 cron 定期调用

功能：
1. 扫描 ~/.codex/sessions/ 下所有 JSONL 文件
2. 提取用户提问 + 助手回复，转为 Markdown
3. 写入 AIVault/_memory/agents/<machine>_codex/sessions/
"""
import json, os, hashlib, re
from pathlib import Path
import socket

CODEX_SESSIONS = os.path.expanduser("~/.codex/sessions")


def default_agent_name():
    host = socket.gethostname().split(".")[0].lower()
    safe = re.sub(r"[^a-z0-9_-]+", "_", host).strip("_")
    return f"{safe or 'local'}_codex"


CODEX_AGENT_NAME = os.environ.get("AIVAULT_CODEX_AGENT_NAME", default_agent_name())
VAULT_SESSIONS = os.path.expanduser(f"~/Documents/AIVault/_memory/agents/{CODEX_AGENT_NAME}/sessions")

# Tags to strip from user messages
STRIP_PATTERNS = [
    r"<environment_context>.*?</environment_context>",
    r"<turn_aborted>.*?</turn_aborted>",
    r"# In app browser:.*?(?=\n## My request for Codex:)",
    r"# Files mentioned by the user:.*?(?=\n# In app browser:|\n## My request)",
    r"<image name=\[Image #\d+\]>",
]


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def extract_session_info(filepath):
    """Extract date and ID from filename."""
    basename = os.path.basename(filepath)
    # rollout-2026-05-19T16-16-54-019e3f4f-...
    match = re.match(r"rollout-(\d{4}-\d{2}-\d{2})T(\d{2}-\d{2}-\d{2})-(.+)\.jsonl", basename)
    if not match:
        return None, None, basename
    date_str = match.group(1)
    time_str = match.group(2).replace("-", ":")
    session_id = match.group(3)
    return date_str, time_str, session_id


def clean_user_message(text):
    """Strip environment context and metadata from user messages."""
    if not isinstance(text, str):
        return ""
    # Strip known noise patterns
    for pattern in STRIP_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.DOTALL).strip()
    # Remove "## My request for Codex:\n" prefix
    text = re.sub(r"^## My request for Codex:\s*", "", text)
    return text.strip()


def extract_content(payload):
    """Extract text content from a payload, handling list and string formats."""
    content = payload.get("content", "")
    if isinstance(content, list):
        texts = []
        for c in content:
            if isinstance(c, dict):
                if c.get("type") in ("input_text", "output_text"):
                    texts.append(c.get("text", ""))
                elif c.get("type") == "text":
                    texts.append(c.get("text", ""))
        return "\n".join(texts)
    elif isinstance(content, str):
        return content
    return ""


def session_to_markdown(filepath):
    """Convert a Codex JSONL session to Markdown."""
    date_str, time_str, session_id = extract_session_info(filepath)
    if not date_str:
        return None, None

    with open(filepath) as fh:
        lines = fh.readlines()

    # Collect working directory from session_meta or first user env context
    cwd = ""
    exchanges = []
    current_user = None
    current_assistant = []

    for line in lines:
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        if obj["type"] == "response_item":
            payload = obj["payload"]
            role = payload.get("role", "")
            content_type = payload.get("type", "")

            if role == "user" and content_type == "message":
                text = extract_content(payload)
                # Try to extract cwd
                cwd_match = re.search(r"<cwd>(.*?)</cwd>", text)
                if cwd_match:
                    cwd = cwd_match.group(1)

                cleaned = clean_user_message(text)
                if cleaned and not cleaned.startswith("<") and len(cleaned) > 5:
                    # Save previous exchange
                    if current_user is not None:
                        exchanges.append((current_user, "\n".join(current_assistant)))
                    current_user = cleaned
                    current_assistant = []

            elif role == "assistant" and content_type == "message":
                text = extract_content(payload)
                if text and len(text.strip()) > 10:
                    current_assistant.append(text.strip())

    # Don't forget last exchange
    if current_user is not None:
        exchanges.append((current_user, "\n".join(current_assistant)))

    if not exchanges:
        return None, None

    # Build Markdown
    md_lines = [
        f"# Codex Session — {date_str} {time_str}",
        "",
        f"- **Date**: {date_str} {time_str}",
        f"- **Exchanges**: {len(exchanges)}",
    ]
    if cwd:
        md_lines.append(f"- **Working Dir**: `{cwd}`")
    md_lines.append("")
    md_lines.append("---")
    md_lines.append("")

    for i, (user_msg, assistant_msg) in enumerate(exchanges, 1):
        md_lines.append(f"## Exchange {i}")
        md_lines.append("")
        md_lines.append("**User:**")
        md_lines.append("")
        md_lines.append(user_msg)
        md_lines.append("")
        if assistant_msg:
            md_lines.append("**Codex:**")
            md_lines.append("")
            md_lines.append(assistant_msg)
            md_lines.append("")
        md_lines.append("---")
        md_lines.append("")

    md_content = "\n".join(md_lines)
    filename = f"{date_str.replace('-', '')}-{session_id[:8]}.md"

    return filename, md_content


def main():
    if not os.path.exists(CODEX_SESSIONS):
        print("No Codex sessions directory found")
        return 0

    os.makedirs(VAULT_SESSIONS, exist_ok=True)

    # Find all session files
    session_files = sorted(Path(CODEX_SESSIONS).rglob("*.jsonl"))
    if not session_files:
        print("No Codex session files found")
        return 0

    synced = 0
    skipped = 0

    for sf in session_files:
        filename, md_content = session_to_markdown(str(sf))
        if not filename or not md_content:
            skipped += 1
            continue

        dst = os.path.join(VAULT_SESSIONS, filename)

        # Check if already synced (by content hash of source)
        src_hash = file_hash(str(sf))
        hash_file = dst + ".hash"

        if os.path.exists(hash_file):
            with open(hash_file) as f:
                if f.read().strip() == src_hash:
                    skipped += 1
                    continue

        # Write markdown
        with open(dst, "w", encoding="utf-8") as f:
            f.write(md_content)

        # Write hash
        with open(hash_file, "w") as f:
            f.write(src_hash)

        synced += 1
        size = os.path.getsize(sf) / 1024 / 1024
        print(f"  ✅ {filename} ({len(md_content)} chars, source {size:.1f}MB)")

    print(f"\nCodex sessions: {synced} synced, {skipped} unchanged")
    return synced


if __name__ == "__main__":
    main()
