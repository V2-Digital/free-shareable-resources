# 12 Days of AI

Practical tips, skills and templates for working with AI coding agents, shared as part of V2 AI's 12 Days of AI series. Each folder is self-contained, with its own README and installation steps.

| Resource | Type | What it does |
|---|---|---|
| [Advisor](advisor-tip) | Instructions | An independent advisor sub-agent reviews Claude Cowork output for errors, unsupported claims and hallucinations before you do. |
| [Claim Reviewer](claim-reviewer) | Claude Code subagent | Checks a draft against its source files and gives a verdict per claim, with file and line citations. |
| [Clarify First](clarify-first-tip) | Instructions | Claude reads the code, then asks a few targeted questions before starting complex work. |
| [Decision Inbox](decision-inbox-skill) | Claude Code skill | Holds non-blocking questions in an inbox so you can answer them in one batch. |
| [Intent-driven Specs](intent-driven-specs) | Repo scaffold | Keeps intent in specs and change records in the repo, with a lean `CLAUDE.md`. |
| [Leader-Worker](leader-worker-skill) | Claude Code skill | Plans multi-step work and agrees its size before work starts, then gives routine pieces to smaller-model helpers and checks their results. |
| [Maintainable Code](maintainable-code) | `CLAUDE.md` template | Quality rules enforced by tests, and a spec-first development loop for agent-written code. |
| [Memory Cleanup](memory-cleanup-skill) | Claude Code skill | Reviews Claude's saved memories in an HTML page and removes the ones you pick, with a backup. |
| [Project Knowledge Base](project-knowledge-base) | Template and example | A markdown knowledge base that Claude Code keeps current from an inbox of raw material. |
| [Proportionate Complexity](proportionate-complexity-tip) | Instructions | Keeps agent changes small and focused, without needless defensive code. |
| [Status Line](status-line-tip) | Shell script | Shows model, cost, elapsed time and remaining context in the Claude Code status line. |
| [Verify UI](verify-ui-skill) | Claude Code skill | Checks UI changes in a real browser, fixes what it finds and reports PASS, PARTIAL or FAIL with saved screenshots. |
