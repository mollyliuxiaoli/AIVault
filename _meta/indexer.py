#!/usr/bin/env python3
"""AIVault 语义索引器 - 逐文件索引，带进度"""
import os, sys, sqlite3, hashlib, struct, math, json, http.client
from pathlib import Path

VAULT = os.path.expanduser("~/Documents/AIVault")
DB_PATH = os.path.expanduser("~/.memsearch/aivault_index.db")
MODEL = "nomic-embed-text"
MAX_CHUNK = 1500
BATCH_DELAY = 0.05  # small delay between requests

def get_embedding(text):
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    conn.request("POST", "/api/embed",
        body=json.dumps({"model": MODEL, "input": [text]}).encode(),
        headers={"Content-Type": "application/json"})
    resp = conn.getresponse()
    result = json.loads(resp.read())
    conn.close()
    return result["embeddings"][0]

def chunk_text(text, max_chars=MAX_CHUNK):
    lines = text.split("\n")
    chunks, current, clen = [], [], 0
    for line in lines:
        if clen + len(line) > max_chars and current:
            chunks.append("\n".join(current))
            current, clen = [line], len(line)
        else:
            current.append(line)
            clen += len(line) + 1
    if current:
        chunks.append("\n".join(current))
    return chunks or [""]

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS chunks (
        id TEXT PRIMARY KEY, file_path TEXT, content TEXT,
        embedding BLOB, chunk_index INTEGER, file_hash TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_file ON chunks(file_path)")
    conn.commit()
    return conn

def index_file(conn, vault, filepath):
    rel = str(filepath.relative_to(vault))
    content = filepath.read_text(encoding="utf-8", errors="ignore")
    if not content.strip():
        return 0
    fhash = hashlib.md5(content.encode()).hexdigest()
    existing = conn.execute("SELECT file_hash FROM chunks WHERE file_path=? LIMIT 1", (rel,)).fetchone()
    if existing and existing[0] == fhash:
        return -1  # unchanged
    conn.execute("DELETE FROM chunks WHERE file_path=?", (rel,))
    chunks = chunk_text(content)
    indexed = 0
    import time
    for i, chunk in enumerate(chunks):
        cid = hashlib.md5(f"{rel}:{i}:{chunk[:100]}".encode()).hexdigest()
        try:
            emb = get_embedding(chunk)
            emb_bytes = struct.pack(f"{len(emb)}f", *emb)
            conn.execute("INSERT INTO chunks VALUES (?,?,?,?,?,?,datetime('now'))",
                (cid, rel, chunk, emb_bytes, i, fhash))
            indexed += 1
            time.sleep(BATCH_DELAY)
        except Exception as e:
            sys.stderr.write(f"  ERR {rel}[{i}]: {e}\n")
    conn.commit()
    return indexed

if __name__ == "__main__":
    import time
    cmd = sys.argv[1] if len(sys.argv) > 1 else "index"
    conn = init_db()
    vault = Path(VAULT)
    
    if cmd == "index":
        md_files = sorted(vault.rglob("*.md"))
        print(f"Indexing {len(md_files)} files...")
        total = skip = errs = 0
        for f in md_files:
            n = index_file(conn, vault, f)
            rel = str(f.relative_to(vault))
            if n < 0:
                skip += 1
            elif n == 0:
                errs += 1
            else:
                total += n
                print(f"  ✅ {rel}: {n} chunks")
            sys.stdout.flush()
        print(f"\nDone: {total} indexed, {skip} unchanged, {errs} empty/error")
    
    elif cmd == "search":
        query = " ".join(sys.argv[2:])
        if not query:
            print("Usage: indexer.py search <query>"); sys.exit(1)
        q_emb = get_embedding(query)
        results = []
        for row in conn.execute("SELECT file_path, content, embedding FROM chunks WHERE embedding IS NOT NULL"):
            if not row[2]: continue
            dim = len(row[2]) // 4
            emb = list(struct.unpack(f"{dim}f", row[2]))
            dot = sum(a*b for a,b in zip(q_emb, emb))
            nq = math.sqrt(sum(x*x for x in q_emb))
            ne = math.sqrt(sum(x*x for x in emb))
            results.append((dot/(nq*ne+1e-8), row[0], row[1]))
        results.sort(reverse=True)
        for s, p, c in results[:5]:
            print(f"\n[{s:.3f}] {p}")
            print(f"  {c[:150]}...")
    
    elif cmd == "stats":
        c = conn.execute("SELECT COUNT(*) FROM chunks WHERE embedding IS NOT NULL").fetchone()[0]
        f = conn.execute("SELECT COUNT(DISTINCT file_path) FROM chunks").fetchone()[0]
        print(f"Indexed chunks: {c}, Files: {f}")
    
    conn.close()
