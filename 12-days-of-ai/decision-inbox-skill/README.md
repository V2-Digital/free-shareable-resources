# Claude Code Decision Inbox Skill

A Claude Code skill that collects the questions Claude has for you that don't block the work, instead of interrupting you with each one as it comes up. When you're ready, you open a **decision window** and work through them in one batch.

On long tasks, Claude raises a steady trickle of questions: should this be renamed, is this draft approved, should we also handle that case. Most of them can wait, but answering each one as it arrives breaks your focus and stalls the session while it waits for you. By the time you open the batch, some have answered themselves and you've forgotten the context for the rest, so the skill triages first and brings the context with each question.

## What It Does

- **Sorts each question as it comes up.** Blocking questions, or ones where a wrong guess would be costly to undo, are asked straight away as normal. Questions that can wait go in the inbox, and Claude carries on with everything that doesn't depend on them. Small choices with an obvious default are stated in passing and never become questions.
- **Keeps one dated inbox file** at `.claude/decision-inbox.md`, with an entry per question covering why it came up, where the relevant material is, the options, Claude's recommendation and why it doesn't block.
- **Shows a one-line count** at natural reporting points, so you know when there's enough to be worth a window:

  > 🗂️ Decision inbox: 3 held for the next decision window

- **Triages before asking anything.** When you open a window, Claude checks what has happened since each item was raised and sorts it as overtaken by events, delegable (something already decided or written down answers it) or still yours. Nothing is closed without your agreement.
- **Asks what's left one at a time**, each with enough context to answer from cold and a recommendation. Each answer is recorded with your reasoning, and Claude checks whether it settles any other held item before asking the next.

## Requirements

Claude Code CLI. No scripts or dependencies.

## Installation

For all projects:

```bash
mkdir -p ~/.claude/skills
cp -r decision-inbox ~/.claude/skills/
```

For a single project:

```bash
mkdir -p .claude/skills
cp -r decision-inbox .claude/skills/
```

Start a new Claude Code session, or run `/decision-inbox` to check it loads.

## Usage

Work as normal. When Claude hits a question that doesn't block the work, it adds it to the inbox and keeps going.

To see what's waiting, ask "what decisions are pending?". To work through them, say "open a decision window", "go through the decision inbox", or run `/decision-inbox`. In each window you can answer an item, defer it to a later window, or reject the premise.

## The Inbox File

Claude creates `.claude/decision-inbox.md` when it holds the first item. Use a different path by naming one in your project's `CLAUDE.md`. Held items look like this:

```markdown
### D-003 · 2026-12-07 · Rename the `sync` command to `pull`?

- **Raised because:** while adding the `push` command, `sync` turned out to only ever pull, so the name misleads.
- **Context:** `src/cli.ts:42`; the README's usage section.
- **Options:** (a) rename to `pull` and keep `sync` as a deprecated alias; (b) rename outright; (c) leave it.
- **Recommendation:** (a), so existing scripts keep working.
- **Doesn't block:** `push` is finished and doesn't depend on the name.
```

Each entry is written for a reader who has forgotten the conversation, so a window can run in a fresh session. Closed items move to a `## Closed` section with the outcome and your reasoning, which builds a lightweight decision log over time and gives later triage something to cite.

Claude won't commit the file unless you ask. Commit it if the team should see the decisions, or add it to `.gitignore` to keep it personal.

## Pairs With

- [Clarify first](../clarify-first-tip/) asks the questions that shape the brief before work starts. This skill holds the questions that come up during the work.
- [Proportionate complexity](../proportionate-complexity-tip/) has Claude ask before adding complexity. Where that question doesn't block, it can wait in the inbox.

## Limitations

- Claude decides what blocks the work. When it can't tell, the skill tells it to ask straight away, so you'll sometimes be interrupted for something that could have waited.
- Claude loads skills when a task matches their description, and a question arising mid-task doesn't always trigger it. If held questions keep arriving as interruptions, add a line to your `CLAUDE.md`, such as "Hold non-blocking questions in the decision inbox."
- Work that depends on a held item waits until you answer it, so a long-unopened inbox can leave pieces unfinished. The count line is there to prompt you.
- One inbox per repository. Parallel sessions in the same repository share the file and can overwrite each other's changes.
- Triage proposes closing items as overtaken or delegable, but you still confirm each one. It saves you answering, not reading.

## Further Reading

- [Claude Code skills documentation](https://code.claude.com/docs/en/skills)
