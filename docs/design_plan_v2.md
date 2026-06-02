# Unified Global Chat Memory Archive Skill - V2 (Secure & Resilient)

## 1. Revised Architecture & Directory Structure

To resolve security flaws (Path Traversal, Command Injection) and architectural risks (Race Conditions, Two-Phase Commit Desync), the directory structure and core principles have been upgraded.

```text
~/.pi/skills/archive-global-chat-memory/
├── SKILL.md                          # The unified skill definition
├── scripts/
│   ├── archive_batch_scanner.py      # Secure scanner (symlink loop protection, schema validation)
│   ├── export_single_session.py      # Tolerant parser (active file/incomplete JSON handling)
│   ├── upload_batch_to_has.py        # 2PC (Two-Phase Commit) Rsync + MCP Uploader
│   ├── recall_index.py               # Incremental-only local index builder
│   └── audit_archive.py              # State verifier
├── state/
│   ├── archive_state.json            # Local skip state
│   ├── archive_state.lock            # File-lock to prevent race conditions during concurrent execution
│   └── pending_mcp_sync.json         # 2PC fallback: items uploaded to HAS but failed MCP sync
├── e2e_sandbox/                      # E2E Testing Environment
│   ├── docker-compose.yml            # Starts Mock HAS and Mock MCP
│   ├── mock_mcp_server.py            # FastAPI script mocking Mega-Orchestrator
│   ├── chaos_log_generator.py        # Generates valid, corrupted, and locked logs for all 9 envs
│   └── Dockerfile.has_mock           # Alpine with SSH, rsync, and test keys
└── config/
    └── env_schemas.json              # Magic bytes, structural schema signatures for environment detection
```

---

## 2. Security & Concurrency Mitigations (Mistral Large Guidelines)

### A. Input Sanitization & Command Injection Protection
- **Path Traversal:** All user-provided paths (e.g., in `export_single_session.py`) must be resolved using `pathlib.Path(p).resolve().absolute()`. The script must verify the path resides within allowed directories or user home space using `.is_relative_to()`.
- **Command Injection:** `subprocess.run` must NEVER use `shell=True`. Arguments for `rsync` and `ssh` must be passed as lists. For fallback cases requiring shell strings, use `shlex.quote()`.

### B. Symlink Loops
- The `archive_batch_scanner.py` must use `os.walk(followlinks=False)` by default. If symlinks are requested, it must track `(device, inode)` sets using `os.stat()` to break recursive loops.

### C. Concurrency & File Locking
- Multiple `pi` background workers might trigger archives simultaneously. The state directory uses `filelock` (or `fcntl` on Linux) creating `archive_state.lock`. If a script cannot acquire the lock within 5 seconds, it exits gracefully rather than corrupting the JSON.

### D. Two-Phase Commit (HAS + MCP Desync)
- **Problem:** If HAS `rsync` succeeds but Mega-Orchestrator MCP is unreachable, the item is partially archived.
- **Solution:** 
  1. `upload_batch_to_has.py` logs the pending MCP record into `state/pending_mcp_sync.json`.
  2. Executes `rsync`.
  3. If `rsync` succeeds, calls `store_memory` in MCP.
  4. Only if BOTH succeed is the item written to `archive_state.json` and removed from `pending_mcp_sync.json`. 
  5. The next run automatically retries pending MCP uploads before new ones.

### E. Resilient Parsers & Schema Detection
- Environment detection cannot rely solely on the folder name. It must check `config/env_schemas.json` (e.g., checking for the `.pb` protobuf magic bytes or specific `"role": "user"` schema objects).
- To read actively written files (e.g., Zed `logs`), the script copies the file to `/tmp` first, then uses a tolerant JSON parser that can handle trailing commas or close unterminated arrays.

### F. Incremental Index Rebuild
- `recall_index.py build --fetch-remote` will NOT download full logs over Tailscale. It will fetch only a remote `global_manifest.json` or query the MCP, downloading only new transcripts identified by timestamp/hash diffs.

---

## 3. E2E Docker Sandbox Testing Architecture

To ensure the production HAS and MCP are not compromised during development, a fully isolated Sandbox is provided.

### Docker Compose Setup (`e2e_sandbox/docker-compose.yml`)
```yaml
version: '3.8'
services:
  has_mock:
    build: 
      context: .
      dockerfile: Dockerfile.has_mock
    ports:
      - "2222:22"
    volumes:
      - mock_transcripts:/home/chat-transcripts

  mcp_mock:
    image: python:3.12-alpine
    command: pip install fastapi uvicorn && uvicorn mock_mcp_server:app --host 0.0.0.0 --port 7000
    volumes:
      - ./mock_mcp_server.py:/mock_mcp_server.py
    ports:
      - "7000:7000"

volumes:
  mock_transcripts:
```

### Chaos Generator (`chaos_log_generator.py`)
A specialized script that generates test scenarios for all 9 environments:
- **Clean logs:** Standard compliant JSONL/PB files.
- **Corrupted logs:** JSON with missing brackets, malformed UTF-8 in Protobuf.
- **Locked/Active logs:** Files held open by a background `sleep` process simulating an active editor writing to it.
- **Path Traversal traps:** Directory names like `../..` or malicious filenames to test sanitization.

---

## 4. SKILL.md (Updated Core Snippet)

```markdown
---
name: archive-global-chat-memory
description: Secure, concurrent, hybrid recall archive for multiple AI chat environments. Implements Two-Phase Commits to HAS and MCP, and features incremental local indexing.
---

# Archive Global Chat Memory (Hybrid Recall)

> **Security & Concurrency Notice:** This skill utilizes `filelock` for state management and strictly parses environment signatures. It supports a Two-Phase Commit ensuring no sync gaps between HAS and MCP.

## Standard Workflows
*(Note: All commands use absolute paths. Internal scripts use `__file__` relative paths, avoiding `os.getcwd()` flaws).*

### E2E Testing mode
Before running on production, validate changes using the sandbox:
```bash
cd ~/.pi/skills/archive-global-chat-memory/e2e_sandbox
docker-compose up -d
python3 chaos_log_generator.py --target /tmp/chaos_logs
```
*(Commands for Batch Scanning, Single Session, and Indexing remain structurally similar to V1, but are executed securely).*
```
