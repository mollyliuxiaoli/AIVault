#!/usr/bin/env python3
"""AIVault MCP Server — 让所有 Agent 通过 MCP 协议读写 AIVault"""

import json
import sys
import os
import sqlite3
import struct
import math
import http.client
from pathlib import Path

VAULT = os.path.expanduser("~/Documents/AIVault")
DB_PATH = os.path.expanduser("~/.memsearch/aivault_index.db")
MODEL = "nomic-embed-text"

def get_embedding(text):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    conn.request("POST", "/api/embed",
        body=json.dumps({"model": MODEL, "input": [text]}).encode(),
        headers={"Content-Type": "application/json"})
    resp = conn.getresponse()
    result = json.loads(resp.read())
    conn.close()
    return result["embeddings"][0]

def search_memory(query, top_k=5, scope=None):
    """Semantic search across AIVault"""
    db = sqlite3.connect(DB_PATH)
    q_emb = get_embedding(query)
    results = []
    for row in db.execute("SELECT file_path, content, embedding FROM chunks WHERE embedding IS NOT NULL"):
        if not row[2]:
            continue
        if scope and scope not in row[0]:
            continue
        dim = len(row[2]) // 4
        emb = list(struct.unpack(f"{dim}f", row[2]))
        dot = sum(a * b for a, b in zip(q_emb, emb))
        nq = math.sqrt(sum(x * x for x in q_emb))
        ne = math.sqrt(sum(x * x for x in emb))
        cos = dot / (nq * ne + 1e-8)
        results.append({"score": round(cos, 4), "file": row[0], "content": row[1][:500]})
    results.sort(key=lambda x: x["score"], reverse=True)
    db.close()
    return results[:top_k]

def list_files(prefix=""):
    """List files in AIVault"""
    vault = Path(VAULT)
    files = []
    for f in vault.rglob("*.md"):
        rel = str(f.relative_to(vault))
        if prefix and not rel.startswith(prefix):
            continue
        files.append(rel)
    return sorted(files)

def read_file(path):
    """Read a file from AIVault"""
    full = os.path.join(VAULT, path)
    if not os.path.exists(full) or ".." in path:
        return {"error": "File not found or invalid path"}
    with open(full, "r", encoding="utf-8", errors="ignore") as f:
        return {"path": path, "content": f.read()}

def write_file(path, content):
    """Write a file to AIVault (append to _memory/)"""
    full = os.path.join(VAULT, path)
    if ".." in path:
        return {"error": "Invalid path"}
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return {"success": True, "path": path}

def get_stats():
    db = sqlite3.connect(DB_PATH)
    chunks = db.execute("SELECT COUNT(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0]
    files = db.execute("SELECT COUNT(DISTINCT file_path) FROM chunks").fetchone()[0]
    db.close()
    md_files = len(list(Path(VAULT).rglob("*.md")))
    return {"indexed_chunks": chunks, "indexed_files": files, "total_md_files": md_files}

# MCP Protocol Handler (stdio)
def handle_request(request):
    method = request.get("method", "")
    params = request.get("params", {})
    req_id = request.get("id")
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "aivault", "version": "1.0.0"}
            }
        }
    
    elif method == "notifications/initialized":
        return None  # no response for notifications
    
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "search_memory",
                        "description": "语义搜索 AIVault 中的记忆和知识。支持跨 Agent 检索。",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string", "description": "搜索查询（自然语言）"},
                                "top_k": {"type": "integer", "description": "返回结果数量（默认5）", "default": 5},
                                "scope": {"type": "string", "description": "限定范围（如 'openclaw-douyin'）", "default": ""}
                            },
                            "required": ["query"]
                        }
                    },
                    {
                        "name": "read_file",
                        "description": "读取 AIVault 中的文件",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "path": {"type": "string", "description": "文件路径（相对于 AIVault 根目录）"}
                            },
                            "required": ["path"]
                        }
                    },
                    {
                        "name": "write_file",
                        "description": "写入文件到 AIVault（用于添加新记忆或知识）",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "path": {"type": "string", "description": "文件路径（相对于 AIVault 根目录）"},
                                "content": {"type": "string", "description": "文件内容（Markdown）"}
                            },
                            "required": ["path", "content"]
                        }
                    },
                    {
                        "name": "list_files",
                        "description": "列出 AIVault 中的文件",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "prefix": {"type": "string", "description": "路径前缀过滤", "default": ""}
                            }
                        }
                    },
                    {
                        "name": "get_stats",
                        "description": "获取 AIVault 索引统计信息",
                        "inputSchema": {"type": "object", "properties": {}}
                    }
                ]
            }
        }
    
    elif method == "tools/call":
        tool_name = params.get("name", "")
        args = params.get("arguments", {})
        
        try:
            if tool_name == "search_memory":
                result = search_memory(
                    args["query"],
                    top_k=args.get("top_k", 5),
                    scope=args.get("scope", "") or None
                )
            elif tool_name == "read_file":
                result = read_file(args["path"])
            elif tool_name == "write_file":
                result = write_file(args["path"], args["content"])
            elif tool_name == "list_files":
                result = list_files(args.get("prefix", ""))
            elif tool_name == "get_stats":
                result = get_stats()
            else:
                result = {"error": f"Unknown tool: {tool_name}"}
            
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]
                }
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32000, "message": str(e)}
            }
    
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}

if __name__ == "__main__":
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_request(request)
            if response is not None:
                print(json.dumps(response), flush=True)
        except json.JSONDecodeError:
            pass
