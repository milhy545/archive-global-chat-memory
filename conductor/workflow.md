# Development Workflow

## Guiding Principles
1. Zero-Noise for the User: The Bots Army works autonomously (Code -> Audit -> Test -> Refine).
2. TDD & Strict Auditing: DeepSeek writes the tests, Mistral audits the code, Codestral writes the logic.
3. Clean Environments: Test artifacts (e2e_sandbox) must never leak into production deployment.

## Task Lifecycle (The Ultimate Herding Workflow)
1. Brainstorming (Agy + MiMo) -> Plan V1.
2. Mistral Large reviews and approves Plan.
3. Codestral implements actual code.
4. DeepSeek Flash implements E2E Sandbox and Unit tests (`tests/`).
5. E2E Sprint & Traceback loops until green.
6. Mistral + MiMo Anti-Cheat Inspection.
7. Deployment using `deploy.sh` (excluding dev artifacts).
