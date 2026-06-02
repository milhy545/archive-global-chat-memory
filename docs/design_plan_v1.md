# Unified Global Chat Memory Archive Skill

## Architecture & Directory Structure

To resolve the critical pathing flaws of the previous Gemini skill, this unified architecture enforces absolute paths in the CLI documentation and uses `__file__`-relative resolution inside the Python scripts. It fully implements the Pi orchestrator's Hybrid Recall Model and coordinates with the Mega-Orchestrator MCP.

```text
~/.pi/skills/archive-global-chat-memory/
├── SKILL.md                          # The unified skill definition (see below)
├── scripts/
│   ├── archive_batch_scanner.py      # Batch scanner supporting 9+ environments
│   ├── export_single_session.py      # Targets a specific session file (json, jsonl, pb)
│   ├── upload_batch_to_has.py        # Rsync to HAS + Mega-Orchestrator memory store
│   ├── recall_index.py               # Local exact-match full-text index builder & search
│   └── audit_archive.py              # Validates states between HAS, MCP, and local index
├── state/
│   └── archive_state.json            # Local skip state tracking for uploaded items
└── config/
    └── supported_environments.json   # Paths/patterns for gemini, codex, pi, zed, etc.
```

### Path Resolution Strategy
1. **CLI Level**: All `SKILL.md` instructions specify absolute paths (e.g., `~/.pi/skills/archive-global-chat-memory/scripts/...`) to prevent the user from needing to run commands from a specific working directory.
2. **Script Level**: Scripts must never use `os.getcwd()` to resolve skill assets. They must use `base_dir = pathlib.Path(__file__).parent.parent.resolve()` to locate `state/` and `config/` directories safely.

---

## SKILL.md

```markdown
---
name: archive-global-chat-memory
description: Unified hybrid recall archive for multiple AI chat environments (gemini, agy, codex, pi, opencode, kilo, zed, antigravity, vibe). Stores full raw data on HAS, maintains a local exact full-text index, and records a semantic pointer in Mega-Orchestrator advanced memory.
---

# Archive Global Chat Memory (Hybrid Recall)

This skill implements a unified hybrid archiving model for all supported AI agents and editors within the homelab ecosystem. It combines raw transcript preservation with fast local exact search and global semantic recall via Mega-Orchestrator.

## Layers (Hybrid Recall Model)

1. **HAS Archive (Source of Truth):** Full raw JSON/JSONL/Protobuf files and Markdown transcripts are stored in `/home/chat-transcripts` on HAS via SSH/Tailscale rsync.
2. **Local Full-Text Index:** Enables instant and exact phrase searches across all locally archived sessions.
3. **Advanced-Memory (Semantic Pointer):** A concise semantic record in Mega-Orchestrator MCP (PostgreSQL `unified_memory` table) acting as a navigation index.

## Supported Environments
- `gemini`, `agy`, `antigravity` (.pb / .json)
- `codex`, `opencode` (.jsonl)
- `pi`, `kilo`, `vibe` (Pi/Pibot ecosystem logs)
- `zed` (Editor AI logs)

## Standard Workflows

> **Path Note:** All scripts must be called using absolute paths to prevent working directory issues.

### 1. Batch Scanning & Preparation
Finds all unarchived chats across all supported environments, skipping known directories (`node_modules`, `cache`, etc.) and previously uploaded files.

```bash
python3 ~/.pi/skills/archive-global-chat-memory/scripts/archive_batch_scanner.py \
  --roots /home/milhy777 /media/Backup \
  --output /tmp/archive-global-batch
```

### 2. Uploading & Indexing (HAS + Mega-Orchestrator)
Uploads the prepared bundle to HAS and registers a semantic memory block in Mega-Orchestrator MCP.

```bash
python3 ~/.pi/skills/archive-global-chat-memory/scripts/upload_batch_to_has.py \
  /tmp/archive-global-batch/batch_manifest.json
```

*The upload process prioritizes `rsync --partial --checksum` to the primary `HAS` SSH alias, falling back to `HAS-TS` (Tailscale) or `tar` pipe if needed.*

### 3. Archiving a Specific Session
For targeting a single active session or explicitly provided file path:

```bash
# Archive the latest Pi session
python3 ~/.pi/skills/archive-global-chat-memory/scripts/export_single_session.py \
  --env pi --session latest --output /tmp/archive-single-memory

# Archive a specific Zed log
python3 ~/.pi/skills/archive-global-chat-memory/scripts/export_single_session.py \
  --env zed --session /path/to/zed/chat.json --output /tmp/archive-single-memory
```

### 4. Local Recall Index (Exact Search)
To search for an exact phrase across all environments without hitting the LLM:

```bash
# Build/Update the local index
python3 ~/.pi/skills/archive-global-chat-memory/scripts/recall_index.py build --fetch-remote

# Search for an exact string
python3 ~/.pi/skills/archive-global-chat-memory/scripts/recall_index.py search "kodi do obyvaku"
```

### 5. Auditing
Verifies the integrity of the archive and ensures sync between HAS, MCP, and local states.

```bash
python3 ~/.pi/skills/archive-global-chat-memory/scripts/audit_archive.py --verify-remote
```

## Archive Bundle Structure
Each generated bundle directory follows a standardized layout before upload:
- `manifest.json`: Metadata, SHA-256 hashes, source environment (`pi`, `codex`, etc.), and HAS destination path.
- `source.<ext>`: The raw original session file (preserved for perfect fidelity).
- `transcript.md`: A readable Markdown compilation stripped of environment-specific noise (like UTF-8 chunking errors or broken protobuf fragments).

## Advanced Memory Standard
Records stored in Mega-Orchestrator strictly follow the `[FORAI]` convention:
- **Prefix**: `[FORAI] Transcript record <date> (<env>): <title>`
- **Tags**: `["FORAI", "chat-transcript", "<env>"]`
- **Metadata**: `{"forai": true, "has_path": "/home/chat-transcripts/..."}`
```
