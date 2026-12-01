# Proportionate Complexity

Coding agents try to account for every possible circumstance, however unlikely. They often ignore where the change sits and what safeguards already exist. Left unchecked, this defensiveness turns a one-line fix into a 500-line refactor guarding against situations that will never happen.

This instruction keeps agent changes small and focused, so you can review more of them without losing your mental model of the system.

## Installation

Copy the contents of [`proportionate-complexity.md`](./proportionate-complexity.md) into your agent's instructions file:

- **Claude Code:** `CLAUDE.md` in your project root (single project) or `~/.claude/CLAUDE.md` (all projects)
- **Codex and other agents:** `AGENTS.md` in your project root

Or append it from this folder, replacing the path with your own project's:

```bash
(echo; cat proportionate-complexity.md) >> /path/to/your-project/CLAUDE.md
```

## What to Expect

- Smaller diffs for bug fixes and small features
- Fewer guards for states the surrounding code already rules out
- When the agent does think extra handling is needed, it tells you why and asks first, rather than adding it silently
