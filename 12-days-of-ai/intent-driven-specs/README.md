# Intent-driven specs

Agents write most of the code these days, but the engineer still owns the intent behind it.

This resource describes a light way to record that intent so people and agents can find it. It includes a worked example you can copy into your own repo.

## The problem

Many teams put their intent in `CLAUDE.md` or `AGENTS.md`. The file grows with every new rule and decision, and the agent loads all of it on every task, relevant or not.

Git history does not fill the gap either. A commit explains why a line changed at one moment. It does not explain why a section of code exists today. Squash merges and short commit messages lose even that.

## The idea

1. **Keep the root file lean.** It holds commands, a few rules the agent can act on, and pointers to where intent lives.
2. **Give intent its own place in the repo.** The root file points to it, and the agent reads it when the task needs it.
3. **Keep two kinds of intent record:**
   - A **live specification** that describes how the system should behave now. It changes with the code.
   - A **change history** that records why each change was made, when, and what was discussed. It stays in the repo, so squash merges cannot erase it.

| Record | Answers | Changes over time |
|---|---|---|
| Commit message | Why did this line change? | No, fixed once written |
| Change record | Why did we make this change, and when? | No, kept as history |
| Live specification | Why does this code exist, and how should it behave? | Yes, updated with every change |

## What to include when you frame intent

Reason the intent through, and include these four things:

1. **The outcome the code exists to deliver, and for whom.**
2. **The shape the design should grow into.**
3. **The principles it must not break, even for a quick fix.**
4. **The trade-offs you accepted, when, and why.**

These cover the vision as well as the task. The agent handles the detail of each change. The intent keeps those changes heading in the same direction.

## What is in this folder

This folder is a worked example for a fictional payments service. Copy the parts you need.

```text
CLAUDE.md                       lean root file: commands, pointers, a few rules (or AGENTS.md)
openspec/
  project.md                    project-wide intent: outcome, target shape, principles, trade-offs
  specs/                        live specification, one folder per capability
    refunds/spec.md
    ledger/spec.md
  changes/
    add-partial-refunds/        a change in flight
      proposal.md               why, for whom, principles touched, trade-offs
      design.md                 options considered and the one chosen
      tasks.md                  the build plan
      specs/refunds/spec.md     the spec updates this change makes
    archive/
      2026-11-14-add-refund-flow/   a shipped change, kept as dated history
docs/decisions/                 decision records, one per real trade-off
  0000-template.md
  0001-integers-for-money.md
  0002-append-only-ledger.md
  0003-adapters-for-payment-methods.md
src/                            sample code only, to show code pointing back to its intent
  core/money.ts
  ledger/ledger.ts
  refunds/refund.ts
```

The root file points. The intent explains why. Specs, proposals and decision records live in the repo and change with the code.

The code in `src/` is a sample. Each file links in a comment to the spec and decision records that explain it, so a reader (or an agent) can go from any line to its why.

## Choosing a framework

Any framework works if it gives you a live specification and a change history in the repo.

I use [OpenSpec](https://github.com/Fission-AI/OpenSpec). Its model maps to the idea like this:

- `openspec/specs/` holds the live specification.
- `openspec/changes/` holds proposed changes, each with its reasoning and spec updates.
- Archiving a change merges its updates into the specs and keeps the change as dated history.

A plain folder of versioned markdown also works, for example `docs/specs/` and `docs/decisions/`.

## Getting started

1. Trim your root file to commands, actionable rules and pointers.
2. Move anything that explains why into your intent folders.
3. For your next feature, write the intent first using the four points above, and commit it in the same pull request as the code.

You'll thank yourself in 6 months.
