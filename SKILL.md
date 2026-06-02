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

## Execution Rules
**CRITICAL AUTONOMY RULE:**
1. **Interactive Mode:** If the user invokes this skill with additional text/instructions (e.g., calling the skill with a specific parameter), follow their custom instructions interactively.
2. **Autonomous Mode:** If the user invokes ONLY the skill name (or just types `/reload`), you MUST NOT ask open-ended questions like "What would you like to do?". Instead, briefly describe what the skill does and ask a simple YES/NO confirmation to start the full process: "Chcete zahájit plně autonomní sken a archivaci všech chatů ze všech podporovaných prostředí?" Upon confirmation, run the batch archival process autonomously without further questions.
