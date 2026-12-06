# Clarify First

When I give Claude Code a complex task, most of the rework comes from what I left out of the prompt, such as what's in scope, what it shouldn't touch, or what "done" looks like. Claude makes a sensible call on each one, and a sensible call can still be wrong for my codebase.

So I get Claude to interview me before it starts. A few targeted questions up front take about a minute and save a discarded diff later. It also forces me to think about what I'm asking for, which often improves the brief more than the answers do.

The instruction tells Claude to read the code first, so it only asks what the repo can't answer.

## Installation

Copy the contents of [`clarify-first-instructions.md`](./clarify-first-instructions.md) into your `CLAUDE.md`:

- **Single project:** `CLAUDE.md` in your project root
- **All projects:** `~/.claude/CLAUDE.md`

Or append it from this folder, replacing the path with your own project's:

```bash
(echo; cat clarify-first-instructions.md) >> /path/to/your-project/CLAUDE.md
```

## What to Expect

Before complex or multi-step work, Claude reads the relevant code, then asks up to five questions about:

1. The outcome you want and who it is for.
2. What is in scope, and what it should not touch.
3. What "done" looks like and how you will check it.
4. Any constraints or assumptions it is unsure about.

You answer, and Claude starts with a clearer brief. For simple or quick tasks it skips the questions. If you reply "just go", it proceeds and lists the assumptions it made at the end, so you can correct any that are wrong.

To try it before adding it to your `CLAUDE.md`, paste the instructions at the end of your next prompt.

## Extending

Add questions specific to your project to the same list. For example:

- **Compatibility:** which versions, platforms or API consumers must keep working.
- **Dependencies:** whether new packages are allowed.
- **Tests:** which suites must pass and what coverage is expected.
- **Rollout:** whether the change needs a feature flag or a migration.

## Pairs With

- [Maintainable code](../maintainable-code/) asks you to resolve all open decisions before building. This instruction is a small way to start that conversation.
- [Proportionate complexity](../proportionate-complexity-tip/) has Claude ask before adding complexity during the work. This one asks before the work starts.
- [Advisor](../advisor-tip/) reviews the result after the work is done.

## Limitations

- Claude decides what counts as complex, so it will sometimes ask when you didn't want it to, or skip when you did. Say "just go" or "ask me first" to override it.
- The questions add a round trip before work starts, so the instructions limit them to five and to complex work.
- It needs someone to answer. For headless or scheduled runs, put the answers in the prompt instead.
