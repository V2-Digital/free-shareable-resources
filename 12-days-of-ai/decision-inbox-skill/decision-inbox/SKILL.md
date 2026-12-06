---
name: decision-inbox
description: >-
  Keeps a decision inbox: a dated file of the decisions the user needs to make but that don't block the work in hand, instead of interrupting them as each one comes up, and then works through them in one batch when the user opens a decision window. Opening a window starts with a triage: each held item is sorted into overtaken by events, delegable (something already written answers it) or still the user's. Only the last group is put to them, one at a time, with enough context to answer from cold and a recommendation. Invoke it when a question for the user comes up mid-task that the work can carry on without, when the user asks what's waiting on them or what decisions are pending, or when they say to open a decision window, go through the decision inbox or go through the held decisions.
---

# Decision inbox

Some questions for the user block the work, and others only need answering eventually. Asking each one as it comes up breaks the user's focus for things that could wait. This skill holds the ones that can wait in a **decision inbox** and puts them to the user together when they open a **decision window**. By then the items aren't recent, so every window starts with a triage, and each question that's left comes with the context to answer it from cold.

## Hold it or ask now

When a question for the user comes up, sort it first:

- **Ask now** if the work can't continue without the answer, or if continuing on a guess would be costly to undo. Ask it straight away, as you normally would. It never goes in the inbox.
- **Hold it** if the work can continue on everything that doesn't depend on it. Examples: approving a draft nothing waits on, a naming or wording choice in a finished piece, a "should we also…" scope question, or a follow-up idea that needs the user's yes. Add it to the inbox and carry on.
- **Neither** if it's a small, easily reversed choice with an obvious default. State the default in passing and move on. The inbox is for decisions that really are the user's, not for every fork in the road.

If you can't tell whether something blocks the work, ask now.

## The inbox file

The inbox is one Markdown file, `.claude/decision-inbox.md` at the repository root (the working directory if there's no repository). Use a different path if the project's `CLAUDE.md` names one or the user asks. Create the file when the first item is held. Treat it as a working file: commit it only when the user asks, and mention once, when you create it, that they might want to commit it or add it to `.gitignore`.

Format:

```markdown
# Decision inbox

Decisions held for the next decision window. Blocking questions are asked straight away and never land here.

## Held

### D-003 · 2026-12-07 · Rename the `sync` command to `pull`?

- **Raised because:** while adding the `push` command, `sync` turned out to only ever pull, so the name misleads.
- **Context:** `src/cli.ts:42`; the README's usage section.
- **Options:** (a) rename to `pull` and keep `sync` as a deprecated alias; (b) rename outright; (c) leave it.
- **Recommendation:** (a), so existing scripts keep working.
- **Doesn't block:** `push` is finished and doesn't depend on the name.

## Closed

### D-001 · 2026-12-02 · Drop Node 18 support? → answered 2026-12-05

- **Outcome:** yes, from the next minor release. The user's reason: "18 is out of maintenance, and the CI matrix is slow."
```

- **IDs** run in sequence (`D-001`, `D-002`, …) and are never reused.
- **Each held entry** has the date it was raised, the question in one line, why it came up, where the relevant material is, the options you know of, your recommendation, and why it doesn't block. Write it for a reader who has forgotten the whole conversation, because by the time the window opens, the user and possibly a fresh session have.
- **Closed entries** move under `## Closed` with the date and how they closed: answered (the choice and the user's reason, in their words where possible), overtaken (why, and what overtook it), or delegated (what answered it).
- Update the file before you reply to the user whenever the held list changes, so the inbox and what you tell them always agree.

## Keeping the user aware

Don't interrupt the user to say an item was held. At natural reporting points (the end of a task, a status update, a pause), add one line:

> 🗂️ Decision inbox: 3 held for the next decision window

Leave the line out when nothing is held. The count lets the user decide when to open a window. Never let a held decision live only in prose: if it isn't in the inbox, it isn't held.

## Opening a decision window

The user opens a window when they choose, by asking to go through the decision inbox or the held decisions, or by invoking this skill. Read the inbox, then work in three steps.

### 1. Triage, before asking anything

For each held item, check what has happened since it was raised: commits, changed files, other closed items in the inbox, and anything decided in this conversation. Sort each item into one of three groups:

- **Overtaken by events:** no longer relevant. Give the reason and the commit, file or decision that overtook it.
- **Delegable:** a decision the user already made, or something written down (the project's docs, `CLAUDE.md`, an earlier answer in the inbox), now answers it. Cite what answers it, in one line.
- **Still the user's:** everything else.

Show the triage as one short summary, with the overtaken and delegable items listed with their reasons and the count still the user's. Close the overtaken and delegable items only once the user agrees; they may pull any of them back into the third group.

If checking an item needs more than a few file reads, hand that research to a subagent, if your harness has them, and have it return the four pieces of context below for each item, so the reading stays out of the main conversation.

### 2. Put the rest to the user, one at a time

Order the items still the user's by how much work each answer frees, then by importance, then by age, oldest first. For each one, give the context to answer it cold. Never assume the user remembers it:

1. **What it is:** the decision, in one sentence.
2. **Why and when it came up:** the date and the work that raised it.
3. **What has changed since:** or "nothing" if nothing has.
4. **What each choice would change:** the consequence of each option, then your recommendation and why.

Ask with your harness's structured question tool where it has one (in Claude Code, `AskUserQuestion`), one decision per question, with your recommendation as the first option. If the user has their own preferences for how questions are asked, follow them. The user may answer, defer an item to a later window, or reject the premise; take whichever they choose.

### 3. Record and carry forward

After each answer:

- Move the item to `## Closed` with the date, the outcome and the user's reasoning.
- Check whether the answer, or the reasoning behind it, settles another held item. If it does, say so and propose closing that one as delegable instead of asking it.
- Deferred items stay under `## Held`, with a line such as `- **Deferred:** 2026-12-07, revisit after the release.`

End the window with a one-line summary: how many items were answered, closed as overtaken or delegable, and deferred, and the new held count. Then act on the answers, or say what you'll do next.

## Rules

- **Blocking questions never wait.** The inbox is only for questions that don't block. If a held item starts blocking work, take it out of the inbox and ask it now.
- **Never answer a held item yourself.** Only the user answers what's still theirs. Triage can propose closing an item as delegable, but it needs a citation and the user's agreement.
- **The inbox is the only list.** Don't keep a second list of pending decisions in memory or in conversation notes. Point to the inbox instead.
