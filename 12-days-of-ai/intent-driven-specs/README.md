# Intent-driven specs

Reduce AI context overhead and accelerate engineering delivery with intent-driven agent instructions.

Agents write most of the code these days, but the engineer still owns the intent behind it.

Intent is the reason code exists: what it should do, who it serves, and the trade-offs behind it. Write it down in the repo and let it drive development. In practice, that's a few markdown files: a spec for how each feature should behave, and a short record of why each change was made. Both change in the same pull request as the code.

Without written intent, an agent fills the gaps with guesses, and some of those guesses reach production. With it, the agent has a target to build to and reviewers have a standard to check each pull request against. A developer new to the code can find out why it works the way it does without asking the original author.

This folder includes a scaffold that puts the intent-driven approach into practice. Work through it to see how the concept fits together for yourself.

## The problem

Many teams put their intent in `CLAUDE.md` or `AGENTS.md`. The file grows with every new rule and decision, and the agent loads all of it on every task, relevant or not.

Git history does not fill the gap either. A commit explains why a line changed at one moment. It does not explain why a section of code exists today. Squash merges and short commit messages lose even that.

## The idea

1. **Keep the root file lean.** It holds commands, a few rules the agent can act on, and pointers to where intent lives.
2. **Give intent its own place in the repo.** The root file points to it, and the agent reads it when the task needs it.
3. **Keep two kinds of intent record:**
   - A **live specification** that describes how the system should behave now. It changes with the code.
   - A **change history** that records why each change was made, when, and what was discussed. A change record sits in `docs/changes/` while the work is in flight and moves to `docs/changes/archive/` in the pull request that finishes it. It stays in the repo, so squash merges cannot erase it.

| Record | Answers | Changes over time |
|---|---|---|
| Commit message | Why did this line change? | No, fixed once written |
| Change record | Why did we make this change, and when? | Only while in flight, then frozen in the archive |
| Live specification | Why does this code exist, and how should it behave? | Yes, updated with every change |

## What to include when you frame intent

Reason the intent through, and include these four things:

1. **The outcome the code exists to deliver, and for whom.**
2. **The shape the design should grow into.**
3. **The principles it must not break, even for a quick fix.**
4. **The trade-offs you accepted, when, and why.**

These cover the vision as well as the task. The agent handles the detail of each change. The intent keeps those changes heading in the same direction.

## What is in this folder

A scaffold you can copy into your repo. Every file is a template with placeholders.

```text
AGENTS.md                  lean root file: commands, pointers, a few rules
CLAUDE.md                  one line, `@AGENTS.md`, so Claude Code reads the same file
docs/
  intent.md                project-wide intent: outcome, target shape, principles, trade-offs
  specs/_template.md       live specification, one file per capability
  changes/_template.md     change record, one dated file per change in flight
  changes/archive/         shipped changes, kept as dated history
    YYYY-MM-DD-example-change.md    the shape of a shipped record (delete after copying)
  decisions/0000-template.md   decision record, one per real trade-off
src/                       your code, with comments pointing back to docs/
```

The root file points. The intent explains why. Specs, change records and decision records live in the repo and change with the code.

`AGENTS.md` is the root file most coding agents read. Recent versions of Claude Code read it too, but only when there is no `CLAUDE.md` ([docs](https://code.claude.com/docs/en/memory)). The one-line `CLAUDE.md` covers older versions and gives you a place for Claude-only instructions under the import. If your team only uses one agent, keep just the file it reads.

## How a change flows

Use this when a change alters what a spec says, or adds behaviour no spec covers yet. Refactors, and bug fixes that bring the code back in line with its spec, skip it. `AGENTS.md` holds the same steps for agents.

1. If `docs/changes/` already has a record for this work, continue it. Otherwise copy `docs/changes/_template.md` to `docs/changes/YYYY-MM-DD-<name>.md` with today's date, and write the intent before any code. For a small change, keep Why, Trade-offs and Spec updates, and delete the rest.
2. Build the change in `src/`. In the same pull request, update the affected spec in `docs/specs/`, or create `docs/specs/<capability>.md` from the template if none exists.
3. If you chose between real options, add a decision record in `docs/decisions/`. If it affects the whole project or changes a principle, add or update the line in `docs/intent.md` after writing the decision record.
4. Where the reason behind code isn't obvious, add a `// Why:` comment pointing to the spec or decision record.
5. When every other task in the record is ticked, fill in Shipped, move the record to `docs/changes/archive/`, and link it from the Related section of each spec it touched. Until then, `docs/changes/` shows what is in flight.

## A short example

Here is part of a change record for a payments service, `docs/changes/2026-11-20-partial-refunds.md`:

```markdown
## Why
Merchants raise support tickets to refund part of an order.

## Principles it touches
- Money stays in integer cents.
- Each partial refund is a new ledger entry. Nothing is updated in place.

## Trade-offs
- We work out the refundable amount by summing ledger entries instead of
  storing a running total. Reads are slower. We keep one source of truth.
  See docs/decisions/0002-derive-refundable-from-ledger.md.
```

The same pull request updates `docs/specs/refunds.md` with the new behaviour. The code can then point back to its intent in a comment:

```ts
// Why: docs/specs/refunds.md, docs/decisions/0002-derive-refundable-from-ledger.md
export function refund(paymentId: string, amount: Money) { ... }
```

From any line, a reader (or an agent) can get to the reason behind it.

## Choosing a framework

Plain versioned markdown is enough, which is what this scaffold uses. Any framework works if it gives you a live specification and a change history in the repo.

The `docs/` layout here is loosely based on [OpenSpec](https://github.com/Fission-AI/OpenSpec), which follows the same model: `openspec/specs/` is the live specification, `openspec/changes/` holds each change with its reasoning, and archiving a change merges its updates into the specs and keeps the change as dated history. If you want tooling, start there. If you move between the two, the pieces line up like this:

| This scaffold | OpenSpec |
|---|---|
| `docs/intent.md` | `context:` in `openspec/config.yaml` |
| `docs/specs/<capability>.md` | `openspec/specs/<capability>/spec.md` |
| `docs/changes/YYYY-MM-DD-<name>.md` | `openspec/changes/<name>/` (proposal, tasks, design, spec deltas) |
| `docs/changes/archive/` | `openspec/changes/archive/` |
| `docs/decisions/` | No separate folder. Trade-offs go in the change's `design.md` |

The main difference is that this scaffold is plain markdown with manual steps. OpenSpec adds a CLI that scaffolds changes, validates spec deltas and merges them into the specs when you archive.

## Getting started

1. Copy `AGENTS.md`, `CLAUDE.md` and `docs/` into your repo, and delete the example in `docs/changes/archive/`. If you already have a root file, merge the pointers and change steps into it.
2. Trim your root file to commands, actionable rules and pointers.
3. Move anything that explains why into `docs/`, starting with `docs/intent.md`. Specs start empty. Write a capability's spec the first time a change touches it. Don't backfill.
4. For your next feature, write the intent first using the four points above, and commit it in the same pull request as the code.

You'll thank yourself in 6 months.
