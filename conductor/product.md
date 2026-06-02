# Product Definition

## Vision
A unified, global, and highly robust archiving tool for AI agent chat transcripts. It safely collects logs across various formats (Gemini, Codex, Pi, Opencode, Zed, Antigravity) and securely transfers them to a central HAS storage, while pushing a semantic pointer to the Mega-Orchestrator for rapid retrieval.

## Target Users
- Denis / Milhy (The Shepherd)
- Autonomous AI Agents requiring historical context and memory recall.

## Core Features
- Multi-Environment Support (9 agent environments natively supported via env_schemas.json).
- Defensive Parsing (Tolerant JSON parser for actively written log files).
- Two-Phase Commit (Guaranteed consistency between HAS rsync and MCP database).
- Concurrency Safe (fcntl-based file locking prevents data corruption during parallel agent executions).

## Success Metrics
- 0% data loss across 100% of tested environments.
- Zero False Positives during deduplication.
- E2E unit test coverage validating corrupted JSON handling and path traversal prevention.
